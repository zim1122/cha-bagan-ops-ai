"""Learn stage (R14): calibration metrics, post-incident review (PIR), and correction reuse."""
from __future__ import annotations

from typing import Any


def compute_calibration(incidents: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute attribution precision, abstention rate, and evidence-path validity across incidents."""
    total = len(incidents)
    attributed = 0
    abstained = 0
    valid_evidence_paths = 0
    corrected_count = 0

    for inc in incidents:
        attr = inc.get("attribution_result") or {}
        status = attr.get("status", "unknown")
        if status in ("unknown", "insufficient_evidence"):
            abstained += 1
        elif status in ("attributed", "canary_isolated", "pod_isolated", "upstream_dependency", "gray_failure_slow_pods"):
            attributed += 1
            prim = attr.get("primary_cause") or {}
            has_evidence = bool(prim.get("evidence_ids") or prim.get("mechanism"))
            if has_evidence:
                valid_evidence_paths += 1
        plan = inc.get("plan") or {}
        if plan.get("edited"):
            corrected_count += 1

    precision_est = round((attributed - corrected_count) / attributed, 3) if attributed > 0 else 1.0
    abstention_rate = round(abstained / total, 3) if total > 0 else 0.0
    evidence_validity = round(valid_evidence_paths / attributed, 3) if attributed > 0 else 1.0

    return {
        "total_incidents": total,
        "attributed_count": attributed,
        "abstained_count": abstained,
        "operator_corrections_count": corrected_count,
        "attribution_precision_estimate": max(precision_est, 0.0),
        "correct_abstention_rate": abstention_rate,
        "evidence_path_validity": evidence_validity,
    }


def find_applicable_correction(target: str, correction_events: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Find the most recent operator plan correction matching a target so later runs learn from it."""
    if not target:
        return None
    for ev in reversed(correction_events):
        payload = ev.get("payload") or {}
        updated = payload.get("updated") or {}
        if updated.get("target") == target and updated.get("action"):
            return {
                "from_entity": ev.get("entity_id"),
                "actor": ev.get("actor"),
                "preferred_action": updated["action"],
                "target": target,
                "rationale": payload.get("rationale", "prior operator correction"),
            }
    return None


def generate_pir(incident: dict[str, Any], history: list[dict[str, Any]]) -> dict[str, Any]:
    """Generate a structured Post-Incident Review (PIR) from an incident and its event history."""
    attr = incident.get("attribution_result") or {}
    ver = incident.get("verification") or {}
    timeline = [
        {
            "at": ev.get("created_at"),
            "event": ev.get("event_type"),
            "actor": ev.get("actor"),
        }
        for ev in history
    ]
    lessons: list[str] = []
    if (attr.get("safety_holds") or []):
        lessons.append(f"Safety holds observed: {', '.join(attr['safety_holds'])}")
    if ver.get("metastable_retry_storm"):
        lessons.append("Metastable retry storm persisted after cause removal; load-shedding hold prevented loop.")
    if (incident.get("plan") or {}).get("edited"):
        lessons.append("Operator edited the proposed plan; future runs reuse the corrected action.")
    if not lessons:
        lessons.append("Bounded workflow completed with evidence-backed attribution and audit trail.")

    md_lines = [
        f"# Post-Incident Review: {incident.get('id')}",
        f"- **Service:** {incident.get('service')} (Scenario {incident.get('scenario')})",
        f"- **Severity / Status:** {incident.get('severity')} / {incident.get('status')}",
        f"- **Error Budget Consumed:** {incident.get('budget_consumed', 0.0)}",
        f"- **Root Cause:** {attr.get('summary', 'N/A')}",
        f"- **Lessons Learned:** {'; '.join(lessons)}",
    ]

    return {
        "incident_id": incident.get("id"),
        "service": incident.get("service"),
        "severity": incident.get("severity"),
        "status": incident.get("status"),
        "root_cause": attr.get("summary", "N/A"),
        "budget_consumed": incident.get("budget_consumed", 0.0),
        "timeline": timeline,
        "lessons_learned": lessons,
        "markdown": "\n".join(md_lines),
    }

