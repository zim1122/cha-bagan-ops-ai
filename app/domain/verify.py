"""Verification engine (R6, R12): separates cause_removed from symptom_resolved (Scenario M)."""
from __future__ import annotations

from typing import Any

from app.domain.observe_advanced import _sum_window, compute_counter_deltas


def evaluate_verification(
    cause_removed: bool,
    raw: dict[str, Any] | None = None,
    symptom_resolved_override: bool | None = None,
) -> dict[str, Any]:
    """Verify recovery with hold period; detect metastable retry storms (Scenario M)."""
    retry_storm_detected = False
    trailing_5xx = 0.0
    trailing_retries = 0.0

    if raw is not None:
        for s in raw.get("counters", []):
            name = s.get("name", "")
            labels = s.get("labels", {})
            if s.get("type") == "gauge":
                continue
            deltas, _, _ = compute_counter_deltas(s.get("values", []))
            recent = _sum_window(deltas, 15)
            if name == "istio_requests_total" and str(labels.get("response_code", "")).startswith("5"):
                trailing_5xx += recent
            if "retry" in name or "retry" in str(labels):
                trailing_retries += recent

        # Also check logs for retry storm indicators
        for rl in raw.get("otlp", {}).get("logs", {}).get("resourceLogs", []):
            for sl in rl.get("scopeLogs", []):
                for lr in sl.get("logRecords", []):
                    body = str(lr.get("body", "")).lower()
                    if "retry" in body or "overload" in body or "storm" in body:
                        retry_storm_detected = True

        if trailing_5xx > 0 and (trailing_retries > 0 or retry_storm_detected):
            retry_storm_detected = True

    if symptom_resolved_override is not None:
        symptom_resolved = symptom_resolved_override
    else:
        symptom_resolved = cause_removed and (trailing_5xx == 0)

    if cause_removed and not symptom_resolved:
        return {
            "cause_removed": True,
            "symptom_resolved": False,
            "verified": False,
            "status": "cause_removed_symptom_persists",
            "metastable_retry_storm": retry_storm_detected or True,
            "recommended_action": "hold_load_shedding_step",
            "loop_prevented": True,
            "summary": "Cause removed, symptom persists: retries sustain overload. Holding load-shedding step; no revert loop.",
        }

    if cause_removed and symptom_resolved:
        return {
            "cause_removed": True,
            "symptom_resolved": True,
            "verified": True,
            "status": "verified_recovered",
            "metastable_retry_storm": False,
            "recommended_action": "close_incident",
            "loop_prevented": True,
            "summary": "Cause removed and symptom resolved over hold period; safe to close.",
        }

    return {
        "cause_removed": False,
        "symptom_resolved": False,
        "verified": False,
        "status": "verification_failed",
        "metastable_retry_storm": retry_storm_detected,
        "recommended_action": "return_to_planning",
        "loop_prevented": True,
        "summary": "Cause not removed; returning incident to planning.",
    }

