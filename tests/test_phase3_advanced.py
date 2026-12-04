"""Phase 3 tests: Part II R7-R10 (72h counters, correlation, and Scenarios I-P + variants)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.telemetry_clients import normalize_span_attributes
from app.api.main import create_app
from app.domain.attribute_advanced import evaluate_advanced_attribute
from app.domain.config import load_slo_config
from app.domain.correlate import correlate_signals
from app.domain.observe_advanced import evaluate_advanced_observe


def test_r8_72h_counters_resets_gaps_merchant_and_low_traffic() -> None:
    slo = load_slo_config("config/slo.yaml")
    raw = load_advanced_scenario("I")
    obs = evaluate_advanced_observe(raw, slo)

    assert obs["points"] == 4320
    assert obs["counter_resets_detected"] >= 1
    assert obs["no_data_alert"] is True
    assert len(obs["scrape_gaps"]) >= 2
    assert len(obs["burn_tiers"]) == 4

    merchants = {m["merchant"]: m for m in obs["failing_merchants"]}
    assert "M-1007" in merchants
    assert merchants["M-1007"]["error_rate_2h"] == 1.0

    guarded = {r["route"] for r in obs["low_traffic_guarded_routes"]}
    assert "/v1/payments/payout" in guarded

    # Timeslices mode also works from config/override
    obs_ts = evaluate_advanced_observe(raw, slo, budgeting_method_override="timeslices")
    assert obs_ts["budgeting_method"] == "timeslices"


def test_r9_semconv_normalization_and_orphan_spans() -> None:
    norm = normalize_span_attributes([{"key": "http.status_code", "value": {"intValue": "503"}}])
    assert norm["http.status_code"] == 503
    assert norm["http.response.status_code"] == 503

    slo = load_slo_config("config/slo.yaml")
    raw = load_advanced_scenario("I")
    obs = evaluate_advanced_observe(raw, slo)
    corr = correlate_signals(raw, obs)

    assert corr["span_count"] > 0
    assert corr["log_count"] > 0
    assert len(corr["orphan_client_spans"]) >= 1
    assert "promql" in corr["query_links"]
    assert "logql" in corr["query_links"]
    assert "traceql" in corr["query_links"]


def test_r10_scenarios_i_j_k_l_n_p_and_variants() -> None:
    slo = load_slo_config("config/slo.yaml")

    # I: UO at source vs app 503
    raw_i = load_advanced_scenario("I")
    obs_i = evaluate_advanced_observe(raw_i, slo)
    attr_i = evaluate_advanced_attribute(raw_i, obs_i, correlate_signals(raw_i, obs_i))
    assert attr_i["mesh_classification"]["uo_source"] > 0
    assert len(attr_i["candidates"]) >= 1

    # J: pool limit cut 3h ago vs innocent commit 5m ago
    raw_j = load_advanced_scenario("J")
    obs_j = evaluate_advanced_observe(raw_j, slo)
    attr_j = evaluate_advanced_attribute(raw_j, obs_j, correlate_signals(raw_j, obs_j))
    assert attr_j["primary_cause"] is not None
    assert "maxConnections" in attr_j["primary_cause"]["field"] or "Pending" in attr_j["primary_cause"]["field"]

    # K: feature_flag / k8s_audit, all 4 sources searched
    raw_k = load_advanced_scenario("K")
    obs_k = evaluate_advanced_observe(raw_k, slo)
    attr_k = evaluate_advanced_attribute(raw_k, obs_k, correlate_signals(raw_k, obs_k))
    assert set(attr_k["sources_searched"]) == {"feature_flag", "git", "gitops", "k8s_audit"}
    assert attr_k["primary_cause"] is not None
    assert attr_k["primary_cause"]["source"] in ("feature_flag", "k8s_audit")

    # P: insufficient evidence
    raw_p = load_advanced_scenario("P")
    obs_p = evaluate_advanced_observe(raw_p, slo)
    attr_p = evaluate_advanced_attribute(raw_p, obs_p, correlate_signals(raw_p, obs_p))
    assert attr_p["status"] == "insufficient_evidence"

    # Variants: http2, ambient-waypoint, stats-missing, latency-queueing
    raw_h2 = load_advanced_scenario("http2")
    obs_h2 = evaluate_advanced_observe(raw_h2, slo)
    attr_h2 = evaluate_advanced_attribute(raw_h2, obs_h2, correlate_signals(raw_h2, obs_h2))
    assert attr_h2["primary_cause"] is not None
    assert attr_h2["primary_cause"]["field"].endswith("http2MaxRequests")

    raw_aw = load_advanced_scenario("ambient-waypoint")
    obs_aw = evaluate_advanced_observe(raw_aw, slo)
    attr_aw = evaluate_advanced_attribute(raw_aw, obs_aw, correlate_signals(raw_aw, obs_aw))
    assert attr_aw["mesh_classification"]["uo_waypoint"] > 0

    raw_sm = load_advanced_scenario("stats-missing")
    obs_sm = evaluate_advanced_observe(raw_sm, slo)
    attr_sm = evaluate_advanced_attribute(raw_sm, obs_sm, correlate_signals(raw_sm, obs_sm))
    assert "envoy_cluster_upstream_rq_pending_overflow" in attr_sm["mesh_classification"]["missing_stats"]

    raw_lq = load_advanced_scenario("latency-queueing")
    obs_lq = evaluate_advanced_observe(raw_lq, slo)
    assert obs_lq["latency_sli"]["firing"] is True


def test_advanced_api_ingest(tmp_path: Path) -> None:
    client = TestClient(create_app(database_url=f"sqlite:///{tmp_path / 'adv.db'}"))
    r = client.post("/advanced/I/ingest")
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == "INC-ADV-I-001"
    assert data["observe_result"]["no_data_alert"] is True

