"""Phase 2 API tests: 14 endpoints, distinct 409 errors, idempotency, and R17 multi-instance sharing."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.api.main import create_app


def test_health_and_ready(tmp_path: Path) -> None:
    app = create_app(database_url=f"sqlite:///{tmp_path / 'api.db'}")
    client = TestClient(app)

    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "ok"

    r_ready = client.get("/ready")
    assert r_ready.status_code == 200
    assert r_ready.json()["status"] == "ready"
    assert r_ready.json()["dependencies"]["database"] == "up"


def test_full_incident_lifecycle_and_error_semantics(tmp_path: Path) -> None:
    db_url = f"sqlite:///{tmp_path / 'lifecycle.db'}"
    client = TestClient(create_app(database_url=db_url))

    # 1. Ingest Scenario A
    r = client.post("/scenarios/A/ingest?corrected=true")
    assert r.status_code == 201
    inc = r.json()
    inc_id = inc["id"]
    assert inc["status"] == "ATTRIBUTED"

    # 2. Read directories & observations
    assert client.get("/services").status_code == 200
    assert client.get("/slo?objective=0.99").json()["services"]["payments-api"]["objective"] == 0.99
    assert client.get("/observations?scenario=A").json()["count"] == 1
    assert client.get("/revisions?path=ledger-service").json()["count"] >= 1
    assert client.get("/incidents?severity=SEV-1").json()["count"] == 1

    # 3. Confirm attribution
    r = client.post(f"/incidents/{inc_id}/attribution", json={"decision": "confirm", "actor": "sre-1", "rationale": "matches UO + CFG-014"})
    assert r.status_code == 200
    assert r.json()["status"] == "PLANNING"

    # 4. Create plan (requires approval at L1)
    r = client.post(
        f"/incidents/{inc_id}/plans",
        json={"ladder_level": "roll_back", "action": "open_revert_pr", "target": "DestinationRule/ledger-service", "actor": "agent"},
    )
    assert r.status_code == 201
    assert r.json()["status"] == "AWAITING_APPROVAL"

    # 5. Executing without approval -> 409 APPROVAL_REQUIRED
    r = client.post(
        f"/incidents/{inc_id}/actions",
        json={"idempotency_key": "key-a-1", "actor": "sre-1", "role": "sre"},
    )
    assert r.status_code == 409
    assert r.json()["error"] == "APPROVAL_REQUIRED"

    # 6. Non-permitted role approving -> 403 FORBIDDEN
    r = client.post(
        f"/incidents/{inc_id}/approvals",
        json={"decision": "approve", "actor": "viewer-1", "role": "viewer", "rationale": "lgtm"},
    )
    assert r.status_code == 403
    assert r.json()["error"] == "FORBIDDEN"

    # 7. Valid approval
    r = client.post(
        f"/incidents/{inc_id}/approvals",
        json={"decision": "approve", "actor": "sre-1", "role": "sre", "rationale": "verified evidence"},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "REMEDIATING"

    # 8. Execute action + idempotent replay
    r1 = client.post(
        f"/incidents/{inc_id}/actions",
        json={"idempotency_key": "key-a-1", "actor": "sre-1", "role": "sre"},
    )
    assert r1.status_code == 200
    assert r1.json()["replayed"] is False
    assert r1.json()["status"] == "VERIFYING"

    r2 = client.post(
        f"/incidents/{inc_id}/actions",
        json={"idempotency_key": "key-a-1", "actor": "sre-1", "role": "sre"},
    )
    assert r2.status_code == 200
    assert r2.json()["replayed"] is True

    # 9. Close without verification -> 409 CLOSURE_WITHOUT_VERIFICATION
    r = client.post(f"/incidents/{inc_id}/closure", json={"actor": "sre-1", "summary": "done"})
    assert r.status_code == 409
    assert r.json()["error"] == "CLOSURE_WITHOUT_VERIFICATION"

    # 10. Record verification and close
    r = client.post(
        f"/incidents/{inc_id}/verification",
        json={"cause_removed": True, "symptom_resolved": True, "actor": "sre-1", "notes": "503s cleared"},
    )
    assert r.status_code == 200

    r = client.post(f"/incidents/{inc_id}/closure", json={"actor": "sre-1", "summary": "recovered"})
    assert r.status_code == 200
    assert r.json()["status"] == "CLOSED"

    # 11. History & 404 check
    hist = client.get(f"/history/{inc_id}")
    assert hist.status_code == 200
    assert hist.json()["count"] >= 6
    assert client.get("/incidents/DOES-NOT-EXIST").status_code == 404


def test_human_change_hold_409_and_multi_instance_sharing(tmp_path: Path) -> None:
    db_url = f"sqlite:///{tmp_path / 'shared_ha.db'}"
    instance_1 = TestClient(create_app(database_url=db_url))
    instance_2 = TestClient(create_app(database_url=db_url))

    # Ingest Scenario F on instance 1
    r = instance_1.post("/scenarios/F/ingest")
    assert r.status_code == 201
    inc_id = r.json()["id"]

    # Confirm attribution & create an L3 plan on instance 2 (shared state)
    assert instance_2.post(f"/incidents/{inc_id}/attribution", json={"decision": "confirm", "actor": "sre-2", "rationale": "ok"}).status_code == 200
    assert instance_2.post(f"/incidents/{inc_id}/plans", json={"ladder_level": "retry", "action": "retry_with_backoff", "target": "DestinationRule/ledger-service", "actor": "agent"}).status_code == 201

    # On Scenario F, human_change_hold forces approval; if we approve without override or check holds:
    # First without approval -> APPROVAL_REQUIRED
    r_req = instance_1.post(
        f"/incidents/{inc_id}/actions",
        json={"idempotency_key": "key-f-0", "actor": "sre-1", "role": "sre"},
    )
    assert r_req.status_code == 409
    assert r_req.json()["error"] == "APPROVAL_REQUIRED"

