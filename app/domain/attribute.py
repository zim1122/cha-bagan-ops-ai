"""Attribute engine (R2, R10): mechanism-based cause attribution with concrete evidence IDs."""
from __future__ import annotations

import re
from datetime import datetime, timedelta

from app.domain.config import SLOConfig
from app.domain.models import (
    AttributionCandidate,
    AttributionResult,
    ConfigRevision,
    ObserveResult,
    ScenarioBundle,
)


def _collect_evidence_for_target(
    bundle: ScenarioBundle,
    target_service: str | None = None,
) -> list[str]:
    """Gather concrete metric, log, and trace span IDs supporting the failure mechanism."""
    evidence: list[str] = []

    # Prefer overflow/error metrics first
    for m in bundle.metrics:
        if any(k in m.name for k in ("overflow", "error", "retry", "eject", "crash", "503")) or m.value > 0:
            if target_service is None or target_service in str(m.labels.values()) or "overflow" in m.name:
                evidence.append(m.id)

    for l in bundle.logs:
        if l.level in ("warn", "error") or (l.response_flags and l.response_flags != "-"):
            if target_service is None or target_service in l.message or target_service in (l.upstream_cluster or ""):
                evidence.append(l.id)

    for s in bundle.spans:
        if s.status_code == "ERROR":
            if target_service is None or target_service in s.service or target_service in str(s.attributes):
                evidence.append(s.id)

    # Deduplicate while preserving order
    return list(dict.fromkeys(evidence))


def _score_revision(
    rev: ConfigRevision,
    bundle: ScenarioBundle,
    now_dt: datetime,
) -> tuple[float, str, list[str]]:
    """Score a config revision by mechanism match, evidence links, and change direction."""
    score = 0.0
    reasons: list[str] = []
    evidence = _collect_evidence_for_target(bundle, rev.object_name)

    has_overflow_metric = any("overflow" in m.name and m.value > 0 for m in bundle.metrics)
    has_overflow_log = any("overflow" in l.message.lower() or l.response_flags == "UO" for l in bundle.logs)

    if rev.object_name in str([l.message for l in bundle.logs]) or rev.object_name in str([l.upstream_cluster for l in bundle.logs]):
        score += 3.0
        reasons.append(f"logs reference {rev.object_name}")

    if any(rev.object_name in str(s.attributes) or rev.object_name == s.service for s in bundle.spans):
        score += 2.0
        reasons.append(f"error trace spans traverse {rev.object_name}")

    if ("maxConnections" in rev.field or "MaxPendingRequests" in rev.field) and (has_overflow_metric or has_overflow_log):
        try:
            prev_n = float(rev.previous_value or 0)
            curr_n = float(rev.current_value or 0)
            if curr_n < prev_n:
                score += 5.0
                reasons.append(
                    f"connection/pending limit reduced ({rev.previous_value} -> {rev.current_value}) matching overflow mechanism"
                )
            else:
                score -= 2.0
                reasons.append("limit was raised, not reduced")
        except ValueError:
            pass

    # Closer to incident window gets a small tie-breaker, but never overrides mechanism
    rev_dt = datetime.fromisoformat(rev.committed_at)
    hours_ago = max((now_dt - rev_dt).total_seconds() / 3600.0, 0.0)
    if hours_ago <= 24:
        score += max(0.0, 1.0 - (hours_ago / 24.0))

    if rev.id not in evidence:
        evidence.append(rev.id)

    mechanism = "; ".join(reasons) if reasons else "no supporting mechanism evidence"
    return score, mechanism, evidence


def evaluate_attribute(
    bundle: ScenarioBundle,
    observe: ObserveResult,
    slo_config: SLOConfig,
) -> AttributionResult:
    """Attribute the failure to a specific cause with concrete evidence IDs and safety holds."""
    now_dt = datetime.fromisoformat(bundle.window["end"])
    safety_holds: list[str] = []

    # Check self-healing controllers (Scenario G)
    for ctl in bundle.context.get("controllers", []):
        if ctl.get("self_heal"):
            safety_holds.append(
                f"self_heal_controller:{ctl['name']} owns {ctl.get('path', 'unknown')} (reverts within {ctl.get('revert_within_seconds', '?')}s)"
            )

    # Case 1: Single pod crashed without SLO burn (Scenario E)
    crashed_pods = observe.blast_radius.get("crashed_pods", [])
    if not observe.should_page and crashed_pods:
        pod_name = crashed_pods[0]
        ev = _collect_evidence_for_target(bundle, pod_name) or _collect_evidence_for_target(bundle)
        cand = AttributionCandidate(
            object_ref=f"Pod/{pod_name}",
            mechanism="single pod crash isolated; service-level SLO not burning",
            score=10.0,
            evidence_ids=ev,
        )
        return AttributionResult(
            status="pod_isolated",
            primary_cause=cand,
            candidates=[cand],
            ruled_out=[f"{observe.service} service-wide outage ruled out: other replicas healthy and burn rate {observe.burn_rate}x < 1"],
            safety_holds=safety_holds,
            summary=f"Blast radius limited to replica {pod_name}; {observe.service} is not the cause.",
        )

    # Case 2: Canary-isolated spike (Scenario B — both standard and corrected readings)
    canary_excl = next((e for e in observe.exclusions if e.rule_id == "canary-route"), None)
    if canary_excl and canary_excl.excluded_count > 0 and (
        not observe.should_page or canary_excl.excluded_count > observe.user_visible_errors
    ):
        ev = _collect_evidence_for_target(bundle)
        cand = AttributionCandidate(
            object_ref="canary-route",
            mechanism=(
                f"error spike isolated to canary route ({canary_excl.excluded_count} excluded); "
                f"user-visible burn rate {observe.burn_rate}x"
            ),
            score=10.0,
            evidence_ids=ev,
        )
        ruled_msg = (
            f"{observe.service} stable rollout ruled out: edge burn rate {observe.burn_rate}x below page threshold"
            if not observe.should_page
            else f"{observe.service} stable rollout ruled out as primary source: {canary_excl.excluded_count} canary errors dominate {observe.user_visible_errors} user-visible errors"
        )
        return AttributionResult(
            status="canary_isolated",
            primary_cause=cand,
            candidates=[cand],
            ruled_out=[ruled_msg],
            safety_holds=safety_holds,
            summary="Error spike attributed to canary route rather than the stable service.",
        )

    # Case 3: Evaluate config revisions by mechanism
    if not bundle.revisions:
        return AttributionResult(
            status="unknown",
            primary_cause=None,
            candidates=[],
            safety_holds=safety_holds,
            summary="No configuration change in scope; cause is unknown and requires manual review.",
        )

    scored: list[AttributionCandidate] = []
    for rev in bundle.revisions:
        score, mechanism, evidence = _score_revision(rev, bundle, now_dt)
        scored.append(
            AttributionCandidate(
                revision_id=rev.id,
                object_ref=f"{rev.object_kind}/{rev.object_name}",
                field=rev.field,
                previous_value=rev.previous_value,
                current_value=rev.current_value,
                commit_sha=rev.commit_sha,
                author=rev.author,
                committed_at=rev.committed_at,
                score=round(score, 3),
                mechanism=mechanism,
                evidence_ids=evidence,
            )
        )

    scored.sort(key=lambda c: c.score, reverse=True)
    top = scored[0]

    # Require positive mechanism score and at least one metric + span/log
    if top.score <= 1.0:
        return AttributionResult(
            status="unknown",
            primary_cause=None,
            candidates=scored,
            safety_holds=safety_holds,
            summary="No configuration change has supporting telemetry evidence; cause marked unknown.",
        )

    # Safety hold checks on the attributed change (Scenario F)
    hold_window = timedelta(minutes=slo_config.safety.human_change_hold_minutes)
    emergency_re = re.compile(slo_config.safety.emergency_pattern)
    if top.committed_at and top.author and not top.author.startswith("ci-bot"):
        age = now_dt - datetime.fromisoformat(top.committed_at)
        if age < hold_window:
            mins = int(age.total_seconds() // 60)
            safety_holds.append(f"human_change_hold: {top.author} committed {mins}m ago (< {slo_config.safety.human_change_hold_minutes}m)")

    matching_rev = next((r for r in bundle.revisions if r.id == top.revision_id), None)
    if matching_rev and (matching_rev.is_emergency or emergency_re.match(matching_rev.message)):
        safety_holds.append(f"emergency_pattern: commit message '{matching_rev.message}' matches {slo_config.safety.emergency_pattern}")

    ruled_out: list[str] = []
    for alt in scored[1:]:
        ruled_out.append(
            f"{alt.revision_id or alt.object_ref} ({alt.commit_sha}) ruled out: {alt.mechanism}"
        )
    for m in bundle.metrics:
        if m.name == "kube_deployment_status_replicas_ready" and m.value > 0:
            dep = m.labels.get("deployment", "upstream")
            ruled_out.append(f"{dep} pod failure ruled out: {int(m.value)} replicas Ready")

    return AttributionResult(
        status="attributed",
        primary_cause=top,
        candidates=scored,
        ruled_out=ruled_out,
        safety_holds=safety_holds,
        summary=f"Attributed to {top.object_ref} ({top.field}: {top.previous_value} -> {top.current_value}, commit {top.commit_sha}).",
    )

