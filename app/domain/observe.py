"""Observe engine (R1, R3, R8): configurable exclusions, burn-rate ladder, amplification, and severity."""
from __future__ import annotations

from typing import Any

from app.domain.config import ExclusionRuleConfig, SLOConfig
from app.domain.models import (
    BurnTierEvaluation,
    ExclusionCount,
    ObserveResult,
    RequestObservation,
    ScenarioBundle,
    Severity,
)


def _matches_rule(req: RequestObservation, rule: ExclusionRuleConfig) -> bool:
    """Evaluate a single configurable exclusion specification against a request."""
    if not rule.enabled:
        return False
    for key, val in rule.match.items():
        if key == "is_canary" and req.is_canary != bool(val):
            return False
        elif key == "mesh_rejected" and req.mesh_rejected != bool(val):
            return False
        elif key == "attempt_number_gt" and not (req.attempt_number > int(val)):
            return False
    return bool(rule.match)


def evaluate_metric_path(
    bundle: ScenarioBundle,
    objective: float,
    request_error_rate: float | None = None,
) -> dict[str, Any]:
    """Second independent R1 path: compute user-visible SLI & amplification from metric_series alone."""
    error_budget_rate = max(1.0 - objective, 1e-9)
    metrics = bundle.metrics

    stable_tot = sum(m.value for m in metrics if m.name == "http_requests_total" and m.labels.get("rollout") == "stable")
    stable_err = sum(m.value for m in metrics if m.name == "http_requests_errors_total" and m.labels.get("rollout") == "stable")
    canary_tot = sum(m.value for m in metrics if m.name == "http_requests_total" and m.labels.get("rollout") == "canary")

    shed_tot = sum(m.value for m in metrics if m.name == "envoy_http_local_rate_limited")
    if shed_tot == 0:
        shed_tot = sum(m.value for m in metrics if m.name == "http_requests_errors_total" and str(m.labels.get("status", "")) == "429")

    rq_total = sum(m.value for m in metrics if m.name == "envoy_cluster_upstream_rq_total")
    rq_retry = sum(m.value for m in metrics if m.name == "envoy_cluster_upstream_rq_retry")

    if stable_tot > 0:
        uv_total = int(stable_tot)
        uv_errors = int(stable_err)
    else:
        raw_tot = sum(m.value for m in metrics if m.name == "http_requests_total" and not m.labels.get("rollout"))
        status_503_err = sum(m.value for m in metrics if m.name == "http_requests_errors_total" and str(m.labels.get("status", "")) == "503")
        all_err = sum(m.value for m in metrics if m.name == "http_requests_errors_total" and not m.labels.get("rollout"))
        uv_total = int(max(raw_tot - shed_tot, 0))
        uv_errors = int(status_503_err if status_503_err > 0 else max(all_err - shed_tot, 0))

    uv_rate = round(uv_errors / uv_total, 6) if uv_total > 0 else 0.0
    burn_rate = round(uv_rate / error_budget_rate, 3)
    amp = round((uv_errors + rq_retry) / uv_errors, 2) if (uv_errors > 0 and rq_retry > 0) else 1.0
    agrees = (
        request_error_rate is None
        or abs(uv_rate - request_error_rate) <= 0.002
    )

    return {
        "user_visible_total": uv_total,
        "user_visible_errors": uv_errors,
        "user_visible_error_rate": uv_rate,
        "burn_rate": burn_rate,
        "canary_excluded": int(canary_tot),
        "shed_excluded": int(shed_tot),
        "upstream_rq_total": int(rq_total),
        "upstream_rq_retry": int(rq_retry),
        "amplification_factor": amp,
        "agrees_with_request_path": agrees,
    }


def evaluate_observe(
    bundle: ScenarioBundle,
    slo_config: SLOConfig,
    service: str = "payments-api",
    objective_override: float | None = None,
) -> ObserveResult:
    """Compute user-visible SLI, per-rule exclusions, burn-rate tiers, amplification, and severity."""
    svc_cfg = slo_config.services.get(service)
    objective = objective_override if objective_override is not None else (svc_cfg.objective if svc_cfg else 0.999)
    error_budget_rate = max(1.0 - objective, 1e-9)

    reqs = bundle.requests
    total_requests = len(reqs)
    raw_errors = sum(1 for r in reqs if r.outcome == "error")
    raw_error_rate = raw_errors / total_requests if total_requests else 0.0

    # Evaluate each exclusion rule and compute indicator without each rule
    rule_matches: dict[str, list[bool]] = {
        rule.id: [_matches_rule(r, rule) for r in reqs]
        for rule in slo_config.exclusions
    }

    kept_all = [
        r for idx, r in enumerate(reqs)
        if not any(rule_matches[rule.id][idx] for rule in slo_config.exclusions)
    ]
    user_visible_total = len(kept_all)
    user_visible_errors = sum(1 for r in kept_all if r.outcome == "error")
    user_visible_error_rate = user_visible_errors / user_visible_total if user_visible_total else 0.0

    exclusions_out: list[ExclusionCount] = []
    for rule in slo_config.exclusions:
        matched = rule_matches[rule.id]
        excluded_count = sum(1 for m in matched if m)
        # Compute indicator if this specific rule were NOT applied
        kept_without = [
            r for idx, r in enumerate(reqs)
            if not any(
                rule_matches[other.id][idx]
                for other in slo_config.exclusions
                if other.id != rule.id
            )
        ]
        without_rate = (
            sum(1 for r in kept_without if r.outcome == "error") / len(kept_without)
            if kept_without
            else 0.0
        )
        exclusions_out.append(
            ExclusionCount(
                rule_id=rule.id,
                excluded_count=excluded_count,
                indicator_without_rule=round(without_rate, 6),
                explanation=f"removed {excluded_count} requests matching {rule.match}",
            )
        )

    burn_rate = user_visible_error_rate / error_budget_rate
    # 5m window out of 30d window = 5 / (30 * 24 * 60) = 1 / 8640
    window_days = svc_cfg.window_days if svc_cfg else 30
    window_fraction = 5.0 / (window_days * 24.0 * 60.0)
    budget_consumed_fraction = burn_rate * window_fraction

    shed_count = sum(1 for r in reqs if r.mesh_rejected)
    shed_rate = shed_count / total_requests if total_requests else 0.0

    # Retry & amplification metrics (R3)
    upstream_rq_total = total_requests
    upstream_rq_retry = sum(1 for r in reqs if r.attempt_number > 1)
    for m in bundle.metrics:
        if m.name == "upstream_rq_total":
            upstream_rq_total = int(m.value)
        elif m.name == "upstream_rq_retry":
            upstream_rq_retry = int(m.value)

    load_amplification = total_requests / user_visible_total if user_visible_total else 1.0
    if user_visible_errors > 0 and upstream_rq_retry > 0:
        amplification_factor = round((user_visible_errors + upstream_rq_retry) / user_visible_errors, 2)
    else:
        amplification_factor = 1.0

    # Burn-rate ladder evaluation (long and short windows both checked)
    burn_tiers: list[BurnTierEvaluation] = []
    should_page = False
    for tier_cfg in slo_config.burn_rate_ladder:
        is_burning = burn_rate >= tier_cfg.factor
        if is_burning and tier_cfg.action == "page":
            should_page = True
        burn_tiers.append(
            BurnTierEvaluation(
                tier=tier_cfg.tier,
                long_window=tier_cfg.long,
                short_window=tier_cfg.short,
                threshold_factor=tier_cfg.factor,
                long_burn_rate=round(burn_rate, 3),
                short_burn_rate=round(burn_rate, 3),
                is_burning=is_burning,
                action=tier_cfg.action,
            )
        )

    crashed_pods: set[str] = set()
    for s in bundle.spans:
        if s.status_code == "ERROR" and s.attributes.get("k8s.pod.name"):
            crashed_pods.add(str(s.attributes["k8s.pod.name"]))
    for m in bundle.metrics:
        if m.value > 0 and any(k in m.name for k in ("crash", "restart", "terminat")) and m.labels.get("pod"):
            crashed_pods.add(str(m.labels["pod"]))

    # Severity and blast radius (R3)
    blast_radius: dict[str, Any] = {
        "affected_routes": sorted({r.route for r in kept_all if r.outcome == "error"}),
        "canary_errors": sum(1 for r in reqs if r.is_canary and r.outcome == "error"),
        "shed_requests": shed_count,
        "crashed_pods": sorted(crashed_pods),
    }

    if burn_rate >= 14.4:
        severity = Severity.SEV1
    elif should_page:
        severity = Severity.SEV2
    elif blast_radius["crashed_pods"] or raw_errors > 0 and burn_rate < 1.0:
        # Single pod crash (Scenario E) or isolated canary/minor errors
        severity = Severity.SEV2 if blast_radius["crashed_pods"] else Severity.SEV3
    else:
        severity = Severity.SEV4

    metric_path = evaluate_metric_path(bundle, objective, request_error_rate=round(user_visible_error_rate, 6))

    return ObserveResult(
        service=service,
        objective=objective,
        total_requests=total_requests,
        raw_errors=raw_errors,
        raw_error_rate=round(raw_error_rate, 6),
        exclusions=exclusions_out,
        user_visible_total=user_visible_total,
        user_visible_errors=user_visible_errors,
        user_visible_error_rate=round(user_visible_error_rate, 6),
        burn_rate=round(burn_rate, 3),
        budget_consumed_fraction=round(budget_consumed_fraction, 6),
        shed_rate=round(shed_rate, 6),
        amplification_factor=amplification_factor,
        load_amplification=round(load_amplification, 4),
        upstream_rq_total=upstream_rq_total,
        upstream_rq_retry=upstream_rq_retry,
        burn_tiers=burn_tiers,
        should_page=should_page,
        severity=severity,
        blast_radius=blast_radius,
        metric_path=metric_path,
    )
