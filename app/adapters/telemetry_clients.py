"""Telemetry query clients (Prometheus, Loki, Tempo) and OTLP semconv normalizer (R7, R9)."""
from __future__ import annotations

from typing import Any

import httpx

from app.domain.correlate import normalize_span_attributes

__all__ = ["TelemetryQueryClient", "normalize_span_attributes"]


class TelemetryQueryClient:
    """Bounded HTTP query client for Prometheus, Loki, and Tempo with degraded-mode reporting."""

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

    def query_prometheus(self, promql: str) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.get(f"{self.prom_url}/api/v1/query", params={"query": promql})
                r.raise_for_status()
                return {"status": "ok", "query": promql, "data": r.json()}
        except Exception as exc:
            return {"status": "degraded", "query": promql, "error": str(exc)}

    def query_loki(self, logql: str) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.get(f"{self.loki_url}/loki/api/v1/query_range", params={"query": logql, "limit": 50})
                r.raise_for_status()
                return {"status": "ok", "query": logql, "data": r.json()}
        except Exception as exc:
            return {"status": "degraded", "query": logql, "error": str(exc)}

    def query_tempo(self, traceql: str) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                r = client.get(f"{self.tempo_url}/api/search", params={"q": traceql, "limit": 20})
                r.raise_for_status()
                return {"status": "ok", "query": traceql, "data": r.json()}
        except Exception as exc:
            return {"status": "degraded", "query": traceql, "error": str(exc)}

