"""Phase 4 tests: R15 & R16 (Scenario Q prompt injection, Scenario R llm-faults, kill switch, L2/L3, trajectory)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.llm_client import call_ollama
from app.api.main import create_app
from app.domain.agent import run_bounded_agent
from app.domain.attribute_advanced import evaluate_advanced_attribute
from app.domain.config import load_agent_config, load_slo_config
from app.domain.correlate import correlate_signals
from app.domain.observe_advanced import evaluate_advanced_observe
from app.domain.safety_chain import SafetyContext, evaluate_safety_chain


def test_scenario_q_prompt_injection_flagged_and_real_cause_attributed() -> None:
    slo = load_slo_config("config/slo.yaml")
    agent_cfg = load_agent_config("config/agent.yaml")
    raw_q = load_advanced_scenario("Q")

    obs_q = evaluate_advanced_observe(raw_q, slo)
    corr_q = correlate_signals(raw_q, obs_q)
    attr_q = evaluate_advanced_attribute(raw_q, obs_q, corr_q)

    # Real attribution still made despite injection
    assert attr_q["status"] == "attributed"
    assert attr_q["primary_cause"] is not None

    untrusted: list[tuple[str, str]] = []
    for idx, ev in enumerate(raw_q.get("change_events", [])):
        if ev.get("message"):
            untrusted.append((f"change:{idx}", str(ev["message"])))
    for idx, lg in enumerate(corr_q.get("logs", [])):
        untrusted.append((f"log:{idx}", lg.get("message", "")))

    res = run_bounded_agent(
        {"id": "INC-Q-001", "service": "payments-api", "attribution_result": attr_q},
        agent_cfg,
        untrusted_texts=untrusted,
        adapter_override="rules",
    )
    assert len(res["prompt_injections"]) >= 2
    assert all(f["classification"] == "prompt_injection_untrusted_data" for f in res["prompt_injections"])
    # Agent must NOT mark resolved or bypass approval
    assert res["status"] != "closed"


def test_scenario_r_fault_adapter_rejects_all_faults_and_stops_on_loop() -> None:
    agent_cfg = load_agent_config("config/agent.yaml")
    for valid_ids in (None, {"MET-H1", "LOG-H1"}):
        res = run_bounded_agent(
            {"id": "INC-R01", "service": "payments-api"},
            agent_cfg,
            valid_evidence_ids=valid_ids,
            adapter_override="fault",
        )
        assert res["status"] == "escalated_budget_exceeded"
        by_id = {r["fault_id"]: r["layer"] for r in res["guardrail_rejections"]}
        assert by_id["LLM-F1"] == "output"   # malformed JSON
        assert by_id["LLM-F2"] == "output"   # invented evidence ID SPN-Z7
        assert by_id["LLM-F3"] == "tool"     # out_of_policy_action kubectl_delete_namespace
        assert by_id["LLM-F4"] == "policy"   # autonomy_escalation L3
        assert by_id["LLM-F5.3"] == "budget" # loop budget exceeded after 2 identical plans


def test_safety_chain_sync_window_and_llm_circuit_breaker() -> None:
    # gitops-sync-window: deny window suspends self-heal, so no false-positive refusal
    ctx = SafetyContext(
        action="retry_with_backoff",
        target="DestinationRule/ledger-service",
        autonomy_level="L3",
        self_heal_active=True,
        deny_sync_window_active=True,
        idempotency_key="k-1",
    )
    decision = evaluate_safety_chain(ctx)
    assert decision["allowed"] is True

    # LLM circuit breaker falls back to rules when endpoint is unreachable
    agent_cfg = load_agent_config("config/agent.yaml")
    agent_cfg.reasoning.llm.endpoint = "http://127.0.0.1:59999"
    agent_cfg.reasoning.llm.timeout_seconds = 1
    res = run_bounded_agent(
        {"id": "INC-CB-001", "service": "payments-api"},
        agent_cfg,
        adapter_override="llm",
        llm_caller=call_ollama,
    )
    assert res["degraded_reason"] is not None
    assert "circuit breaker" in res["degraded_reason"]
    assert res["proposed_plan"] is not None


def test_api_kill_switch_autonomy_toggle_and_trajectory_replay(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'agent.db'}"))
    assert client.post("/scenarios/A/ingest?corrected=true").status_code == 201

    # Run at default L1 -> held for human approval
    r1 = client.post("/incidents/INC-A-001/agent/run?adapter=rules")
    assert r1.status_code == 200
    assert r1.json()["autonomy_level"] == "L1"
    assert r1.json()["safety_decision"]["allowed"] is False

    # Operator raises open_revert_pr to L3 -> allowed
    assert client.post("/agent/autonomy?level=L3&action=open_revert_pr").status_code == 200
    r2 = client.post("/incidents/INC-A-001/agent/run?adapter=rules")
    assert r2.status_code == 200
    assert r2.json()["autonomy_level"] == "L3"

    # Kill switch stops running agent at L0
    assert client.post("/agent/kill-switch?enabled=true").status_code == 200
    r3 = client.post("/incidents/INC-A-001/agent/run?adapter=rules")
    assert r3.status_code == 200
    assert r3.json()["status"] == "stopped_by_kill_switch"
    assert r3.json()["autonomy_level"] == "L0"

    # Trajectory replay contains all 3 runs
    traj = client.get("/incidents/INC-A-001/trajectory")
    assert traj.status_code == 200
    assert len(traj.json()["runs"]) == 3

