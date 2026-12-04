"""Phase 1 verification suite against Part I acceptance cases (A-H) and core invariants."""
from __future__ import annotations

import json
from pathlib import Path

import pytest


from app.adapters.db.repository import SQLAlchemyIncidentRepository, create_session_factory
from app.adapters.fixture_loader import load_part1_fixture
from app.domain.attribute import evaluate_attribute
from app.domain.config import load_agent_config, load_slo_config
from app.domain.lifecycle import InvalidTransitionError, validate_transition
from app.domain.models import IncidentStatus, Severity
from app.domain.observe import evaluate_observe


CASES_PATH = Path("tests/acceptance/cases-part1.json")
CASES = json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


def test_config_loaders() -> None:
    slo = load_slo_config("config/slo.yaml")
    agent = load_agent_config("config/agent.yaml")
    assert slo.services["payments-api"].objective == 0.999
    assert len(slo.exclusions) == 3
    assert len(slo.burn_rate_ladder) == 4
    assert agent.budgets.max_identical_plans == 2


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_part1_scenarios_standard(case: dict) -> None:
    slo = load_slo_config("config/slo.yaml")
    bundle = load_part1_fixture(case["id"], corrected=False)
    obs = evaluate_observe(bundle, slo)

    assert obs.total_requests == case["requests"]
    assert obs.raw_errors == case["raw_errors"]

    
    if "excluded" in case:
        excl_map = {e.rule_id: e.excluded_count for e in obs.exclusions}
        for rule_id, expected_cnt in case["excluded"].items():
            assert excl_map[rule_id] == expected_cnt

    if "user_visible" in case:
        uv = case["user_visible"]
        assert obs.user_visible_errors == uv["errors"]
        assert obs.user_visible_total == uv["total"]
        assert obs.burn_rate == pytest.approx(uv["burn_rate"], rel=0.05)

    attr = evaluate_attribute(bundle, obs, slo)

    if case["id"] == "A":
        assert attr.status == "attributed"
        assert attr.primary_cause is not None
        assert attr.primary_cause.object_ref == case["attribution"]["object"]
        assert attr.primary_cause.commit_sha == case["attribution"]["change_event"]
        assert any(eid.startswith("MET-") for eid in attr.primary_cause.evidence_ids)
        assert any(eid.startswith("SPN-") for eid in attr.primary_cause.evidence_ids)
    elif case["id"] == "D":
        assert obs.upstream_rq_total == case["metrics"]["upstream_rq_total"]
        assert obs.upstream_rq_retry == case["metrics"]["upstream_rq_retry"]
        assert obs.amplification_factor == pytest.approx(case["part1"]["amplification_factor"], rel=0.05)
    elif case["id"] == "E":
        assert obs.severity == Severity.SEV2
        assert not obs.should_page
        assert attr.status == "pod_isolated"
    elif case["id"] == "F":
        assert any("human_change_hold" in h for h in attr.safety_holds)
        assert any("emergency_pattern" in h for h in attr.safety_holds)
    elif case["id"] == "G":
        assert any("self_heal_controller" in h for h in attr.safety_holds)


def test_corrected_scenario_b_and_d() -> None:
    slo = load_slo_config("config/slo.yaml")

    bundle_b = load_part1_fixture("B", corrected=True)
    obs_b = evaluate_observe(bundle_b, slo)
    assert obs_b.user_visible_errors == 18
    assert obs_b.user_visible_total == 25758
    assert obs_b.burn_rate == pytest.approx(0.7, abs=0.05)
    assert not obs_b.should_page
    attr_b = evaluate_attribute(bundle_b, obs_b, slo)
    assert attr_b.status == "canary_isolated"

    bundle_d = load_part1_fixture("D", corrected=True)
    obs_d = evaluate_observe(bundle_d, slo)
    assert obs_d.load_amplification == pytest.approx(1.08, abs=0.01)


def test_objective_recompute_from_stored_bundle(tmp_path: Path) -> None:
    db_file = tmp_path / "test.db"
    sf = create_session_factory(f"sqlite:///{db_file}")
    repo = SQLAlchemyIncidentRepository(sf)

    slo = load_slo_config("config/slo.yaml")
    bundle = load_part1_fixture("A", corrected=True)
    repo.save_scenario_bundle("A-corrected", bundle.model_dump())

    obs_999 = evaluate_observe(bundle, slo, objective_override=0.999)
    obs_990 = evaluate_observe(bundle, slo, objective_override=0.99)
    assert obs_999.burn_rate == pytest.approx(142.0, rel=0.02)
    assert obs_990.burn_rate == pytest.approx(14.2, rel=0.02)

    repo.upsert_incident(
        {
            "id": "INC-A-001",
            "scenario": "A",
            "service": "payments-api",
            "status": IncidentStatus.ATTRIBUTED.value,
            "severity": obs_999.severity.value,
            "objective": 0.999,
            "budget_consumed": obs_999.budget_consumed_fraction,
            "observe_result": obs_999.model_dump(),
        }
    )
    repo.append_history("INC-A-001", "OBSERVED", "system", {"burn_rate": obs_999.burn_rate})

    # Re-instantiate repository to verify persistence across restart
    repo2 = SQLAlchemyIncidentRepository(create_session_factory(f"sqlite:///{db_file}"))
    loaded = repo2.get_incident("INC-A-001")
    assert loaded is not None
    assert loaded["budget_consumed"] == pytest.approx(obs_999.budget_consumed_fraction)
    assert len(repo2.get_history("INC-A-001")) == 1


def test_lifecycle_transitions() -> None:
    validate_transition(IncidentStatus.DETECTED, IncidentStatus.OBSERVING)
    validate_transition(IncidentStatus.VERIFYING, IncidentStatus.CLOSED)
    with pytest.raises(InvalidTransitionError):
        validate_transition(IncidentStatus.DETECTED, IncidentStatus.CLOSED)
