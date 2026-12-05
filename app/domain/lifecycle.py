"""Section 9 Incident Lifecycle State Machine."""
from __future__ import annotations

from app.domain.models import IncidentStatus


ALLOWED_TRANSITIONS: dict[IncidentStatus, set[IncidentStatus]] = {
    IncidentStatus.DETECTED: {
        IncidentStatus.OBSERVING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.OBSERVING: {
        IncidentStatus.ATTRIBUTED,
        IncidentStatus.CLOSED,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.ATTRIBUTED: {
        IncidentStatus.PLANNING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.PLANNING: {
        IncidentStatus.AWAITING_APPROVAL,
        IncidentStatus.REMEDIATING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.AWAITING_APPROVAL: {
        IncidentStatus.REMEDIATING,
        IncidentStatus.PLANNING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.REMEDIATING: {
        IncidentStatus.VERIFYING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.VERIFYING: {
        IncidentStatus.CLOSED,
        IncidentStatus.PLANNING,
        IncidentStatus.ESCALATED,
        IncidentStatus.MANUAL_REVIEW,
    },
    IncidentStatus.MANUAL_REVIEW: {
        IncidentStatus.ATTRIBUTED,
        IncidentStatus.PLANNING,
        IncidentStatus.ESCALATED,
        IncidentStatus.CLOSED,
    },
    IncidentStatus.ESCALATED: {
        IncidentStatus.PLANNING,
        IncidentStatus.MANUAL_REVIEW,
        IncidentStatus.CLOSED,
    },
    IncidentStatus.CLOSED: {
        IncidentStatus.OBSERVING,
        IncidentStatus.ATTRIBUTED,
    },
}


class InvalidTransitionError(ValueError):
    """Raised when an incident state transition violates Section 9 rules."""

    def __init__(self, current: IncidentStatus, target: IncidentStatus) -> None:
        self.current = current
        self.target = target
        super().__init__(f"Invalid transition from {current.value} to {target.value}")


def validate_transition(current: IncidentStatus, target: IncidentStatus) -> None:
    """Validate that transitioning from current to target is permitted."""
    if target not in ALLOWED_TRANSITIONS.get(current, set()):
        raise InvalidTransitionError(current, target)

