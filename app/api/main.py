"""FastAPI application implementing docs/API.md (14 endpoints + R17 health/readiness)."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Header, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse

from app.adapters.advanced_loader import load_advanced_scenario
from app.adapters.db.repository import SQLAlchemyIncidentRepository, create_session_factory
from app.adapters.fixture_loader import load_part1_fixture
from app.adapters.llm_client import call_llm
from app.adapters.remediation_adapters import build_remediation_adapter
from app.adapters.support_adapters import InMemoryNotificationAdapter
from app.api.schemas import (
    ActionExecuteRequest,
    ApprovalRequest,
    AttributionConfirmRequest,
    ClosureRequest,
    IncidentPatchRequest,
    PlanCreateRequest,
    PlanEditRequest,
    ReopenRequest,
    VerificationRequest,
    api_error,
)
from app.domain.agent import run_bounded_agent
from app.domain.attribute import evaluate_attribute
from app.domain.attribute_advanced import evaluate_advanced_attribute
from app.domain.config import export_slo_rules, load_agent_config, load_slo_config
from app.domain.correlate import correlate_signals
from app.domain.events import DomainEvent, DomainEventBus, rebuild_incident_from_events
from app.domain.learn import compute_calibration, find_applicable_correction, generate_pir
from app.domain.lifecycle import InvalidTransitionError, validate_transition
from app.domain.meta_telemetry import SelfTelemetryRegistry
from app.domain.models import IncidentStatus, ScenarioBundle, Severity
from app.domain.observe import evaluate_observe
from app.domain.observe_advanced import evaluate_advanced_observe
from app.domain.remediate import analyze_gitops_hazards, classify_action_safety, run_remediation_saga
from app.domain.verify import evaluate_verification


ALLOWED_ACTION_ROLES = {"sre", "incident_commander", "admin", "operator"}
_BST_TZ = timezone(timedelta(hours=6))


def _to_bst(iso_ts: str | None) -> str | None:
    """Convert stored UTC ISO timestamp to Bangladesh Standard Time (+06:00) for display."""
    if not iso_ts:
        return iso_ts
    try:
        dt = datetime.fromisoformat(str(iso_ts).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(_BST_TZ).isoformat()
    except ValueError:
        return iso_ts


def _with_bst_history(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{**ev, "display_time_bst": _to_bst(ev.get("created_at"))} for ev in events]


def create_app(
    database_url: str | None = None,
    slo_path: str = "config/slo.yaml",
    agent_path: str = "config/agent.yaml",
) -> FastAPI:
    app = FastAPI(title="CHA-BAGAN OPS AI", version="1.0.0")
    session_factory = create_session_factory(database_url)
    repo = SQLAlchemyIncidentRepository(session_factory)
    instance_id = os.getenv("INSTANCE_ID", "api-1")
    runtime_agent_cfg = load_agent_config(agent_path)
    self_telemetry = SelfTelemetryRegistry()
    notifier = InMemoryNotificationAdapter()
    event_bus = DomainEventBus()
    event_bus.subscribe("*", notifier.on_domain_event)
    event_bus.subscribe(
        "*",
        lambda ev: self_telemetry.record_span(f"event:{ev.event_type}", ev.entity_id, detail=ev.actor),
    )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(_req: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={
                "error": "INVALID_INPUT",
                "message": "Request validation failed.",
                "detail": str(exc.errors()),
            },
        )

    from fastapi import HTTPException

    @app.exception_handler(HTTPException)
    async def http_exception_handler(_req: Request, exc: HTTPException) -> JSONResponse:
        if isinstance(exc.detail, dict) and "error" in exc.detail:
            return JSONResponse(status_code=exc.status_code, content=exc.detail)
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTP_ERROR",
                "message": str(exc.detail),
                "detail": "Check request parameters and state.",
            },
        )

    @app.get("/", response_class=HTMLResponse)
    @app.get("/ui", response_class=HTMLResponse)
    def operator_ui() -> HTMLResponse:
        ui_path = Path("app/ui/index.html")
        return HTMLResponse(ui_path.read_text(encoding="utf-8"))

    @app.get("/scenarios/catalog")
    def scenario_catalog() -> dict[str, Any]:
        return {
            "part1": ["A", "B", "C", "D", "E", "F", "G", "H"],
            "part2": ["I", "J", "K", "L", "M", "N", "O", "P", "Q"],
            "variants": [
                "ambient-waypoint",
                "authorship-ambiguity",
                "gitops-flux-slow",
                "gitops-revert-conflict",
                "gitops-sync-window",
                "http2",
                "latency-queueing",
                "outlier-full",
                "outlier-partial",
                "stats-missing",
            ],
        }

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "instance": instance_id}

    @app.get("/ready")
    def ready() -> JSONResponse:
        db_ok = repo.check_health()
        status_code = 200 if db_ok else 503
        return JSONResponse(
            status_code=status_code,
            content={
                "status": "ready" if db_ok else "not_ready",
                "instance": instance_id,
                "dependencies": {"database": "up" if db_ok else "down"},
            },
        )

    @app.post("/scenarios/{scenario}/ingest", status_code=201)
    def ingest_scenario(
        scenario: str,
        corrected: bool = Query(default=False),
        objective: float | None = Query(default=None),
    ) -> dict[str, Any]:
        try:
            bundle = load_part1_fixture(scenario.upper(), corrected=corrected)
        except FileNotFoundError:
            raise api_error(404, "SCENARIO_NOT_FOUND", f"Scenario '{scenario}' not found.", "Use A-H.")

        bundle_id = f"{bundle.scenario}-{'corrected' if corrected else 'part1'}"
        repo.save_scenario_bundle(bundle_id, bundle.model_dump())

        slo_cfg = load_slo_config(slo_path)
        obs = evaluate_observe(bundle, slo_cfg, objective_override=objective)
        attr = evaluate_attribute(bundle, obs, slo_cfg)

        inc_id = f"INC-{bundle.scenario}-001"
        status = IncidentStatus.ATTRIBUTED if attr.status == "attributed" else IncidentStatus.OBSERVING
        incident = repo.upsert_incident(
            {
                "id": inc_id,
                "scenario": bundle.scenario,
                "service": obs.service,
                "status": status.value,
                "severity": obs.severity.value,
                "objective": obs.objective,
                "budget_consumed": obs.budget_consumed_fraction,
                "observe_result": obs.model_dump(),
                "attribution_result": attr.model_dump(),
            }
        )
        self_telemetry.record_span("ingest_part1", inc_id, status=status.value)
        self_telemetry.set_alert(
            "burn_threshold_crossed",
            firing=obs.should_page,
            detail=f"{inc_id} burn_rate={obs.burn_rate}x",
        )
        repo.append_history(
            inc_id,
            "INGESTED_AND_OBSERVED",
            "system",
            {"burn_rate": obs.burn_rate, "attribution_status": attr.status, "instance": instance_id},
        )
        return incident

    @app.post("/advanced/{scenario_or_variant}/ingest", status_code=201)
    def ingest_advanced(
        scenario_or_variant: str,
        objective: float | None = Query(default=None),
        budgeting_method: str | None = Query(default=None),
    ) -> dict[str, Any]:
        try:
            raw = load_advanced_scenario(scenario_or_variant)
        except FileNotFoundError:
            raise api_error(404, "SCENARIO_NOT_FOUND", f"Advanced scenario/variant '{scenario_or_variant}' not found.", "Use I-Q or a valid variant name.")

        slo_cfg = load_slo_config(slo_path)
        obs_adv = evaluate_advanced_observe(
            raw, slo_cfg, objective_override=objective, budgeting_method_override=budgeting_method
        )
        corr = correlate_signals(raw, obs_adv)
        attr_adv = evaluate_advanced_attribute(raw, obs_adv, corr)

        inc_id = f"INC-ADV-{scenario_or_variant.upper()}-001"
        status = IncidentStatus.ATTRIBUTED if attr_adv["status"] == "attributed" else IncidentStatus.OBSERVING
        sev = Severity.SEV1 if obs_adv["availability_sli_firing"] else (Severity.SEV2 if obs_adv["latency_sli"]["firing"] else Severity.SEV3)

        incident = repo.upsert_incident(
            {
                "id": inc_id,
                "scenario": str(raw.get("scenario", scenario_or_variant)),
                "service": obs_adv["service"],
                "status": status.value,
                "severity": sev.value,
                "objective": obs_adv["objective"],
                "budget_consumed": 0.0,
                "observe_result": obs_adv,
                "attribution_result": {**attr_adv, "correlation": {"gaps": corr["correlation_gaps"], "query_links": corr["query_links"], "orphan_client_spans": len(corr["orphan_client_spans"])}},
            }
        )
        repo.save_scenario_bundle(
            f"ADV-{scenario_or_variant.upper()}",
            {
                "scenario": str(raw.get("scenario", scenario_or_variant)),
                "title": raw.get("title", ""),
                "window": raw.get("window", {}),
                "logs": [{"id": f"LOG-{i}", "message": lg["message"]} for i, lg in enumerate(corr["logs"], 1)],
                "revisions": [
                    {
                        "id": f"CHG-{i}",
                        "message": str(ev.get("message", "")),
                        "path": str(ev.get("path", "")),
                        "repository": str(ev.get("repo", "")),
                    }
                    for i, ev in enumerate(raw.get("change_events", []), 1)
                ],
            },
        )
        self_telemetry.record_span("ingest_advanced", inc_id, status=status.value)
        self_telemetry.set_alert(
            "burn_threshold_crossed",
            firing=bool(obs_adv.get("availability_sli_firing") or obs_adv.get("latency_sli", {}).get("firing")),
            detail=f"{inc_id} avail={obs_adv.get('availability_sli_firing')} lat={obs_adv.get('latency_sli', {}).get('firing')}",
        )
        repo.append_history(
            inc_id,
            "ADVANCED_INGESTED",
            "system",
            {"attribution_status": attr_adv["status"], "sources_searched": attr_adv["sources_searched"]},
        )
        return incident

    @app.get("/services")
    def get_services() -> dict[str, Any]:
        slo_cfg = load_slo_config(slo_path)
        return {
            "services": [
                {"name": name, **cfg.model_dump()}
                for name, cfg in slo_cfg.services.items()
            ]
        }

    @app.get("/slo")
    def get_slo(objective: float | None = Query(default=None)) -> dict[str, Any]:
        slo_cfg = load_slo_config(slo_path)
        data = slo_cfg.model_dump()
        if objective is not None:
            for svc in data["services"].values():
                svc["objective"] = objective
        return data

    @app.get("/slo/export", response_class=PlainTextResponse)
    def export_slo(format: str = Query(default="openslo", pattern="^(openslo|prometheus)$")) -> PlainTextResponse:
        slo_cfg = load_slo_config(slo_path)
        return PlainTextResponse(export_slo_rules(slo_cfg, fmt=format), media_type="text/yaml")

    @app.get("/observations")
    def get_observations(scenario: str | None = Query(default=None)) -> dict[str, Any]:
        bundles = repo.list_scenario_bundles()
        if scenario:
            bundles = [b for b in bundles if b.get("scenario", "").upper() == scenario.upper()]
        return {
            "count": len(bundles),
            "observations": [
                {
                    "scenario": b.get("scenario"),
                    "title": b.get("title"),
                    "window": b.get("window"),
                    "request_count": len(b.get("requests", [])),
                    "metric_count": len(b.get("metrics", [])),
                    "log_count": len(b.get("logs", [])),
                    "span_count": len(b.get("spans", [])),
                }
                for b in bundles
            ],
        }

    @app.get("/incidents")
    def list_incidents(
        severity: str | None = Query(default=None),
        status: str | None = Query(default=None),
        service: str | None = Query(default=None),
    ) -> dict[str, Any]:
        items = repo.list_incidents(severity=severity, status=status, service=service)
        return {"count": len(items), "incidents": items}

    @app.get("/incidents/{incident_id}")
    def get_incident(incident_id: str) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")
        inc["history"] = _with_bst_history(repo.get_history(incident_id))
        inc["display_timezone"] = "+06:00"
        return inc

    @app.post("/incidents/{incident_id}/attribution")
    def confirm_attribution(incident_id: str, body: AttributionConfirmRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        current = IncidentStatus(inc["status"])
        target = IncidentStatus.PLANNING if body.decision == "confirm" else IncidentStatus.MANUAL_REVIEW
        try:
            validate_transition(current, target)
        except InvalidTransitionError as exc:
            raise api_error(409, "INVALID_STATE_TRANSITION", str(exc), f"Current status is {current.value}.")

        updated = repo.upsert_incident({"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": target.value, "severity": inc["severity"]})
        repo.append_history(incident_id, "ATTRIBUTION_DECISION", body.actor, body.model_dump())
        return updated

    @app.patch("/incidents/{incident_id}")
    def patch_incident(incident_id: str, body: IncidentPatchRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        patch_data: dict[str, Any] = {
            "id": incident_id,
            "scenario": inc["scenario"],
            "service": inc["service"],
            "status": inc["status"],
            "severity": inc["severity"],
        }
        if body.severity:
            try:
                patch_data["severity"] = Severity(body.severity).value
            except ValueError:
                raise api_error(422, "INVALID_SEVERITY", f"Unknown severity '{body.severity}'.", "Use SEV-1..SEV-4.")

        if body.status:
            try:
                target = IncidentStatus(body.status)
                validate_transition(IncidentStatus(inc["status"]), target)
                patch_data["status"] = target.value
            except (ValueError, InvalidTransitionError) as exc:
                raise api_error(409, "INVALID_STATE_TRANSITION", str(exc), f"Current status is {inc['status']}.")

        updated = repo.upsert_incident(patch_data)
        repo.append_history(incident_id, "INCIDENT_PATCHED", body.actor, body.model_dump())
        return updated

    @app.post("/incidents/{incident_id}/plans", status_code=201)
    def create_plan(incident_id: str, body: PlanCreateRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        current = IncidentStatus(inc["status"])
        if current == IncidentStatus.ATTRIBUTED:
            validate_transition(current, IncidentStatus.PLANNING)
            current = IncidentStatus.PLANNING

        if current != IncidentStatus.PLANNING:
            raise api_error(409, "INVALID_STATE_TRANSITION", f"Cannot create plan from {current.value}.", "Move incident to PLANNING first.")

        agent_cfg = runtime_agent_cfg
        autonomy = agent_cfg.autonomy.per_action.get(body.action, agent_cfg.autonomy.default)
        if agent_cfg.autonomy.kill_switch:
            autonomy = "L0"

        safety_holds = (inc.get("attribution_result") or {}).get("safety_holds", [])
        requires_approval = autonomy in ("L0", "L1", "L2") or bool(safety_holds)
        next_status = IncidentStatus.AWAITING_APPROVAL if requires_approval else IncidentStatus.PLANNING

        safety_class = classify_action_safety(body.action, body.target)
        plan = {
            "ladder_level": body.ladder_level,
            "action": body.action,
            "target": body.target,
            "parameters": body.parameters,
            "autonomy_level": autonomy,
            "requires_approval": requires_approval,
            "approved": False,
            "safety_holds": safety_holds,
            **safety_class,
        }
        updated = repo.upsert_incident(
            {"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": next_status.value, "severity": inc["severity"], "plan": plan}
        )
        repo.append_history(incident_id, "PLAN_CREATED", body.actor, plan)
        return updated

    @app.patch("/incidents/{incident_id}/plans")
    def edit_plan(incident_id: str, body: PlanEditRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")
        if not inc.get("plan"):
            raise api_error(409, "INVALID_STATE_TRANSITION", "No plan exists to edit.", "Create a plan first.")

        plan = dict(inc["plan"])
        prev = {
            "action": plan.get("action"),
            "target": plan.get("target"),
            "parameters": plan.get("parameters"),
        }
        if body.action is not None:
            plan["action"] = body.action
        if body.target is not None:
            plan["target"] = body.target
        if body.parameters is not None:
            plan["parameters"] = body.parameters
        plan["edited"] = True
        plan["approved"] = False
        edits = list(plan.get("edits") or [])
        edits.append(
            {
                "previous": prev,
                "updated": {"action": plan["action"], "target": plan["target"], "parameters": plan["parameters"]},
                "actor": body.actor,
                "rationale": body.rationale,
            }
        )
        plan["edits"] = edits

        updated = repo.upsert_incident(
            {
                "id": incident_id,
                "scenario": inc["scenario"],
                "service": inc["service"],
                "status": IncidentStatus.AWAITING_APPROVAL.value,
                "severity": inc["severity"],
                "plan": plan,
            }
        )
        repo.append_history(incident_id, "PLAN_EDITED", body.actor, edits[-1])
        return updated

    @app.post("/incidents/{incident_id}/recompute")
    def recompute_slo(
        incident_id: str,
        objective: float = Query(..., gt=0.0, lt=1.0),
    ) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        slo_cfg = load_slo_config(slo_path)
        scen = str(inc["scenario"]).upper()
        part1_bundle = None
        for b in repo.list_scenario_bundles():
            if str(b.get("scenario", "")).upper() == scen and "requests" in b:
                part1_bundle = b
                break

        if part1_bundle is not None:
            bundle = ScenarioBundle.model_validate(part1_bundle)
            obs = evaluate_observe(bundle, slo_cfg, objective_override=objective)
            updated = repo.upsert_incident(
                {
                    "id": incident_id,
                    "scenario": inc["scenario"],
                    "service": inc["service"],
                    "status": inc["status"],
                    "severity": obs.severity.value,
                    "objective": obs.objective,
                    "budget_consumed": obs.budget_consumed_fraction,
                    "observe_result": obs.model_dump(),
                }
            )
        else:
            raw = load_advanced_scenario(inc["scenario"])
            obs_adv = evaluate_advanced_observe(raw, slo_cfg, objective_override=objective)
            sev = Severity.SEV1 if obs_adv["availability_sli_firing"] else (Severity.SEV2 if obs_adv["latency_sli"]["firing"] else Severity.SEV3)
            updated = repo.upsert_incident(
                {
                    "id": incident_id,
                    "scenario": inc["scenario"],
                    "service": inc["service"],
                    "status": inc["status"],
                    "severity": sev.value,
                    "objective": obs_adv["objective"],
                    "observe_result": obs_adv,
                }
            )

        self_telemetry.record_span("recompute_slo", incident_id)
        repo.append_history(incident_id, "SLO_RECOMPUTED", "operator", {"objective": objective})
        return updated

    @app.post("/incidents/{incident_id}/approvals")
    def submit_approval(incident_id: str, body: ApprovalRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")
        if body.role.lower() not in ALLOWED_ACTION_ROLES:
            raise api_error(403, "FORBIDDEN", f"Role '{body.role}' cannot approve.", f"Required role in {sorted(ALLOWED_ACTION_ROLES)}.")

        current = IncidentStatus(inc["status"])
        if current != IncidentStatus.AWAITING_APPROVAL:
            raise api_error(409, "INVALID_STATE_TRANSITION", f"Incident is in {current.value}, not AWAITING_APPROVAL.", "Create a plan first.")

        plan = dict(inc.get("plan") or {})
        if body.decision == "approve":
            plan["approved"] = True
            plan["approved_by"] = body.actor
            next_status = IncidentStatus.REMEDIATING
        elif body.decision == "reject":
            plan["approved"] = False
            next_status = IncidentStatus.PLANNING
        else:
            next_status = IncidentStatus.ESCALATED

        updated = repo.upsert_incident(
            {"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": next_status.value, "severity": inc["severity"], "plan": plan}
        )
        repo.append_history(incident_id, "APPROVAL_RECORDED", body.actor, body.model_dump())
        return updated

    @app.post("/incidents/{incident_id}/approvals/check-timeout")
    def check_approval_timeout(
        incident_id: str,
        elapsed_minutes: float = Query(..., ge=0.0),
    ) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")
        if inc["status"] != IncidentStatus.AWAITING_APPROVAL.value:
            return {"incident_id": incident_id, "escalated": False, "status": inc["status"]}
        timeout_mins = runtime_agent_cfg.approvals.timeout_minutes
        if elapsed_minutes >= timeout_mins:
            updated = repo.upsert_incident(
                {
                    "id": incident_id,
                    "scenario": inc["scenario"],
                    "service": inc["service"],
                    "status": IncidentStatus.ESCALATED.value,
                    "severity": inc["severity"],
                }
            )
            repo.append_history(
                incident_id,
                "APPROVAL_TIMEOUT_ESCALATED",
                "system",
                {"elapsed_minutes": elapsed_minutes, "timeout_minutes": timeout_mins, "on_timeout": runtime_agent_cfg.approvals.on_timeout},
            )
            return {"incident_id": incident_id, "escalated": True, "status": updated["status"]}
        return {"incident_id": incident_id, "escalated": False, "status": inc["status"]}

    @app.post("/incidents/{incident_id}/actions")
    def execute_action(
        incident_id: str,
        body: ActionExecuteRequest,
        remediation_adapter: str | None = Query(default=None),
    ) -> JSONResponse:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        # Idempotency check BEFORE state/approval checks (Section 12 validation order)
        existing = repo.get_idempotency(body.idempotency_key)
        if existing is not None:
            repo.append_history(incident_id, "ACTION_REPLAYED", body.actor, {"idempotency_key": body.idempotency_key})
            return JSONResponse(status_code=200, content={**existing["response_body"], "replayed": True})

        if body.role.lower() not in ALLOWED_ACTION_ROLES:
            raise api_error(403, "FORBIDDEN", f"Role '{body.role}' is not permitted to execute actions.", f"Required role in {sorted(ALLOWED_ACTION_ROLES)}.")

        plan = inc.get("plan") or {}
        if not plan:
            raise api_error(409, "INVALID_STATE_TRANSITION", "No remediation plan exists.", "Create a plan first.")

        # Distinct 409 #1: Approval not granted (authorisation & approval step)
        if plan.get("requires_approval", True) and not plan.get("approved"):
            raise api_error(409, "APPROVAL_REQUIRED", "Approval is missing for this remediation plan.", "Submit approval via /approvals.")

        # Distinct 409 #2: Human change hold precondition (when not explicitly overridden or approved for hold)
        holds = plan.get("safety_holds", [])
        if any("human_change_hold" in h for h in holds) and not body.override_human_hold and not plan.get("approved"):
            raise api_error(409, "HUMAN_CHANGE_HOLD", "Target was changed by a human too recently.", "Confirm and pass override_human_hold=true or approve.")

        current = IncidentStatus(inc["status"])
        if current not in (IncidentStatus.REMEDIATING, IncidentStatus.AWAITING_APPROVAL, IncidentStatus.PLANNING):
            raise api_error(409, "INVALID_STATE_TRANSITION", f"Cannot execute action in status {current.value}.", "Prior state retained.")

        rem_mode = remediation_adapter or os.getenv("REMEDIATION_ADAPTER") or runtime_agent_cfg.adapters.remediation
        rem_impl = build_remediation_adapter(rem_mode)
        rem_effect = rem_impl.execute_action(
            action=str(plan.get("action", "open_revert_pr")),
            target=str(plan.get("target", inc["service"])),
            idempotency_key=body.idempotency_key,
            dry_run=body.dry_run,
        )

        next_status = IncidentStatus.VERIFYING if not body.dry_run else current
        result_body = {
            "incident_id": incident_id,
            "action": plan.get("action"),
            "target": plan.get("target"),
            "adapter": rem_effect.get("adapter"),
            "effect": rem_effect.get("effect"),
            "dry_run": body.dry_run,
            "status": next_status.value,
            "replayed": False,
        }
        repo.execute_action_transaction(
            incident_id=incident_id,
            next_status=next_status.value,
            idempotency_key=body.idempotency_key,
            result_body=result_body,
            actor=body.actor,
            outbox_topic="remediation_actions",
            dry_run=body.dry_run,
        )
        event_bus.publish(DomainEvent("ACTION_EXECUTED", incident_id, body.actor, result_body))
        return JSONResponse(status_code=200, content=result_body)

    @app.post("/incidents/{incident_id}/verification")
    def verify_incident(incident_id: str, body: VerificationRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        current = IncidentStatus(inc["status"])
        if current not in (IncidentStatus.VERIFYING, IncidentStatus.REMEDIATING):
            raise api_error(409, "INVALID_STATE_TRANSITION", f"Cannot verify from status {current.value}.", "Execute remediation first.")

        verification = evaluate_verification(
            cause_removed=body.cause_removed,
            symptom_resolved_override=body.symptom_resolved,
        )
        verification["verified_by"] = body.actor
        verification["notes"] = body.notes
        next_status = IncidentStatus.VERIFYING if verification["verified"] else IncidentStatus.PLANNING
        updated = repo.upsert_incident(
            {"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": next_status.value, "severity": inc["severity"], "verification": verification}
        )
        repo.append_history(incident_id, "VERIFICATION_RECORDED", body.actor, verification)
        return updated

    @app.post("/incidents/{incident_id}/closure")
    def close_incident(incident_id: str, body: ClosureRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        verification = inc.get("verification") or {}
        if not verification.get("verified"):
            raise api_error(409, "CLOSURE_WITHOUT_VERIFICATION", "Cannot close incident without recorded verification.", "POST /verification with cause_removed=true and symptom_resolved=true first.")

        current = IncidentStatus(inc["status"])
        try:
            validate_transition(current, IncidentStatus.CLOSED)
        except InvalidTransitionError as exc:
            raise api_error(409, "INVALID_STATE_TRANSITION", str(exc), f"Current status is {current.value}.")

        updated = repo.upsert_incident(
            {"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": IncidentStatus.CLOSED.value, "severity": inc["severity"]}
        )
        repo.append_history(incident_id, "INCIDENT_CLOSED", body.actor, body.model_dump())
        return updated

    @app.post("/incidents/{incident_id}/reopen")
    def reopen_incident(incident_id: str, body: ReopenRequest) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        current = IncidentStatus(inc["status"])
        target = IncidentStatus(body.target_status)
        try:
            validate_transition(current, target)
        except InvalidTransitionError as exc:
            raise api_error(409, "INVALID_STATE_TRANSITION", str(exc), f"Current status is {current.value}.")

        updated = repo.upsert_incident(
            {"id": incident_id, "scenario": inc["scenario"], "service": inc["service"], "status": target.value, "severity": inc["severity"]}
        )
        repo.append_history(incident_id, "INCIDENT_REOPENED", body.actor, body.model_dump())
        return updated

    @app.get("/revisions")
    def get_revisions(path: str | None = Query(default=None)) -> dict[str, Any]:
        revs: list[dict[str, Any]] = []
        for b in repo.list_scenario_bundles():
            for r in b.get("revisions", []):
                if path is None or path in r.get("path", "") or path in r.get("repository", ""):
                    revs.append(r)
        return {"count": len(revs), "revisions": revs}

    @app.get("/history/{entity_id}")
    def get_history(entity_id: str) -> dict[str, Any]:
        events = repo.get_history(entity_id)
        if not events:
            raise api_error(404, "HISTORY_NOT_FOUND", f"No history found for '{entity_id}'.", "Check the entity ID.")
        return {
            "entity_id": entity_id,
            "display_timezone": "+06:00",
            "count": len(events),
            "events": _with_bst_history(events),
        }

    @app.post("/agent/kill-switch")
    def set_kill_switch(enabled: bool = Query(...), actor: str = Query(default="operator")) -> dict[str, Any]:
        runtime_agent_cfg.autonomy.kill_switch = enabled
        repo.append_history("AGENT_GLOBAL", "KILL_SWITCH_TOGGLED", actor, {"enabled": enabled})
        return {"kill_switch": runtime_agent_cfg.autonomy.kill_switch}

    @app.post("/agent/autonomy")
    def set_autonomy_level(
        level: str = Query(..., pattern="^L[0-3]$"),
        action: str | None = Query(default=None),
        actor: str = Query(default="operator"),
    ) -> dict[str, Any]:
        if action:
            runtime_agent_cfg.autonomy.per_action[action] = level
        else:
            runtime_agent_cfg.autonomy.default = level
        repo.append_history("AGENT_GLOBAL", "AUTONOMY_UPDATED", actor, {"action": action, "level": level})
        return {"default": runtime_agent_cfg.autonomy.default, "per_action": runtime_agent_cfg.autonomy.per_action}

    @app.post("/incidents/{incident_id}/agent/run")
    def run_agent_for_incident(
        incident_id: str,
        adapter: str | None = Query(default=None),
    ) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        # Gather untrusted texts from stored bundle (if any) for Scenario Q input guardrail
        untrusted_texts: list[tuple[str, str]] = []
        valid_ids: set[str] = set()
        for b in repo.list_scenario_bundles():
            if str(b.get("scenario", "")).upper() == str(inc.get("scenario", "")).upper():
                for lg in b.get("logs", []):
                    untrusted_texts.append((lg.get("id", "LOG"), lg.get("message", "")))
                    if lg.get("id"):
                        valid_ids.add(lg["id"])
                for m in b.get("metrics", []):
                    if m.get("id"):
                        valid_ids.add(m["id"])
                for s in b.get("spans", []):
                    if s.get("id"):
                        valid_ids.add(s["id"])
                for rv in b.get("revisions", []):
                    untrusted_texts.append((rv.get("id", "CFG"), rv.get("message", "")))
                    if rv.get("id"):
                        valid_ids.add(rv["id"])

        attr_res = inc.get("attribution_result") or {}
        prim_res = attr_res.get("primary_cause") or {}
        target_ref = prim_res.get("object_ref") or prim_res.get("path") or inc.get("service", "")
        prior_correction = find_applicable_correction(target_ref, repo.list_all_corrections())

        result = run_bounded_agent(
            inc,
            runtime_agent_cfg,
            untrusted_texts=untrusted_texts,
            valid_evidence_ids=valid_ids,
            adapter_override=adapter,
            llm_caller=call_llm,
            prior_correction=prior_correction,
        )
        self_telemetry.record_span("agent_run", incident_id, status=result["status"])
        if result["adapter"] == "llm":
            self_telemetry.llm_calls += 1
            if result.get("degraded_reason"):
                self_telemetry.llm_failures += 1
                self_telemetry.mark_degraded("llm", result["degraded_reason"])
            else:
                self_telemetry.clear_degraded("llm")
        repo.append_history(incident_id, "AGENT_TRAJECTORY", f"agent:{result['adapter']}", result)
        return result

    @app.get("/incidents/{incident_id}/trajectory")
    def get_agent_trajectory(incident_id: str) -> dict[str, Any]:
        events = [e for e in repo.get_history(incident_id) if e["event_type"] == "AGENT_TRAJECTORY"]
        if not events:
            raise api_error(404, "TRAJECTORY_NOT_FOUND", f"No agent trajectory for '{incident_id}'.", "Run /agent/run first.")
        return {"incident_id": incident_id, "runs": [e["payload"] for e in events]}

    @app.post("/incidents/{incident_id}/remediate/saga")
    def remediate_with_saga(
        incident_id: str,
        idempotency_key: str = Query(...),
        approved: bool = Query(default=False),
        inject_failure_at_step: str | None = Query(default=None),
    ) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")

        plan = inc.get("plan") or {}
        action = plan.get("action", "open_revert_pr")
        target = plan.get("target", "DestinationRule/ledger-service")
        autonomy = runtime_agent_cfg.autonomy.per_action.get(action, runtime_agent_cfg.autonomy.default)

        raw_ctx: dict[str, Any] = {}
        try:
            raw_ctx = load_advanced_scenario(inc["scenario"])
        except FileNotFoundError:
            pass
        hazards = analyze_gitops_hazards(raw_ctx)

        saga_res = run_remediation_saga(
            incident_id=incident_id,
            action=action,
            target=target,
            field=plan.get("parameters", {}).get("field"),
            to_value=plan.get("parameters", {}).get("to_value"),
            idempotency_key=idempotency_key,
            autonomy_level=autonomy,
            approved=approved,
            hazards=hazards,
            inject_failure_at_step=inject_failure_at_step,
        )
        self_telemetry.record_span("remediate_saga", incident_id, status=saga_res["status"])
        self_telemetry.set_alert(
            "self_heal_reverted_action",
            firing=(saga_res["status"] == "blocked_by_safety_gate" or hazards.get("flux_slow_reversion_risk", False)),
            detail=f"{incident_id}: {saga_res['status']}",
        )
        repo.append_history(incident_id, "REMEDIATION_SAGA", "system", saga_res)
        return saga_res

    @app.get("/telemetry/self")
    def get_self_telemetry() -> dict[str, Any]:
        return self_telemetry.snapshot()

    @app.get("/telemetry/alerts")
    def get_14b_alerts() -> dict[str, Any]:
        return {"alerts": self_telemetry.alerts}

    @app.post("/telemetry/alerts/{name}")
    def set_14b_alert(
        name: str,
        firing: bool = Query(...),
        detail: str = Query(default=""),
    ) -> dict[str, Any]:
        return self_telemetry.set_alert(name, firing=firing, detail=detail)

    @app.get("/learn/calibration")
    def get_calibration() -> dict[str, Any]:
        return compute_calibration(repo.list_incidents())

    @app.get("/incidents/{incident_id}/pir")
    def get_pir(incident_id: str) -> dict[str, Any]:
        inc = repo.get_incident(incident_id)
        if inc is None:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"Incident '{incident_id}' not found.", "Verify the incident ID.")
        return generate_pir(inc, repo.get_history(incident_id))

    @app.get("/health/deadman")
    def get_deadman() -> dict[str, Any]:
        return self_telemetry.deadman_status()

    @app.get("/incidents/{incident_id}/projection")
    def get_incident_projection(incident_id: str) -> dict[str, Any]:
        events = repo.get_history(incident_id)
        if not events:
            raise api_error(404, "INCIDENT_NOT_FOUND", f"No history found for '{incident_id}'.", "Verify the incident ID.")
        proj = rebuild_incident_from_events(events)
        proj["notifications_observed"] = len([n for n in notifier.sent if n["payload"].get("entity_id") == incident_id])
        return proj

    return app


app = create_app()

