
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

    # Define the base directory for advanced scenario fixtures.
    base = Path(fixtures_dir) / "advanced"

    # Build the file path for a scenario (I-Q).
    candidate_scenario = base / f"scenario-{scenario_or_variant.upper()}.json"

    # Build the file path for a named variant.
    candidate_variant = base / "variants" / f"{scenario_or_variant}.json"

    # Check if the requested scenario file exists.
    if candidate_scenario.exists():
        # Read the JSON file and convert it into a Python dictionary.
        return json.loads(candidate_scenario.read_text(encoding="utf-8"))

    # Check if the requested variant file exists.
    if candidate_variant.exists():
        # Read the variant JSON file and return its contents.
        return json.loads(candidate_variant.read_text(encoding="utf-8"))

    # Raise an error if neither the scenario nor the variant is found.
    raise FileNotFoundError(f"Advanced scenario or variant '{scenario_or_variant}' not found.")
