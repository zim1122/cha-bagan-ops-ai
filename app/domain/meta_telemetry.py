"""Meta-Observability & Self-Telemetry (R13): platform spans, counters, dead-man's switch, degraded mode."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class SelfTelemetryRegistry:
    """Tracks the platform's own stage latencies, tool calls, LLM calls, and dependency health."""

    spans: list[dict[str, Any]] = field(default_factory=list)
    stage_counts: dict[str, int] = field(default_factory=dict)
    llm_calls: int = 0
    llm_failures: int = 0
    last_heartbeat: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    degraded_components: dict[str, str] = field(default_factory=dict)

    def record_span(self, stage: str, incident_id: str, status: str = "OK", detail: str = "") -> None:
        self.stage_counts[stage] = self.stage_counts.get(stage, 0) + 1
        self.last_heartbeat = datetime.now(timezone.utc).isoformat()
        self.spans.append(
            {
                "stage": stage,
                "incident_id": incident_id,
                "status": status,
                "detail": detail,
                "timestamp": self.last_heartbeat,
            }
        )
        # Keep bounded in-memory ring buffer
        if len(self.spans) > 200:
            self.spans = self.spans[-200:]

    def mark_degraded(self, component: str, reason: str) -> None:
        self.degraded_components[component] = reason

    def clear_degraded(self, component: str) -> None:
        self.degraded_components.pop(component, None)

    def deadman_status(self) -> dict[str, Any]:
        return {
            "alive": True,
            "last_heartbeat": self.last_heartbeat,
            "degraded_mode": len(self.degraded_components) > 0,
            "degraded_components": dict(self.degraded_components),
        }

    def snapshot(self) -> dict[str, Any]:
        return {
            "stage_counts": dict(self.stage_counts),
            "llm_calls": self.llm_calls,
            "llm_failures": self.llm_failures,
            "recent_spans": self.spans[-20:],
            "deadman": self.deadman_status(),
        }

