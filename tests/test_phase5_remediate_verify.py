"""Phase 5 tests: R4-R6, R11-R13 (GitOps Saga, compensations, Scenario M, and self-telemetry)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.adapters.advanced_loader import load_advanced_scenario
from app.api.main import create_app
from app.domain.remediate import analyze_gitops_hazards, run_remediation_saga
from app.domain.verify import evaluate_verification


def test_gitops_variants_and_saga_compensations() -> None:
    # 1. gitops-revert-conflict -> field-level patch preserving EMERGENCY- CHG-2207
    raw_rc = load_advanced_scenario("gitops-revert-conflict")
    hazards_rc = analyze_gitops_hazards(raw_rc)
    assert hazards_rc["revert_conflict"] is True
    assert hazards_rc["resolution_strategy"] == "field_level_patch"

    res_ok = run_remediation_saga(
        incident_id="INC-RC-1",
        action="open_revert_pr",
        target="DestinationRule/ledger-service",
        field="trafficPolicy.connectionPool.tcp.maxConnections",
        to_value="200",
        idempotency_key="saga-rc-1",
        autonomy_level="L1",
        approved=True,
        hazards=hazards_rc,
    )
    assert res_ok["status"] == "remediation_applied_pending_verify"
    assert res_ok["strategy"] == "field_level_patch"

    # 2. Saga failure at gitops_sync runs reverse compensations
    res_fail = run_remediation_saga(
        incident_id="INC-RC-2",
        action="open_revert_pr",
        target="DestinationRule/ledger-service",
        field="trafficPolicy.connectionPool.tcp.maxConnections",
        to_value="200",
        idempotency_key="saga-rc-2",
        autonomy_level="L1",
        approved=True,
        hazards=hazards_rc,
        inject_failure_at_step="gitops_sync",
    )
    assert res_fail["status"] == "compensated_and_escalated"
    assert res_fail["compensations_run"] == ["revert_merge_commit", "close_revert_pr"]

    # 3. gitops-flux-slow -> detects Flux self-heal interval
    raw_fs = load_advanced_scenario("gitops-flux-slow")
    hazards_fs = analyze_gitops_hazards(raw_fs)
    assert hazards_fs["flux_slow_reversion_risk"] is True


def test_scenario_m_metastable_retry_storm_verification() -> None:
    raw_m = load_advanced_scenario("M")
    ver = evaluate_verification(cause_removed=True, raw=raw_m, symptom_resolved_override=False)
    assert ver["cause_removed"] is True
    assert ver["symptom_resolved"] is False
    assert ver["verified"] is False
    assert ver["status"] == "cause_removed_symptom_persists"
    assert ver["recommended_action"] == "hold_load_shedding_step"
    assert ver["loop_prevented"] is True


def test_api_saga_and_self_telemetry(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'phase5.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201

    r_saga = client.post("/incidents/INC-A-001/remediate/saga?idempotency_key=k-saga-1&approved=true")
    assert r_saga.status_code == 200
    assert r_saga.json()["status"] == "remediation_applied_pending_verify"

    r_self = client.get("/telemetry/self")
    assert r_self.status_code == 200
    assert r_self.json()["stage_counts"]["remediate_saga"] == 1

    r_dm = client.get("/health/deadman")
    assert r_dm.status_code == 200
    assert r_dm.json()["alive"] is True

