"""Meta-Observability & Self-Telemetry (R13): platform spans, counters, dead-man's switch, degraded mode."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


def _default_14b_alerts() -> dict[str, dict[str, Any]]:
    return {
        "burn_threshold_crossed": {
            "state": "cleared",
            "condition": "burn_rate >= tier_threshold",
            "window": "1h/5m",
            "recovery_condition": "burn_rate < tier_threshold",
            "detail": "",
            "transitions": [],
        },
        "worker_stalled_or_queue_aged": {
            "state": "cleared",
            "condition": "queue_age_seconds > 60",
            "window": "5m",
            "recovery_condition": "queue_age_seconds <= 60",
            "detail": "",
            "transitions": [],
        },
        "self_heal_reverted_action": {
            "state": "cleared",
            "condition": "self_heal_conflict == true",
            "window": "5m",
            "recovery_condition": "gitops_pr_synced",
            "detail": "",
            "transitions": [],
        },
    }


@dataclass
class SelfTelemetryRegistry:
    """Tracks the platform's own stage latencies, tool calls, LLM calls, 14B alerts, and dependency health."""

    spans: list[dict[str, Any]] = field(default_factory=list)
    stage_counts: dict[str, int] = field(default_factory=dict)
    llm_calls: int = 0
    llm_failures: int = 0
    last_heartbeat: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    degraded_components: dict[str, str] = field(default_factory=dict)
    alerts: dict[str, dict[str, Any]] = field(default_factory=_default_14b_alerts)

    def set_alert(self, name: str, firing: bool, detail: str = "") -> dict[str, Any]:
        alert = self.alerts.setdefault(
            name,
            {"state": "cleared", "condition": "custom", "window": "5m", "recovery_condition": "cleared", "detail": "", "transitions": []},
        )
        new_state = "firing" if firing else "cleared"
        if alert["state"] != new_state:
            alert["transitions"].append(
                {
                    "from": alert["state"],
                    "to": new_state,
                    "detail": detail,
                    "at": datetime.now(timezone.utc).isoformat(),
                }
            )
        alert["state"] = new_state
        alert["detail"] = detail
        return alert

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
            "alerts": self.alerts,
            "deadman": self.deadman_status(),
        }

