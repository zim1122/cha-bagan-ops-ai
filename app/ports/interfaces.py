"""Section 19 Hexagonal Architecture port contracts (driven and driving ports)."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from app.domain.config import AgentConfig


@runtime_checkable
class MetricsQuery(Protocol):
    """Driven port for PromQL / metrics queries."""

    def query_prometheus(self, promql: str) -> dict[str, Any]: ...


@runtime_checkable
class LogQuery(Protocol):
    """Driven port for LogQL / log queries."""

    def query_loki(self, logql: str) -> dict[str, Any]: ...


@runtime_checkable
class TraceQuery(Protocol):
    """Driven port for TraceQL / distributed trace queries."""

    def query_tempo(self, traceql: str) -> dict[str, Any]: ...


@runtime_checkable
class ChangeEvent(Protocol):
    """Driven port for querying change events across Git, GitOps, K8s audit, and feature flags."""

    def list_changes(self, target: str | None = None) -> list[dict[str, Any]]: ...


@runtime_checkable
class Remediation(Protocol):
    """Driven port for executing or proposing remediation actions (simulated or Git PR)."""

    def execute_action(
        self,
        action: str,
        target: str,
        idempotency_key: str,
        dry_run: bool = False,
    ) -> dict[str, Any]: ...


@runtime_checkable
class Reasoning(Protocol):
    """Driven port for bounded reasoning adapters (rules | llm | fault)."""

    def __call__(self, prompt: str, agent_config: AgentConfig) -> str: ...


@runtime_checkable
class Notification(Protocol):
    """Driven port for emitting operator notifications and paging events."""

    def notify(self, topic: str, payload: dict[str, Any]) -> dict[str, Any]: ...


@runtime_checkable
class AuditStore(Protocol):
    """Driven port for append-only audit trail and health persistence."""

    def append_history(self, entity_id: str, event_type: str, actor: str, payload: dict[str, Any]) -> None: ...
    def get_history(self, entity_id: str) -> list[dict[str, Any]]: ...
    def check_health(self) -> bool: ...


@runtime_checkable
class Clock(Protocol):
    """Driven port providing current UTC time for deterministic testing and hold windows."""

    def now_utc(self) -> datetime: ...


@runtime_checkable
class IncidentCommand(Protocol):
    """Driving port exposing incident ingestion, inspection, and human decision commands."""

    def get_incident(self, incident_id: str) -> dict[str, Any] | None: ...
    def list_incidents(
        self,
        severity: str | None = None,
        status: str | None = None,
        service: str | None = None,
    ) -> list[dict[str, Any]]: ...

