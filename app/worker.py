"""Standalone Outbox Worker process (R17): processes queued actions idempotently."""
from __future__ import annotations

import time

from app.adapters.db.repository import SQLAlchemyIncidentRepository, create_session_factory


def process_outbox_once(repo: SQLAlchemyIncidentRepository) -> int:
    """Drain all PENDING outbox records idempotently and return count processed."""
    pending = repo.list_pending_outbox()
    processed = 0
    for item in pending:
        payload = item.get("payload") or {}
        inc_id = payload.get("incident_id", "OUTBOX")
        repo.append_history(
            inc_id,
            "OUTBOX_PROCESSED",
            "worker",
            {"outbox_id": item["id"], "topic": item["topic"], "action": payload.get("action")},
        )
        repo.mark_outbox_done(item["id"])
        processed += 1
    return processed


def run_worker_loop(poll_seconds: float = 2.0) -> None:
    repo = SQLAlchemyIncidentRepository(create_session_factory())
    while True:
        process_outbox_once(repo)
        time.sleep(poll_seconds)


if __name__ == "__main__":
    run_worker_loop()

