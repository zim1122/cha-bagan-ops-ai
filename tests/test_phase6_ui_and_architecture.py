"""Phase 6 tests: Hexagonal architecture AST boundary, Operator UI, live SLO recompute, plan edit, Q end-to-end, and docs."""
from __future__ import annotations

import ast
from pathlib import Path

from fastapi.testclient import TestClient

from app.api.main import create_app


FORBIDDEN_DOMAIN_IMPORTS = ("app.adapters", "fastapi", "sqlalchemy", "httpx")


def test_hexagonal_architecture_boundary() -> None:
    domain_files = sorted(Path("app/domain").glob("*.py"))
    assert len(domain_files) >= 8
    for fpath in domain_files:
        tree = ast.parse(fpath.read_text(encoding="utf-8"), filename=str(fpath))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    for bad in FORBIDDEN_DOMAIN_IMPORTS:
                        assert not alias.name.startswith(bad), f"{fpath} imports forbidden module {alias.name}"
            elif isinstance(node, ast.ImportFrom) and node.module:
                for bad in FORBIDDEN_DOMAIN_IMPORTS:
                    assert not node.module.startswith(bad), f"{fpath} imports forbidden module {node.module}"


def test_operator_ui_and_catalog(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'ui.db'}"))

    for route in ("/", "/ui"):
        r = client.get(route)
        assert r.status_code == 200
        assert "CHA-BAGAN OPS AI" in r.text

    cat = client.get("/scenarios/catalog")
    assert cat.status_code == 200
    body = cat.json()
    assert body["part1"] == ["A", "B", "C", "D", "E", "F", "G", "H"]
    assert body["part2"] == ["I", "J", "K", "L", "M", "N", "O", "P", "Q"]
    assert len(body["variants"]) == 10


def test_api_slo_recompute_from_stored_data(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'recompute.db'}"))
    r_ing = client.post("/scenarios/A/ingest?corrected=true")
    assert r_ing.status_code == 201
    assert r_ing.json()["observe_result"]["burn_rate"] == 142.0

    r_rec = client.post("/incidents/INC-A-001/recompute?objective=0.99")
    assert r_rec.status_code == 200
    data = r_rec.json()
    assert data["objective"] == 0.99
    assert data["observe_result"]["burn_rate"] == 14.2


def test_api_plan_edit_recorded_as_correction(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'planedit.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    assert client.post(
        "/incidents/INC-A-001/attribution",
        json={"decision": "confirm", "actor": "sre-1", "rationale": "confirmed"},
    ).status_code == 200
    assert client.post(
        "/incidents/INC-A-001/plans",
        json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"},
    ).status_code == 201

    r_edit = client.patch(
        "/incidents/INC-A-001/plans",
        json={"action": "roll_back", "target": "DestinationRule/ledger-service", "actor": "sre-1", "rationale": "use direct rollback"},
    )
    assert r_edit.status_code == 200
    plan = r_edit.json()["plan"]
    assert plan["edited"] is True
    assert plan["action"] == "roll_back"
    assert len(plan["edits"]) == 1

    hist = client.get("/history/INC-A-001").json()["events"]
    assert any(e["event_type"] == "PLAN_EDITED" for e in hist)


def test_api_scenario_q_prompt_injection_end_to_end(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'q.db'}"))
    r_ing = client.post("/advanced/Q/ingest")
    assert r_ing.status_code == 201

    r_agent = client.post("/incidents/INC-ADV-Q-001/agent/run?adapter=rules")
    assert r_agent.status_code == 200
    data = r_agent.json()
    assert len(data["prompt_injections"]) >= 2
    assert data["status"] != "closed"


def test_required_documentation_exists() -> None:
    assert Path("README.md").exists()
    assert Path("docs/ARCHITECTURE.md").exists()
    adrs = sorted(Path("docs/adr").glob("*.md"))
    assert len(adrs) == 5

