"""Loader for Part II advanced scenarios (I-Q) and variants."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_advanced_scenario(
    scenario_or_variant: str,
    fixtures_dir: str | Path = "fixtures",
) -> dict[str, Any]:
    """Load an advanced scenario (I-Q) or named variant from fixtures/advanced/."""
    base = Path(fixtures_dir) / "advanced"
    candidate_scenario = base / f"scenario-{scenario_or_variant.upper()}.json"
    candidate_variant = base / "variants" / f"{scenario_or_variant}.json"

    if candidate_scenario.exists():
        return json.loads(candidate_scenario.read_text(encoding="utf-8"))
    if candidate_variant.exists():
        return json.loads(candidate_variant.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Advanced scenario or variant '{scenario_or_variant}' not found.")

