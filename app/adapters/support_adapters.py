"""Supporting adapters for ChangeEvent, Notification, and Clock Section 19 ports."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.fixture_loader import load_part1_fixture
from app.domain.events import DomainEvent


class FixtureChangeEventAdapter:
    """Implements ChangeEvent port from Part I and Part II fixture repositories."""

    def __init__(self, scenario: str = "I", fixtures_dir: str = "fixtures") -> None:
        self.scenario = scenario
        self.fixtures_dir = fixtures_dir

    def list_changes(self, target: str | None = None) -> list[dict[str, Any]]:
        if self.scenario.upper() in ("I", "J", "K", "L", "M", "N", "O", "P", "Q"):
            changes = load_advanced_scenario(self.scenario, self.fixtures_dir).get("change_events", [])
        else:
            bundle = load_part1_fixture(self.scenario, self.fixtures_dir, corrected=True)
            changes = [r.model_dump() for r in bundle.revisions]
        if target is None:
            return changes
        return [
            c for c in changes
            if target in str(c.get("path", "")) or target in str(c.get("object_name", ""))
        ]


class InMemoryNotificationAdapter:
    """Implements Notification port and can subscribe to DomainEventBus without coupling core to UI."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    def notify(self, topic: str, payload: dict[str, Any]) -> dict[str, Any]:
        msg = {"topic": topic, "payload": payload}
        self.sent.append(msg)
        return {"status": "sent", **msg}

    def on_domain_event(self, event: DomainEvent) -> None:
        self.notify(event.event_type, {"entity_id": event.entity_id, "actor": event.actor, **event.payload})


class SystemClockAdapter:
    """Production UTC clock adapter implementing the Clock port."""

    def now_utc(self) -> datetime:
        return datetime.now(timezone.utc)


class FixedClockAdapter:
    """Deterministic clock adapter for testing human-recency holds and approval timeouts."""

    def __init__(self, fixed_utc: datetime) -> None:
        self._fixed = fixed_utc if fixed_utc.tzinfo else fixed_utc.replace(tzinfo=timezone.utc)

    def now_utc(self) -> datetime:
        return self._fixed
