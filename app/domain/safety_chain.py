"""Chain of Responsibility safety gate (Section 19, Figure 10)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class SafetyContext:
    action: str
    target: str
    autonomy_level: str
    human_change_hold: bool = False
    is_emergency: bool = False
    self_heal_active: bool = False
    deny_sync_window_active: bool = False
    idempotency_key: str | None = None
    approved: bool = False
    requires_approval: bool = False
    blast_radius_wide: bool = False
    kill_switch: bool = False
    decisions: list[dict[str, Any]] = field(default_factory=list)


class SafetyHandler(Protocol):
    name: str
    def check(self, ctx: SafetyContext) -> tuple[bool, str]: ...


class KillSwitchGuard:
    name = "kill_switch"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.kill_switch:
            return False, "Kill switch is active: all incidents dropped to L0 (observe only)."
        return True, "kill_switch_off"


class HumanRecencyGuard:
    name = "human_change_hold"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.human_change_hold and not ctx.approved:
            return False, "Target changed by a human within hold window; approval required."
        return True, "no_recent_human_hold"


class EmergencyPatternGuard:
    name = "emergency_pattern"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.is_emergency and not ctx.approved:
            return False, "Target carries EMERGENCY- pattern; explicit human approval required."
        return True, "no_emergency_hold"


class SelfHealControllerGuard:
    name = "self_heal_controller"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.self_heal_active and not ctx.deny_sync_window_active:
            return False, "Self-healing GitOps controller owns target; direct mutation would flap. Use GitOps PR."
        if ctx.self_heal_active and ctx.deny_sync_window_active:
            return True, "deny_sync_window_active: self-heal suspended"
        return True, "no_self_heal_conflict"


class SyncWindowGuard:
    name = "sync_window"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.deny_sync_window_active and ctx.action in ("gitops_sync", "argocd_sync", "sync_application") and not ctx.approved:
            return False, "GitOps deny sync window is active; sync blocked until window closes or approved override."
        if ctx.deny_sync_window_active:
            return True, "deny_sync_window_noted: self-heal suspended during deny window"
        return True, "no_deny_sync_window"


class IdempotencyGuard:
    name = "idempotency"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if not ctx.idempotency_key:
            return False, "Missing idempotency_key for action."
        return True, "idempotency_key_present"


class BlastRadiusGuard:
    name = "blast_radius"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.blast_radius_wide and not ctx.approved:
            return False, "Wide blast radius requires explicit human approval."
        return True, "blast_radius_acceptable"


class AutonomyLevelGuard:
    name = "autonomy_level"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if ctx.autonomy_level not in ("L0", "L1", "L2", "L3"):
            return False, f"Invalid autonomy level '{ctx.autonomy_level}'."
        if ctx.autonomy_level == "L0":
            return False, "Autonomy level L0 (observe only) does not permit execution."
        return True, f"autonomy_{ctx.autonomy_level}_in_range"


class ApprovalGuard:
    name = "approval"
    def check(self, ctx: SafetyContext) -> tuple[bool, str]:
        if (ctx.requires_approval or ctx.autonomy_level in ("L1", "L2")) and not ctx.approved:
            return False, f"Named human approval required for autonomy {ctx.autonomy_level}."
        return True, "approval_satisfied"


DEFAULT_SAFETY_CHAIN: list[SafetyHandler] = [
    KillSwitchGuard(),
    HumanRecencyGuard(),
    EmergencyPatternGuard(),
    SelfHealControllerGuard(),
    SyncWindowGuard(),
    IdempotencyGuard(),
    BlastRadiusGuard(),
    AutonomyLevelGuard(),
    ApprovalGuard(),
]


def evaluate_safety_chain(ctx: SafetyContext, chain: list[SafetyHandler] | None = None) -> dict[str, Any]:
    """Run the Chain of Responsibility safety gate; stops on first refusal and names the guard."""
    handlers = chain or DEFAULT_SAFETY_CHAIN
    for h in handlers:
        ok, reason = h.check(ctx)
        ctx.decisions.append({"guard": h.name, "passed": ok, "reason": reason})
        if not ok:
            return {
                "allowed": False,
                "blocked_by": h.name,
                "reason": reason,
                "chain_trace": ctx.decisions,
            }
    return {
        "allowed": True,
        "blocked_by": None,
        "reason": "all_guards_passed",
        "chain_trace": ctx.decisions,
    }

