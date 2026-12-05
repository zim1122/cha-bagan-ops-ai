"""Phase 7 verification tests covering all 8 audit fixes (R1-R17 completeness)."""
from __future__ import annotations

from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.db.repository import SQLAlchemyIncidentRepository, create_session_factory
from app.adapters.fixture_loader import load_part1_fixture
from app.api.main import create_app
from app.domain.attribute import evaluate_attribute
from app.domain.attribute_advanced import evaluate_advanced_attribute
from app.domain.config import load_slo_config
from app.domain.correlate import correlate_signals
from app.domain.observe import evaluate_observe
from app.domain.observe_advanced import evaluate_advanced_observe
from app.worker import process_outbox_once


def test_fx_rates_cache_trap_excluded_in_m_n_o() -> None:
    slo = load_slo_config("config/slo.yaml")

    # Scenario M: ledger-service is the cause, fx-rates-cache is ruled out
    raw_m = load_advanced_scenario("M")
    obs_m = evaluate_advanced_observe(raw_m, slo)
    attr_m = evaluate_advanced_attribute(raw_m, obs_m, correlate_signals(raw_m, obs_m))
    assert attr_m["primary_cause"] is not None
    assert "fx-rates-cache" not in attr_m["primary_cause"]["path"]
    assert "ledger-service" in attr_m["primary_cause"]["path"]
    assert attr_m["cause_already_reverted"] is True

    # Scenario N: Gray failure -> slow pods, availability not firing, fx-rates-cache ruled out
    raw_n = load_advanced_scenario("N")
    obs_n = evaluate_advanced_observe(raw_n, slo)
    attr_n = evaluate_advanced_attribute(raw_n, obs_n, correlate_signals(raw_n, obs_n))
    assert obs_n["availability_sli_firing"] is False
    assert obs_n["latency_sli"]["firing"] is True
    assert attr_n["status"] == "gray_failure_slow_pods"
    assert any("fx-rates-cache" in r for r in attr_n["ruled_out"])

    # Scenario O: Alert storm -> collapsed into one incident with ledger-service cause
    raw_o = load_advanced_scenario("O")
    obs_o = evaluate_advanced_observe(raw_o, slo)
    attr_o = evaluate_advanced_attribute(raw_o, obs_o, correlate_signals(raw_o, obs_o))
    assert attr_o["primary_cause"] is not None
    assert "ledger-service" in attr_o["primary_cause"]["path"]
    assert attr_o["alert_storm"]["alerting_service_count"] >= 1


def test_r1_independent_metric_path_matches_request_path() -> None:
    slo = load_slo_config("config/slo.yaml")
    for sc in ("A", "B", "C", "D"):
        bundle = load_part1_fixture(sc, corrected=False)
        obs = evaluate_observe(bundle, slo)
        assert obs.metric_path["agrees_with_request_path"] is True
        assert obs.metric_path["user_visible_total"] == obs.user_visible_total
    obs_d = evaluate_observe(load_part1_fixture("D", corrected=False), slo)
    assert obs_d.metric_path["amplification_factor"] == 3.0


def test_r2_ruled_out_and_r4_safety_classifications(tmp_path: Path) -> None:
    slo = load_slo_config("config/slo.yaml")
    bundle_a = load_part1_fixture("A", corrected=False)
    obs_a = evaluate_observe(bundle_a, slo)
    attr_a = evaluate_attribute(bundle_a, obs_a, slo)
    assert len(attr_a.ruled_out) >= 2
    assert any("CFG-009" in r for r in attr_a.ruled_out)

    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'r4.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    assert client.post(
        "/incidents/INC-A-001/attribution",
        json={"decision": "confirm", "actor": "sre-1", "rationale": "ok"},
    ).status_code == 200
    r_plan = client.post(
        "/incidents/INC-A-001/plans",
        json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"},
    )
    assert r_plan.status_code == 201
    plan = r_plan.json()["plan"]
    assert plan["idempotency_class"] == "idempotent"
    assert plan["reversibility"] == "reversible"
    assert plan["blast_radius"] == "service_mesh_object"


def test_r8_openslo_and_prometheus_export(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'exp.db'}"))

    r_open = client.get("/slo/export?format=openslo")
    assert r_open.status_code == 200
    doc_open = yaml.safe_load(r_open.text)
    assert doc_open["apiVersion"] == "openslo/v1"
    assert doc_open["kind"] == "SLO"

    r_prom = client.get("/slo/export?format=prometheus")
    assert r_prom.status_code == 200
    doc_prom = yaml.safe_load(r_prom.text)
    rules = doc_prom["groups"][0]["rules"]
    assert len(rules) == 5  # 4 burn-rate tiers + scrape-gap no-data alert


def test_r13_three_14b_alerts_and_approval_timeout_escalation(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'r13.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201

    alerts = client.get("/telemetry/alerts").json()["alerts"]
    assert set(alerts.keys()) == {
        "burn_threshold_crossed",
        "worker_stalled_or_queue_aged",
        "self_heal_reverted_action",
    }
    assert alerts["burn_threshold_crossed"]["state"] == "firing"

    # Fire & clear worker alert
    assert client.post("/telemetry/alerts/worker_stalled_or_queue_aged?firing=true&detail=aged_75s").status_code == 200
    cleared = client.post("/telemetry/alerts/worker_stalled_or_queue_aged?firing=false&detail=drained").json()
    assert cleared["state"] == "cleared"
    assert len(cleared["transitions"]) == 2

    # Approval timeout escalates, never auto-approves
    assert client.post("/incidents/INC-A-001/attribution", json={"decision": "confirm", "actor": "sre-1", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/plans", json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"}).status_code == 201
    r_to = client.post("/incidents/INC-A-001/approvals/check-timeout?elapsed_minutes=15")
    assert r_to.status_code == 200
    assert r_to.json()["escalated"] is True
    assert r_to.json()["status"] == "ESCALATED"


def test_r14_learn_calibration_pir_and_correction_reuse(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'r14.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    assert client.post("/advanced/P/ingest").status_code == 201

    # Edit plan on INC-A-001 to prefer roll_back
    assert client.post("/incidents/INC-A-001/attribution", json={"decision": "confirm", "actor": "sre-1", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/plans", json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"}).status_code == 201
    assert client.patch(
        "/incidents/INC-A-001/plans",
        json={"action": "roll_back", "target": "DestinationRule/ledger-service", "actor": "sre-1", "rationale": "prefer roll_back"},
    ).status_code == 200

    # Later agent run on Scenario F (same target DestinationRule/ledger-service) adopts prior operator correction
    assert client.post("/scenarios/F/ingest").status_code == 201
    r_agent = client.post("/incidents/INC-F-001/agent/run?adapter=rules")
    assert r_agent.status_code == 200
    data = r_agent.json()
    assert data["proposed_plan"]["action"] == "roll_back"
    assert any(t["event"] == "OPERATOR_CORRECTION_APPLIED" for t in data["trajectory"])

    cal = client.get("/learn/calibration").json()
    assert cal["total_incidents"] == 3
    assert cal["abstained_count"] == 1
    assert cal["operator_corrections_count"] == 1

    pir = client.get("/incidents/INC-A-001/pir").json()
    assert pir["incident_id"] == "INC-A-001"
    assert "Post-Incident Review" in pir["markdown"]


def test_r17_separate_outbox_worker_processes_actions_once(tmp_path: Path) -> None:
    db_url = f"sqlite:///{tmp_path / 'worker.db'}"
    client = TestClient(create_app(database_url=db_url))

    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    assert client.post("/incidents/INC-A-001/attribution", json={"decision": "confirm", "actor": "sre-1", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/plans", json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"}).status_code == 201
    assert client.post("/incidents/INC-A-001/approvals", json={"decision": "approve", "actor": "sre-1", "role": "sre", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/actions", json={"idempotency_key": "wrk-1", "actor": "sre-1", "role": "sre"}).status_code == 200

    worker_repo = SQLAlchemyIncidentRepository(create_session_factory(db_url))
    assert process_outbox_once(worker_repo) == 1
    assert process_outbox_once(worker_repo) == 0  # idempotent drain
    hist = worker_repo.get_history("INC-A-001")
    assert sum(1 for e in hist if e["event_type"] == "OUTBOX_PROCESSED") == 1


def test_scenario_o_alert_storm_and_outlier_variants() -> None:
    slo = load_slo_config("config/slo.yaml")

    raw_o = load_advanced_scenario("O")
    obs_o = evaluate_advanced_observe(raw_o, slo)
    attr_o = evaluate_advanced_attribute(raw_o, obs_o, correlate_signals(raw_o, obs_o))
    assert attr_o["alert_storm"]["alerting_service_count"] >= 15
    assert attr_o["alert_storm"]["collapsed_into_single_incident"] is True
    assert attr_o["primary_cause"] is not None
    assert "ledger-service" in attr_o["primary_cause"]["path"]

    raw_partial = load_advanced_scenario("outlier-partial")
    obs_partial = evaluate_advanced_observe(raw_partial, slo)
    attr_partial = evaluate_advanced_attribute(raw_partial, obs_partial, correlate_signals(raw_partial, obs_partial))
    assert attr_partial["status"] == "attributed"
    assert attr_partial["mesh_classification"]["outlier_ejection_mode"] == "partial"
    assert "outlierDetection" in attr_partial["primary_cause"]["field"]

    raw_full = load_advanced_scenario("outlier-full")
    obs_full = evaluate_advanced_observe(raw_full, slo)
    attr_full = evaluate_advanced_attribute(raw_full, obs_full, correlate_signals(raw_full, obs_full))
    assert attr_full["status"] == "attributed"
    assert attr_full["mesh_classification"]["outlier_ejection_mode"] == "full"
    assert "outlierDetection" in attr_full["primary_cause"]["field"]


def test_part1_standard_scenario_b_canary_isolated() -> None:
    slo = load_slo_config("config/slo.yaml")
    bundle_b = load_part1_fixture("B", corrected=False)
    obs_b = evaluate_observe(bundle_b, slo)
    attr_b = evaluate_attribute(bundle_b, obs_b, slo)
    assert attr_b.status == "canary_isolated"
    assert attr_b.primary_cause is not None
    assert attr_b.primary_cause.object_ref == "canary-route"


def test_section9_reopen_and_section3_bst_display(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'reopen.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    assert client.post("/incidents/INC-A-001/attribution", json={"decision": "confirm", "actor": "sre-1", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/plans", json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"}).status_code == 201
    assert client.post("/incidents/INC-A-001/approvals", json={"decision": "approve", "actor": "sre-1", "role": "sre", "rationale": "ok"}).status_code == 200
    assert client.post("/incidents/INC-A-001/actions", json={"idempotency_key": "cls-1", "actor": "sre-1", "role": "sre"}).status_code == 200
    assert client.post("/incidents/INC-A-001/verification", json={"cause_removed": True, "symptom_resolved": True, "actor": "sre-1", "notes": "clean"}).status_code == 200
    assert client.post("/incidents/INC-A-001/closure", json={"actor": "sre-1", "summary": "resolved"}).status_code == 200

    r_reopen = client.post(
        "/incidents/INC-A-001/reopen",
        json={"actor": "sre-2", "rationale": "symptom recurred", "target_status": "ATTRIBUTED"},
    )
    assert r_reopen.status_code == 200
    assert r_reopen.json()["status"] == "ATTRIBUTED"

    hist = client.get("/history/INC-A-001")
    assert hist.status_code == 200
    body = hist.json()
    assert body["display_timezone"] == "+06:00"
    assert all(e["display_time_bst"].endswith("+06:00") for e in body["events"])
    assert any(e["event_type"] == "INCIDENT_REOPENED" for e in body["events"])


def test_llm_multi_provider_circuit_breaker_fallback(monkeypatch, tmp_path: Path) -> None:
    from app.adapters.llm_client import call_llm
    from app.domain.config import load_agent_config

    cfg = load_agent_config("config/agent.yaml")
    # Missing API key for gemini raises RuntimeError cleanly
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    try:
        call_llm("test", cfg)
        assert False, "Expected RuntimeError when GEMINI_API_KEY missing"
    except RuntimeError as exc:
        assert "GEMINI_API_KEY" in str(exc)

    # Full agent run with adapter=llm and missing key opens circuit breaker and falls back to rules
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'llm_fb.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201
    r_run = client.post("/incidents/INC-A-001/agent/run?adapter=llm")
    assert r_run.status_code == 200
    data = r_run.json()
    assert data["adapter"] == "llm"
    assert data["degraded_reason"] is not None
    assert data["proposed_plan"] is not None


def test_section19_ten_ports_and_contracts(tmp_path: Path) -> None:
    import app.ports as ports
    from app.adapters.telemetry_clients import TelemetryQueryClient

    required_ports = [
        "MetricsQuery",
        "LogQuery",
        "TraceQuery",
        "ChangeEvent",
        "Remediation",
        "Reasoning",
        "Notification",
        "AuditStore",
        "Clock",
        "IncidentCommand",
    ]
    for name in required_ports:
        assert hasattr(ports, name), f"Missing Section 19 port {name}"

    tq = TelemetryQueryClient()
    assert isinstance(tq, ports.MetricsQuery)
    assert isinstance(tq, ports.LogQuery)
    assert isinstance(tq, ports.TraceQuery)

    repo = SQLAlchemyIncidentRepository(create_session_factory(f"sqlite:///{tmp_path / 'ports.db'}"))
    assert isinstance(repo, ports.AuditStore)
    assert isinstance(repo, ports.IncidentCommand)


