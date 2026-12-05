"""SQLAlchemy repository implementation for shared state persistence."""
from __future__ import annotations

import os
from typing import Any

from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import Session, sessionmaker

from app.adapters.db.models import (
    Base,
    HistoryEventRow,
    IdempotencyKeyRow,
    IncidentRow,
    OutboxRow,
    ScenarioBundleRow,
)


def create_session_factory(database_url: str | None = None) -> sessionmaker[Session]:
    """Create SQLAlchemy engine and session factory; supports SQLite and PostgreSQL."""
    url = database_url or os.getenv("DATABASE_URL", "sqlite:///./cha_bagan.db")
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    engine = create_engine(url, connect_args=connect_args, future=True)
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


class SQLAlchemyIncidentRepository:
    """Persistent repository backed by SQLite or PostgreSQL."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save_scenario_bundle(self, bundle_id: str, data: dict[str, Any]) -> None:
        with self._session_factory() as db:
            existing = db.get(ScenarioBundleRow, bundle_id)
            if existing is None:
                row = ScenarioBundleRow(
                    id=bundle_id,
                    scenario=data.get("scenario", ""),
                    reading=data.get("reading", "part1"),
                    title=data.get("title", ""),
                    payload=data,
                )
                db.add(row)
            else:
                existing.payload = data
                existing.title = data.get("title", existing.title)
            db.commit()

    def get_scenario_bundle(self, bundle_id: str) -> dict[str, Any] | None:
        with self._session_factory() as db:
            row = db.get(ScenarioBundleRow, bundle_id)
            return dict(row.payload) if row is not None else None

    def list_scenario_bundles(self) -> list[dict[str, Any]]:
        with self._session_factory() as db:
            rows = db.scalars(select(ScenarioBundleRow)).all()
            return [dict(r.payload) for r in rows]

    def check_health(self) -> bool:
        try:
            with self._session_factory() as db:
                db.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def get_idempotency(self, key: str) -> dict[str, Any] | None:
        with self._session_factory() as db:
            row = db.get(IdempotencyKeyRow, key)
            if row is None:
                return None
            return {
                "key": row.key,
                "entity_id": row.entity_id,
                "response_status": row.response_status,
                "response_body": row.response_body,
            }

    def save_idempotency(
        self,
        key: str,
        entity_id: str,
        response_status: int,
        response_body: dict[str, Any],
    ) -> None:
        with self._session_factory() as db:
            if db.get(IdempotencyKeyRow, key) is None:
                db.add(
                    IdempotencyKeyRow(
                        key=key,
                        entity_id=entity_id,
                        response_status=response_status,
                        response_body=response_body,
                    )
                )
                db.commit()

    def enqueue_outbox(self, topic: str, payload: dict[str, Any]) -> None:
        with self._session_factory() as db:
            db.add(OutboxRow(topic=topic, payload=payload, status="PENDING"))
            db.commit()

    def list_pending_outbox(self) -> list[dict[str, Any]]:
        with self._session_factory() as db:
            stmt = select(OutboxRow).where(OutboxRow.status == "PENDING").order_by(OutboxRow.id.asc())
            return [
                {"id": r.id, "topic": r.topic, "payload": r.payload, "status": r.status}
                for r in db.scalars(stmt).all()
            ]

    def mark_outbox_done(self, outbox_id: int) -> None:
        with self._session_factory() as db:
            row = db.get(OutboxRow, outbox_id)
            if row is not None:
                row.status = "PROCESSED"
                db.commit()

    def execute_action_transaction(
        self,
        incident_id: str,
        next_status: str,
        idempotency_key: str,
        result_body: dict[str, Any],
        actor: str,
        outbox_topic: str = "remediation_actions",
        dry_run: bool = False,
    ) -> dict[str, Any]:
        """Atomically persist incident state, idempotency key, outbox message, and audit event in ONE transaction."""
        with self._session_factory() as db:
            row = db.get(IncidentRow, incident_id)
            if row is None:
                raise KeyError(f"Incident '{incident_id}' not found")
            row.status = next_status
            if not dry_run:
                if db.get(IdempotencyKeyRow, idempotency_key) is None:
                    db.add(
                        IdempotencyKeyRow(
                            key=idempotency_key,
                            entity_id=incident_id,
                            response_status=200,
                            response_body=result_body,
                        )
                    )
                db.add(OutboxRow(topic=outbox_topic, payload=result_body, status="PENDING"))
            db.add(
                HistoryEventRow(
                    entity_id=incident_id,
                    event_type="ACTION_EXECUTED",
                    actor=actor,
                    payload=result_body,
                )
            )
            db.commit()
            db.refresh(row)
            return self._row_to_dict(row)

    def list_all_corrections(self) -> list[dict[str, Any]]:
        with self._session_factory() as db:
            stmt = (
                select(HistoryEventRow)
                .where(HistoryEventRow.event_type == "PLAN_EDITED")
                .order_by(HistoryEventRow.id.asc())
            )
            return [
                {
                    "id": r.id,
                    "entity_id": r.entity_id,
                    "event_type": r.event_type,
                    "actor": r.actor,
                    "payload": r.payload,
                    "created_at": r.created_at.isoformat(),
                }
                for r in db.scalars(stmt).all()
            ]

    def upsert_incident(self, incident: dict[str, Any]) -> dict[str, Any]:
        with self._session_factory() as db:
            row = db.get(IncidentRow, incident["id"])
            if row is None:
                row = IncidentRow(
                    id=incident["id"],
                    scenario=incident["scenario"],
                    service=incident["service"],
                    status=incident["status"],
                    severity=incident["severity"],
                    objective=incident.get("objective", 0.999),
                    budget_consumed=incident.get("budget_consumed", 0.0),
                    observe_result=incident.get("observe_result"),
                    attribution_result=incident.get("attribution_result"),
                    plan=incident.get("plan"),
                    verification=incident.get("verification"),
                )
                db.add(row)
            else:
                for field in (
                    "status",
                    "severity",
                    "objective",
                    "budget_consumed",
                    "observe_result",
                    "attribution_result",
                    "plan",
                    "verification",
                ):
                    if field in incident:
                        setattr(row, field, incident[field])
            db.commit()
            db.refresh(row)
            return self._row_to_dict(row)

    def get_incident(self, incident_id: str) -> dict[str, Any] | None:
        with self._session_factory() as db:
            row = db.get(IncidentRow, incident_id)
            return self._row_to_dict(row) if row is not None else None

    def list_incidents(
        self,
        severity: str | None = None,
        status: str | None = None,
        service: str | None = None,
    ) -> list[dict[str, Any]]:
        with self._session_factory() as db:
            stmt = select(IncidentRow)
            if severity:
                stmt = stmt.where(IncidentRow.severity == severity)
            if status:
                stmt = stmt.where(IncidentRow.status == status)
            if service:
                stmt = stmt.where(IncidentRow.service == service)
            rows = db.scalars(stmt.order_by(IncidentRow.created_at.desc())).all()
            return [self._row_to_dict(r) for r in rows]

    def append_history(self, entity_id: str, event_type: str, actor: str, payload: dict[str, Any]) -> None:
        with self._session_factory() as db:
            db.add(
                HistoryEventRow(
                    entity_id=entity_id,
                    event_type=event_type,
                    actor=actor,
                    payload=payload,
                )
            )
            db.commit()

    def get_history(self, entity_id: str) -> list[dict[str, Any]]:
        with self._session_factory() as db:
            stmt = (
                select(HistoryEventRow)
                .where(HistoryEventRow.entity_id == entity_id)
                .order_by(HistoryEventRow.id.asc())
            )
            return [
                {
                    "id": r.id,
                    "entity_id": r.entity_id,
                    "event_type": r.event_type,
                    "actor": r.actor,
                    "payload": r.payload,
                    "created_at": r.created_at.isoformat(),
                }
                for r in db.scalars(stmt).all()
            ]

    @staticmethod
    def _row_to_dict(row: IncidentRow) -> dict[str, Any]:
        return {
            "id": row.id,
            "scenario": row.scenario,
            "service": row.service,
            "status": row.status,
            "severity": row.severity,
            "objective": row.objective,
            "budget_consumed": row.budget_consumed,
            "observe_result": row.observe_result,
            "attribution_result": row.attribution_result,
            "plan": row.plan,
            "verification": row.verification,
            "created_at": row.created_at.isoformat(),
            "updated_at": row.updated_at.isoformat(),
        }

