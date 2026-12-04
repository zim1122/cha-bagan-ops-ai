"""Fixture loader adapter: expands compact Part I and corrected fixtures into ScenarioBundle."""
from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path

from app.domain.models import (
    ConfigRevision,
    LogLine,
    MetricSeries,
    RequestObservation,
    ScenarioBundle,
    TraceSpan,
)


def load_part1_fixture(
    scenario: str,
    fixtures_dir: str | Path = "fixtures",
    corrected: bool = False,
) -> ScenarioBundle:
    """Load a Part I scenario (A-H) in standard or Section 17 corrected form."""
    base = Path(fixtures_dir)
    if corrected:
        path = base / "corrected" / f"scenario-{scenario.upper()}.compact.json"
    else:
        path = base / f"scenario-{scenario.upper()}.compact.json"

    raw = json.loads(path.read_text(encoding="utf-8"))
    start_dt = datetime.fromisoformat(raw["window"]["start"])

    cols: list[str] = raw["request_observations"]["columns"]
    rows: list[list] = raw["request_observations"]["rows"]
    requests: list[RequestObservation] = []
    for idx, row in enumerate(rows, start=1):
        rec = dict(zip(cols, row))
        ts = (start_dt + timedelta(seconds=rec["timestamp"])).isoformat()
        requests.append(
            RequestObservation(
                id=f"REQ-{idx:05d}",
                timestamp=ts,
                route=rec["route"],
                service=rec["service"],
                outcome=rec["outcome"],
                attempt_number=rec["attempt_number"],
                is_canary=rec["is_canary"],
                mesh_rejected=rec["mesh_rejected"],
                latency_ms=rec["latency_ms"],
            )
        )

    return ScenarioBundle(
        scenario=raw["scenario"],
        title=raw["title"],
        reading=raw.get("reading", "corrected" if corrected else "part1"),
        window=raw["window"],
        context=raw.get("context", {}),
        requests=requests,
        metrics=[MetricSeries.model_validate(m) for m in raw.get("metric_series", [])],
        logs=[LogLine.model_validate(l) for l in raw.get("log_lines", [])],
        spans=[TraceSpan.model_validate(s) for s in raw.get("trace_spans", [])],
        revisions=[ConfigRevision.model_validate(r) for r in raw.get("config_revisions", [])],
    )

