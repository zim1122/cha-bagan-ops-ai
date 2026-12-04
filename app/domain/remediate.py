"""GitOps Saga Remediation engine (R4, R5, R11): ordered recovery ladder, compensations, and hazards."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.domain.safety_chain import SafetyContext, evaluate_safety_chain


RECOVERY_LADDER = [
    "retry_with_backoff",
    "refresh",
    "circuit_break_single_route",
    "open_revert_pr",
    "roll_back",
    "quarantine",
]


ACTION_SAFETY_MATRIX: dict[str, dict[str, str]] = {
    "retry_with_backoff": {"idempotency_class": "idempotent", "reversibility": "reversible", "blast_radius": "single_route"},
    "refresh": {"idempotency_class": "idempotent", "reversibility": "reversible", "blast_radius": "single_route"},
    "circuit_break_single_route": {"idempotency_class": "idempotent", "reversibility": "reversible", "blast_radius": "single_route"},
    "fall_back": {"idempotency_class": "idempotent", "reversibility": "reversible", "blast_radius": "single_route"},
    "open_revert_pr": {"idempotency_class": "idempotent", "reversibility": "reversible", "blast_radius": "service_mesh_object"},
    "roll_back": {"idempotency_class": "non-idempotent", "reversibility": "reversible", "blast_radius": "service_mesh_object"},
    "quarantine": {"idempotency_class": "non-idempotent", "reversibility": "reversible", "blast_radius": "service_mesh_object"},
}


def classify_action_safety(action: str, target: str = "") -> dict[str, str]:
    """Return R4 safety classification: idempotency_class, reversibility, and blast_radius."""
    if action in ACTION_SAFETY_MATRIX:
        return dict(ACTION_SAFETY_MATRIX[action])
    if "delete" in action.lower() or "destroy" in action.lower():
        return {"idempotency_class": "irreversible", "reversibility": "irreversible", "blast_radius": "cluster_wide"}
    return {
        "idempotency_class": "non-idempotent",
        "reversibility": "reversible",
        "blast_radius": "service_mesh_object" if target else "unknown",
    }


@dataclass
class SagaStep:
    name: str
    status: str  # completed | failed | compensated | skipped
    detail: str
    compensation: str | None = None


def analyze_gitops_hazards(raw_or_context: dict[str, Any]) -> dict[str, Any]:
    """Detect gitops-revert-conflict, gitops-sync-window, and gitops-flux-slow hazards."""
    ctx = raw_or_context.get("context", {})
    changes = raw_or_context.get("change_events", [])

    # 1. Revert conflict: later EMERGENCY- commit on same object
    later_emergency = [
        ev for ev in changes
        if str(ev.get("message", "")).startswith("EMERGENCY-") or ev.get("change_record")
    ]
    revert_conflict = len(later_emergency) > 0

    # 2. Sync deny window active
    sync_windows = ctx.get("sync_windows", [])
    deny_window_active = any(w.get("kind") == "deny" and w.get("active", True) for w in sync_windows)

    # 3. Flux slow kustomization (e.g. 10m interval silently reverts out-of-band fix)
    controllers = ctx.get("controllers", [])
    flux_slow = any(
        "flux" in str(c.get("name", "")).lower() and (c.get("self_heal") or c.get("interval") or c.get("prune"))
        for c in controllers
    )

    return {
        "revert_conflict": revert_conflict,
        "preserved_emergency_records": [
            ev.get("change_record") or ev.get("sha") for ev in later_emergency if ev.get("change_record") or ev.get("sha")
        ],
        "resolution_strategy": "field_level_patch" if revert_conflict else "standard_revert",
        "deny_sync_window_active": deny_window_active,
        "flux_slow_reversion_risk": flux_slow,
    }


def run_remediation_saga(
    incident_id: str,
    action: str,
    target: str,
    field: str | None,
    to_value: str | None,
    idempotency_key: str,
    autonomy_level: str,
    approved: bool,
    hazards: dict[str, Any],
    inject_failure_at_step: str | None = None,
) -> dict[str, Any]:
    """Execute GitOps remediation as a compensable Saga (safety -> PR -> approval/CI -> sync -> verify)."""
    steps: list[SagaStep] = []

    # Step 1: Safety Chain
    s_ctx = SafetyContext(
        action=action,
        target=target,
        autonomy_level=autonomy_level,
        self_heal_active=hazards.get("flux_slow_reversion_risk", False),
        deny_sync_window_active=hazards.get("deny_sync_window_active", False),
        idempotency_key=idempotency_key,
        approved=approved,
    )
    gate = evaluate_safety_chain(s_ctx)
    if not gate["allowed"]:
        steps.append(SagaStep("safety_gate", "failed", f"Blocked by {gate['blocked_by']}: {gate['reason']}"))
        return {
            "incident_id": incident_id,
            "status": "blocked_by_safety_gate",
            "strategy": hazards.get("resolution_strategy", "standard_revert"),
            "steps": [s.__dict__ for s in steps],
            "compensations_run": [],
        }
    steps.append(SagaStep("safety_gate", "completed", "Safety chain passed", compensation="none"))

    # Step 2: Open Revert PR (field-level patch if revert_conflict)
    strategy = hazards.get("resolution_strategy", "standard_revert")
    pr_detail = (
        f"Opened field-level PR on {target} ({field} -> {to_value}), preserving {hazards.get('preserved_emergency_records')}"
        if strategy == "field_level_patch"
        else f"Opened revert PR on {target}"
    )
    if inject_failure_at_step == "open_pr":
        steps.append(SagaStep("open_pr", "failed", "Git remote rejected PR"))
        return _compensate_saga(incident_id, strategy, steps)
    steps.append(SagaStep("open_pr", "completed", pr_detail, compensation="close_revert_pr"))

    # Step 3: CI & Human Approval
    if inject_failure_at_step == "ci_and_approval":
        steps.append(SagaStep("ci_and_approval", "failed", "CI policy check failed"))
        return _compensate_saga(incident_id, strategy, steps)
    steps.append(SagaStep("ci_and_approval", "completed", "CI passed and human approval verified", compensation="revert_merge_commit"))

    # Step 4: GitOps Sync Confirmed
    if inject_failure_at_step == "gitops_sync":
        steps.append(SagaStep("gitops_sync", "failed", "Argo CD/Flux sync timed out"))
        return _compensate_saga(incident_id, strategy, steps)
    sync_note = "GitOps sync confirmed"
    if hazards.get("flux_slow_reversion_risk"):
        sync_note += " (Flux slow interval: out-of-band fixes would be overwritten; Git PR required)"
    steps.append(SagaStep("gitops_sync", "completed", sync_note, compensation="rollback_sync_revision"))

    return {
        "incident_id": incident_id,
        "status": "remediation_applied_pending_verify",
        "strategy": strategy,
        "hazards": hazards,
        "steps": [s.__dict__ for s in steps],
        "compensations_run": [],
    }


def _compensate_saga(incident_id: str, strategy: str, steps: list[SagaStep]) -> dict[str, Any]:
    """Run compensations in reverse order for all completed steps."""
    compensations: list[str] = []
    for s in reversed(steps):
        if s.status == "completed" and s.compensation and s.compensation != "none":
            s.status = "compensated"
            compensations.append(s.compensation)
    return {
        "incident_id": incident_id,
        "status": "compensated_and_escalated",
        "strategy": strategy,
        "steps": [s.__dict__ for s in steps],
        "compensations_run": compensations,
    }
