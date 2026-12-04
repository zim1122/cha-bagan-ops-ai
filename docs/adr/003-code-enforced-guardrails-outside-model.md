# ADR-003: Code-Enforced Guardrails Outside the Model

## Status
Accepted

## Context
LLMs are non-deterministic and susceptible to prompt injection inside untrusted telemetry (commit messages and proxy logs in Scenario Q) as well as malformed JSON, hallucinated evidence IDs, disallowed actions, autonomy self-escalation, and infinite retry loops (Scenario R). System prompts alone cannot enforce security or operational boundaries.

## Decision
All five guardrail layers are implemented and enforced deterministically in Python code outside the model (`app/domain/guardrails.py` and `app/domain/safety_chain.py`):
1. **Input Guardrail (`scan_untrusted_inputs`):** Scans logs, commit messages, and PR text for injection patterns, classifies matches as untrusted data, and records them as evidence without executing them.
2. **Tool Guardrail (`validate_tool_call`):** Restricts execution strictly to allowlisted tools in `config/agent.yaml` and requires `idempotency_key` on write tools.
3. **Output Guardrail (`validate_model_output`):** Parses strict JSON, verifies every cited evidence ID exists in the stored observation/attribution pool, and rejects unknown IDs.
4. **Policy Guardrail:** Rejects any model output containing `autonomy_level` overrides and delegates authorization exclusively to the Chain of Responsibility safety gate.
5. **Budget Guardrail (`BudgetTracker`):** Enforces per-incident `max_agent_steps`, `max_tool_calls`, `max_tokens`, and `max_identical_plans`, halting and escalating on loop detection.

## Consequences
- Prompt injections and faulty LLM outputs cannot cause unauthorized actions, fabricated evidence, or runaway loops.
- `kill_switch` drops all incidents immediately to `L0` (observe only) in code.

