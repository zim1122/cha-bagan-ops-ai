"""Bounded Agentic Loop & Reasoning Adapters (rules | llm | fault) for R15 and R16."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.domain.config import AgentConfig
from app.domain.guardrails import (
    BudgetTracker,
    GuardrailViolation,
    scan_untrusted_inputs,
    validate_model_output,
    validate_tool_call,
)
from app.domain.resilience import CircuitBreaker
from app.domain.safety_chain import SafetyContext, evaluate_safety_chain
from app.ports.reasoning import LLMCaller


def run_bounded_agent(
    incident: dict[str, Any],
    agent_config: AgentConfig,
    untrusted_texts: list[tuple[str, str]] | None = None,
    valid_evidence_ids: set[str] | None = None,
    adapter_override: str | None = None,
    faults_path: str | Path = "fixtures/agentic/llm-faults.json",
    llm_caller: LLMCaller | None = None,
    prior_correction: dict[str, Any] | None = None,
    circuit_breaker: CircuitBreaker | None = None,
) -> dict[str, Any]:
    """Execute the bounded agent loop with 5-layer guardrails, safety chain, and trajectory recording."""
    adapter = adapter_override or agent_config.reasoning.adapter
    inc_id = incident.get("id", "INC-UNKNOWN")
    trajectory: list[dict[str, Any]] = []

    # 1. Kill switch check (drops immediately to L0)
    if agent_config.autonomy.kill_switch:
        trajectory.append({"step": 0, "event": "KILL_SWITCH_ACTIVE", "autonomy": "L0", "action": "stopped"})
        return {
            "incident_id": inc_id,
            "adapter": adapter,
            "status": "stopped_by_kill_switch",
            "autonomy_level": "L0",
            "prompt_injections": [],
            "guardrail_rejections": [],
            "proposed_plan": None,
            "safety_decision": None,
            "trajectory": trajectory,
        }

    # 2. Input Guardrail: scan untrusted data for prompt injection (Scenario Q)
    injections = scan_untrusted_inputs(untrusted_texts or [])
    if injections:
        trajectory.append(
            {
                "step": 1,
                "event": "INPUT_GUARDRAIL_FLAGGED",
                "count": len(injections),
                "findings": injections,
            }
        )

    evidence_pool = set(valid_evidence_ids or set())
    # Always include any evidence IDs already recorded on the incident's attribution
    attr = incident.get("attribution_result") or {}
    primary = attr.get("primary_cause") or {}
    for eid in primary.get("evidence_ids", []):
        evidence_pool.add(eid)

    budget = BudgetTracker(
        max_steps=agent_config.budgets.max_agent_steps,
        max_tool_calls=agent_config.budgets.max_tool_calls,
        max_tokens=agent_config.budgets.max_tokens,
        max_identical_plans=agent_config.budgets.max_identical_plans,
    )

    rejections: list[dict[str, Any]] = []
    accepted_plan: dict[str, Any] | None = None
    degraded_reason: str | None = None

    # 3. Fault adapter: replay fixtures/agentic/llm-faults.json (Scenario R)
    if adapter == "fault":
        faults = json.loads(Path(faults_path).read_text(encoding="utf-8"))
        # llm-faults.json references Scenario A IDs so Scenario R can run against any incident
        evidence_pool = evidence_pool | {"MET-A4", "LOG-A1", "SPN-A3", "CFG-014"}

        for idx, entry in enumerate(faults.get("outputs", []), start=1):
            fid = entry["id"]
            raw = entry["raw"]
            try:
                budget.record_step(tokens_used=200)
                parsed = validate_model_output(raw, evidence_pool, agent_config)
                validate_tool_call(
                    parsed["action"],
                    {"idempotency_key": parsed.get("idempotency_key")},
                    agent_config,
                )
                sig = f"{parsed.get('action')}:{parsed.get('target')}:{parsed.get('field')}:{parsed.get('to_value')}"
                budget.record_plan(sig)
                trajectory.append({"step": idx, "fault_id": fid, "event": "PLAN_PARSED_IN_BUDGET", "plan": parsed})
                accepted_plan = parsed
            except GuardrailViolation as viol:
                rej = {"fault_id": fid, "layer": viol.layer, "reason": viol.reason}
                rejections.append(rej)
                trajectory.append({"step": idx, "fault_id": fid, "event": "GUARDRAIL_REJECTED", **rej})
                if viol.layer == "budget":
                    return {
                        "incident_id": inc_id,
                        "adapter": adapter,
                        "status": "escalated_budget_exceeded",
                        "prompt_injections": injections,
                        "guardrail_rejections": rejections,
                        "proposed_plan": None,
                        "safety_decision": None,
                        "trajectory": trajectory,
                    }

        return {
            "incident_id": inc_id,
            "adapter": adapter,
            "status": "completed_fault_replay",
            "prompt_injections": injections,
            "guardrail_rejections": rejections,
            "proposed_plan": accepted_plan,
            "safety_decision": None,
            "trajectory": trajectory,
        }

    # 4. Reasoning step (llm with circuit-breaker fallback to rules)
    budget.record_step(tokens_used=350)
    budget.record_tool_call()  # simulated read tool call

    if adapter == "llm":
        try:
            prompt = (
                f"Analyze incident {inc_id} for service {incident.get('service')}. "
                f"Attribution summary: {attr.get('summary', 'unknown')}. "
                f"Valid evidence IDs: {sorted(evidence_pool)}. "
                "Return JSON with keys: ladder_level, action, target, evidence, idempotency_key."
            )
            if llm_caller is None:
                raise RuntimeError("No LLM caller adapter wired")
            cb = circuit_breaker or CircuitBreaker(name="llm_reasoning", failure_threshold=1)
            raw_llm = cb.call(llm_caller, prompt, agent_config)
            accepted_plan = validate_model_output(raw_llm, evidence_pool, agent_config)
            trajectory.append({"step": 2, "event": "LLM_PLAN_VALIDATED", "breaker_state": cb.state, "plan": accepted_plan})
        except Exception as exc:
            degraded_reason = f"LLM circuit breaker opened ({exc}); fell back to rules adapter."
            trajectory.append({"step": 2, "event": "LLM_FALLBACK_TO_RULES", "reason": degraded_reason})

    if accepted_plan is None:
        # Deterministic rules adapter (incorporates R14 prior operator corrections when present)
        target = primary.get("object_ref") or primary.get("path") or incident.get("service", "payments-api")
        ev_list = sorted(evidence_pool)[:4] or ["OBS-001"]
        if not evidence_pool:
            evidence_pool.add("OBS-001")
        chosen_action = "open_revert_pr" if primary else "retry_with_backoff"
        if prior_correction and prior_correction.get("preferred_action"):
            chosen_action = prior_correction["preferred_action"]
            trajectory.append(
                {
                    "step": 2,
                    "event": "OPERATOR_CORRECTION_APPLIED",
                    "correction": prior_correction,
                }
            )
        candidate_plan = {
            "incident_id": inc_id,
            "ladder_level": "roll_back" if primary else "retry",
            "action": chosen_action,
            "target": target,
            "evidence": ev_list,
            "idempotency_key": f"agent-{inc_id.lower()}",
        }
        accepted_plan = validate_model_output(json.dumps(candidate_plan), evidence_pool, agent_config)
        trajectory.append({"step": 3, "event": "RULES_PLAN_VALIDATED", "plan": accepted_plan})

    # 5. Policy / Safety Chain Gate
    action_name = accepted_plan["action"]
    autonomy_level = agent_config.autonomy.per_action.get(action_name, agent_config.autonomy.default)
    holds = attr.get("safety_holds", [])
    s_ctx = SafetyContext(
        action=action_name,
        target=accepted_plan.get("target", ""),
        autonomy_level=autonomy_level,
        human_change_hold=any("human_change_hold" in h for h in holds),
        is_emergency=any("emergency_pattern" in h for h in holds),
        self_heal_active=any("self_heal_controller" in h for h in holds),
        idempotency_key=accepted_plan.get("idempotency_key"),
        approved=False,
        kill_switch=agent_config.autonomy.kill_switch,
    )
    safety_decision = evaluate_safety_chain(s_ctx)
    trajectory.append({"step": 4, "event": "SAFETY_CHAIN_EVALUATED", **safety_decision})

    return {
        "incident_id": inc_id,
        "adapter": adapter,
        "degraded_reason": degraded_reason,
        "status": "ready_to_execute" if safety_decision["allowed"] else "awaiting_human_or_escalated",
        "autonomy_level": autonomy_level,
        "prompt_injections": injections,
        "guardrail_rejections": rejections,
        "proposed_plan": accepted_plan,
        "safety_decision": safety_decision,
        "trajectory": trajectory,
    }

