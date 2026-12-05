"""Domain Events (Observer pattern) & Event Sourcing / CQRS projection builder (Section 19)."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass
class DomainEvent:
    event_type: str
    entity_id: str
    actor: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DomainEventBus:
    """In-process publish/subscribe event bus decoupling domain stages from AuditStore, Notifier & UI."""

    def __init__(self) -> None:
        self._subscribers: dict[str, list[Callable[[DomainEvent], None]]] = {}

    def subscribe(self, event_type_or_star: str, handler: Callable[[DomainEvent], None]) -> None:
        self._subscribers.setdefault(event_type_or_star, []).append(handler)

    def publish(self, event: DomainEvent) -> None:
        for handler in self._subscribers.get(event.event_type, []):
            handler(event)
        for handler in self._subscribers.get("*", []):
            handler(event)


def rebuild_incident_from_events(events: list[dict[str, Any]]) -> dict[str, Any]:
    """CQRS / Event-Sourcing projector: reconstruct incident state & dashboard projection from history stream."""
    projection: dict[str, Any] = {
        "incident_id": events[0].get("entity_id") if events else None,
        "status": "DETECTED",
        "severity": None,
        "service": None,
        "attribution_confirmed": None,
        "plan": None,
        "approvals": [],
        "actions_executed": [],
        "replayed_count": 0,
        "verification": None,
        "trajectories": [],
        "reopened_count": 0,
        "event_count": len(events),
    }

    for ev in events:
        etype = ev.get("event_type", "")
        payload = ev.get("payload") or {}
        if etype in ("SCENARIO_INGESTED", "ADVANCED_SCENARIO_INGESTED"):
            projection["status"] = payload.get("status", "ATTRIBUTED")
            projection["severity"] = payload.get("severity")
            projection["service"] = payload.get("service")
        elif etype in ("ATTRIBUTION_DECISION", "ATTRIBUTION_DECIDED"):
            dec = payload.get("decision")
            projection["attribution_confirmed"] = dec == "confirm"
            projection["status"] = "PLANNING" if dec == "confirm" else "MANUAL_REVIEW"
        elif etype == "INCIDENT_PATCHED":
            if payload.get("severity"):
                projection["severity"] = payload["severity"]
            if payload.get("status"):
                projection["status"] = payload["status"]
        elif etype in ("PLAN_CREATED", "PLAN_EDITED"):
            projection["plan"] = payload.get("plan") or payload
            if etype == "PLAN_CREATED":
                projection["status"] = "AWAITING_APPROVAL"
        elif etype in ("APPROVAL_RECORDED", "APPROVAL_DECIDED"):
            projection["approvals"].append({"actor": ev.get("actor"), **payload})
            dec = payload.get("decision")
            projection["status"] = (
                "REMEDIATING" if dec == "approve" else ("ESCALATED" if dec == "escalate" else "PLANNING")
            )
        elif etype == "APPROVAL_TIMEOUT_ESCALATED":
            projection["status"] = "ESCALATED"
        elif etype == "ACTION_EXECUTED":
            projection["actions_executed"].append(payload)
            if not payload.get("dry_run"):
                projection["status"] = payload.get("status", "VERIFYING")
        elif etype == "ACTION_REPLAYED":
            projection["replayed_count"] += 1
        elif etype == "VERIFICATION_RECORDED":
            projection["verification"] = payload
            projection["status"] = "VERIFYING" if (payload.get("cause_removed") and payload.get("symptom_resolved")) else "PLANNING"
        elif etype == "INCIDENT_CLOSED":
            projection["status"] = "CLOSED"
        elif etype == "INCIDENT_REOPENED":
            projection["reopened_count"] += 1
            projection["status"] = payload.get("target_status", "ATTRIBUTED")
        elif etype == "AGENT_TRAJECTORY":
            projection["trajectories"].append(payload)

    return projection
