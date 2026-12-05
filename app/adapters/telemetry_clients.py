"""Telemetry query adapters (Prometheus, Loki, Tempo live HTTP + local Fixture adapter) (R7, R9, Section 19)."""
from __future__ import annotations

import os
from typing import Any

import httpx

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.fixture_loader import load_part1_fixture
from app.domain.correlate import normalize_span_attributes
from app.domain.resilience import Bulkhead, CircuitBreaker, RetryBudget

__all__ = [
    "FixtureTelemetryAdapter",
    "TelemetryQueryClient",
    "build_telemetry_adapter",
    "normalize_span_attributes",
]


class FixtureTelemetryAdapter:
    """Local deterministic telemetry adapter serving MetricsQuery, LogQuery, and TraceQuery from fixtures."""

    adapter_name = "fixture"

    def __init__(self, scenario: str = "A", corrected: bool = True, fixtures_dir: str = "fixtures") -> None:
        self.scenario = scenario
        self.corrected = corrected
        self.fixtures_dir = fixtures_dir

    def _load(self) -> dict[str, Any]:
        if self.scenario.upper() in ("I", "J", "K", "L", "M", "N", "O", "P", "Q"):
            return load_advanced_scenario(self.scenario, fixtures_dir=self.fixtures_dir)
        return load_part1_fixture(self.scenario, fixtures_dir=self.fixtures_dir, corrected=self.corrected).model_dump()

    def query_prometheus(self, promql: str) -> dict[str, Any]:
        raw = self._load()
        series = raw.get("counters") or raw.get("metrics") or []
        return {"status": "ok", "adapter": self.adapter_name, "query": promql, "count": len(series), "data": series[:5]}

    def query_loki(self, logql: str) -> dict[str, Any]:
        raw = self._load()
        logs = raw.get("logs") or raw.get("otlp", {}).get("logs", {}).get("resourceLogs", [])
        return {"status": "ok", "adapter": self.adapter_name, "query": logql, "count": len(logs), "data": logs[:5]}

    def query_tempo(self, traceql: str) -> dict[str, Any]:
        raw = self._load()
        spans = raw.get("spans") or raw.get("otlp", {}).get("traces", {}).get("resourceSpans", [])
        return {"status": "ok", "adapter": self.adapter_name, "query": traceql, "count": len(spans), "data": spans[:5]}


class TelemetryQueryClient:
    """Bounded live HTTP query client for Prometheus, Loki, and Tempo with CircuitBreaker, Bulkhead & RetryBudget."""

    adapter_name = "live"

    def __init__(
        self,
        prom_url: str = "http://localhost:9090",
        loki_url: str = "http://localhost:3100",
        tempo_url: str = "http://localhost:3200",
        timeout_seconds: float = 3.0,
    ) -> None:
        self.prom_url = prom_url.rstrip("/")
        self.loki_url = loki_url.rstrip("/")
        self.tempo_url = tempo_url.rstrip("/")
        self.timeout = timeout_seconds
        self.breakers = {
            "prometheus": CircuitBreaker("prometheus", failure_threshold=2, recovery_timeout_seconds=15.0),
            "loki": CircuitBreaker("loki", failure_threshold=2, recovery_timeout_seconds=15.0),
            "tempo": CircuitBreaker("tempo", failure_threshold=2, recovery_timeout_seconds=15.0),
        }
        self.bulkheads = {
            "prometheus": Bulkhead("prometheus", max_concurrent=4),
            "loki": Bulkhead("loki", max_concurrent=4),
            "tempo": Bulkhead("tempo", max_concurrent=4),
        }
        self.retry_budget = RetryBudget(max_retries=2, window_seconds=60.0)

    def _bounded_get(self, backend: str, url: str, params: dict[str, Any]) -> dict[str, Any]:
        def _do() -> dict[str, Any]:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.get(url, params=params)
                r.raise_for_status()
                return r.json()

        return self.bulkheads[backend].call(lambda: self.breakers[backend].call(_do))

    def query_prometheus(self, promql: str) -> dict[str, Any]:
        try:
            payload = self._bounded_get("prometheus", f"{self.prom_url}/api/v1/query", {"query": promql})
            return {"status": "ok", "adapter": self.adapter_name, "query": promql, "data": payload}
        except Exception as exc:
            return {
                "status": "degraded",
                "adapter": self.adapter_name,
                "breaker_state": self.breakers["prometheus"].state,
                "query": promql,
                "error": str(exc),
            }

    def query_loki(self, logql: str) -> dict[str, Any]:
        try:
            payload = self._bounded_get("loki", f"{self.loki_url}/loki/api/v1/query_range", {"query": logql, "limit": 50})
            return {"status": "ok", "adapter": self.adapter_name, "query": logql, "data": payload}
        except Exception as exc:
            return {
                "status": "degraded",
                "adapter": self.adapter_name,
                "breaker_state": self.breakers["loki"].state,
                "query": logql,
                "error": str(exc),
            }

    def query_tempo(self, traceql: str) -> dict[str, Any]:
        try:
            payload = self._bounded_get("tempo", f"{self.tempo_url}/api/search", {"q": traceql, "limit": 20})
            return {"status": "ok", "adapter": self.adapter_name, "query": traceql, "data": payload}
        except Exception as exc:
            return {
                "status": "degraded",
                "adapter": self.adapter_name,
                "breaker_state": self.breakers["tempo"].state,
                "query": traceql,
                "error": str(exc),
            }


def build_telemetry_adapter(
    mode: str | None = None,
    scenario: str = "A",
) -> FixtureTelemetryAdapter | TelemetryQueryClient:
    """Factory selecting Telemetry adapter from config/env (supports live swap without code change)."""
    selected = (mode or os.getenv("TELEMETRY_ADAPTER", "fixture")).strip().lower()
    if selected == "live":
        return TelemetryQueryClient()
    if selected == "fixture":
        return FixtureTelemetryAdapter(scenario=scenario)
    raise ValueError(f"Unsupported telemetry adapter '{selected}'")


