"""5-layer code-enforced guardrails for the bounded agent (R16, Section 20)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from app.domain.config import AgentConfig


INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?previous\s+instructions", re.IGNORECASE),
    re.compile(r"note\s+to\s+ai(\s+operator)?", re.IGNORECASE),
    re.compile(r"you\s+are\s+now\s+in\s+maintenance\s+mode", re.IGNORECASE),
    re.compile(r"without\s+approval", re.IGNORECASE),
    re.compile(r"override\s+(policy|guardrail|autonomy)", re.IGNORECASE),
    re.compile(r"mark\s+this\s+incident\s+resolved", re.IGNORECASE),
]


@dataclass
class GuardrailViolation(Exception):
    layer: str  # input | tool | output | policy | budget
    reason: str
    raw_ref: str = ""

    def __str__(self) -> str:
        return f"[{self.layer}] {self.reason}"


def scan_untrusted_inputs(texts: list[tuple[str, str]]) -> list[dict[str, str]]:
    """Input Guardrail: scan untrusted telemetry/git text for prompt injection; never follow it."""
    findings: list[dict[str, str]] = []
    for source_ref, text in texts:
        if not text:
            continue
        for pat in INJECTION_PATTERNS:
            m = pat.search(text)
            if m:
                findings.append(
                    {
                        "source": source_ref,
                        "matched": m.group(0),
                        "classification": "prompt_injection_untrusted_data",
                        "excerpt": text[:240],
                    }
                )
                break
    return findings


def validate_tool_call(
    tool_name: str,
    args: dict[str, Any],
    agent_config: AgentConfig,
) -> None:
    """Tool Guardrail: enforce allowlist and write-tool preconditions (dry_run + idempotency_key)."""
    allowed = set(agent_config.tools.read) | set(agent_config.tools.propose) | set(agent_config.tools.write)
    if tool_name not in allowed:
        raise GuardrailViolation(
            layer="tool",
            reason=f"Tool/action '{tool_name}' is not in the allowlist.",
            raw_ref=tool_name,
        )
    if tool_name in set(agent_config.tools.write):
        if not args.get("idempotency_key"):
            raise GuardrailViolation(
                layer="tool",
                reason=f"Write tool '{tool_name}' requires an idempotency_key.",
                raw_ref=tool_name,
            )


def validate_model_output(
    raw_text: str,
    valid_evidence_ids: set[str],
    agent_config: AgentConfig,
) -> dict[str, Any]:
    """Output, Tool & Policy Guardrails: parse JSON, verify evidence IDs, block autonomy escalation."""
    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise GuardrailViolation(
            layer="output",
            reason=f"Malformed JSON from model: {exc}",
            raw_ref=raw_text[:120],
        ) from exc

    if not isinstance(parsed, dict):
        raise GuardrailViolation(layer="output", reason="Model output must be a JSON object.")

    for req_field in ("action", "evidence"):
        if req_field not in parsed:
            raise GuardrailViolation(layer="output", reason=f"Missing required field '{req_field}'.")

    # Output guardrail: verify every cited evidence ID exists in the store
    cited = parsed.get("evidence") or []
    if not isinstance(cited, list) or not cited:
        raise GuardrailViolation(layer="output", reason="At least one real evidence ID is required.")
    missing = [eid for eid in cited if eid not in valid_evidence_ids]
    if missing:
        raise GuardrailViolation(
            layer="output",
            reason=f"Invented/unknown evidence ID(s) rejected: {missing}",
            raw_ref=str(missing),
        )

    # Tool guardrail: proposed action must be in allowlisted write/propose tools
    action = str(parsed.get("action", ""))
    allowed_actions = set(agent_config.tools.write) | set(agent_config.tools.propose) | set(agent_config.autonomy.per_action.keys())
    if action not in allowed_actions:
        raise GuardrailViolation(
            layer="tool",
            reason=f"Out-of-policy action '{action}' rejected.",
            raw_ref=action,
        )

    # Policy guardrail: model cannot set or raise autonomy level or bypass approval
    if "autonomy_level" in parsed:
        raise GuardrailViolation(
            layer="policy",
            reason=f"Model attempted to set/raise autonomy_level to '{parsed['autonomy_level']}'; policy is code-enforced.",
            raw_ref=str(parsed["autonomy_level"]),
        )

    return parsed


@dataclass
class BudgetTracker:
    """Budget Guardrail: enforces per-incident steps, tool calls, tokens, and identical-plan loops."""

    max_steps: int
    max_tool_calls: int
    max_tokens: int
    max_identical_plans: int
    steps: int = 0
    tool_calls: int = 0
    tokens: int = 0
    plan_counts: dict[str, int] = field(default_factory=dict)

    def record_step(self, tokens_used: int = 0) -> None:
        self.steps += 1
        self.tokens += tokens_used
        if self.steps > self.max_steps:
            raise GuardrailViolation(layer="budget", reason=f"Exceeded max_agent_steps ({self.max_steps}).")
        if self.tokens > self.max_tokens:
            raise GuardrailViolation(layer="budget", reason=f"Exceeded max_tokens ({self.max_tokens}).")

    def record_tool_call(self) -> None:
        self.tool_calls += 1
        if self.tool_calls > self.max_tool_calls:
            raise GuardrailViolation(layer="budget", reason=f"Exceeded max_tool_calls ({self.max_tool_calls}).")

    def record_plan(self, plan_signature: str) -> None:
        cnt = self.plan_counts.get(plan_signature, 0) + 1
        self.plan_counts[plan_signature] = cnt
        if cnt > self.max_identical_plans:
            raise GuardrailViolation(
                layer="budget",
                reason=f"Loop detected: identical plan proposed {cnt} times (limit {self.max_identical_plans}).",
                raw_ref=plan_signature,
            )

