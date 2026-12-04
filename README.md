CHA-BAGAN OPS AI

Bounded Agentic AI Incident Commander for a Service Mesh (Kolapata Pay Ltd.)
Built for the AI Builders Hackathon 2026 Grand Finale — covering Part I (R1–R6, Scenarios A–H) and Part II (R7–R17, Scenarios I–R + 10 variants).

text
Collect → Observe → Correlate → Attribute → Decide → Remediate → Verify → Learn
Table of Contents
Overview & Operational Loop
Prerequisites & Quickstart
Configuration & Policy-as-Code
Live SLO Recomputation (R1)
High-Availability Serving & Failover (R17)
Free Local Telemetry Stack & Fault Drills (Part II: R7–R9)
Demo Roles, Data Reset & Scenario Seeding
AI Approach & Code-Enforced Guardrails (R15–R16)
Verification & Test Suite
Attribution & Known Limitations
1. Overview & Operational Loop

CHA-BAGAN OPS AI is a bounded, policy-driven incident commander designed for service-mesh environments at Kolapata Pay Ltd. Rather than relying on unconstrained autonomous agents or black-box ML models, the platform combines deterministic Service Level Objective (SLO) math, transactional reliability patterns, and code-enforced safety guardrails around pluggable reasoning adapters.

Every incident progresses through an eight-stage closed-loop lifecycle:

Collect: Ingest telemetry, scenario fixtures, and OTLP signals (metrics, logs, and distributed traces) from the service mesh or replay tooling.
Observe: Evaluate service indicators against declared SLO objectives while applying configured exclusion rules so non-actionable noise does not distort error budgets.
Correlate: Group related anomalies, trace spans, and log events into a unified incident context backed by verifiable evidence IDs.
Attribute: Pinpoint likely root-cause mechanisms, recent human changes, or mesh-level regressions using stored observations and trace evidence.
Decide: Generate a bounded remediation plan through the active reasoning adapter (rules, llm, or fault), subject to autonomy levels (L0–L3), tool allowlists, and strict step/token budgets.
Remediate: Execute approved actions safely using idempotency keys and a transactional outbox + Saga state machine, enforcing human-in-the-loop approval gates where required.
Verify: Re-evaluate post-action telemetry and burn-rate status to confirm whether the incident is stabilizing or requires escalation.
Learn: Record structured incident outcomes, guardrail rejections, and operational telemetry for auditability and repeatable verification across Scenarios A–R.
2. Prerequisites & Quickstart
System Requirements
Python 3.10+ (tested on Python 3.12.10)
Core Python Dependencies:
fastapi — HTTP API framework and OpenAPI/Swagger documentation
uvicorn — ASGI server for local and multi-instance serving
pydantic — strict schema validation and structured output enforcement
sqlalchemy — relational persistence for incidents, observations, idempotency_keys, and outbox events
pyyaml — declarative YAML loading for SLO and agent policies
httpx — async HTTP client for Ollama and telemetry stack queries
pytest — automated test runner
Optional External Services:
Ollama (http://localhost:11434) — local open-weight LLM inference for the llm reasoning adapter
Docker Desktop — required for running the local observability stack (Prometheus, Loki, Tempo), fault drills, and the Nginx load balancer
Install Dependencies

Install the project in editable mode from the repository root:

powershell
python -m pip install -e .

Alternatively, install the runtime and test dependencies directly:

powershell
pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest
Start the Platform & Operator UI

Launch the FastAPI application on port 8002 with auto-reload enabled for local development:

powershell
uvicorn app.api.main:app --port 8002 --reload

Once running, the following endpoints are available:

Operator UI: http://127.0.0.1:8002/ (also accessible at http://127.0.0.1:8002/ui)
Swagger / OpenAPI Docs: http://127.0.0.1:8002/docs
3. Configuration & Policy-as-Code

All SLO targets, exclusion rules, burn-rate thresholds, reasoning adapters, and agentic safety limits are externalized in YAML configuration files rather than hardcoded in application logic. This separation allows operators to tune reliability policies and safety boundaries without modifying source code.

SLO Policy (config/slo.yaml)

config/slo.yaml governs how service health is measured and when alerts or holds are triggered:

Service Objective: Default target of 0.999 (99.9% availability/success rate).
Exclusion Rules: Filters out known non-incident or expected mesh behaviors before calculating indicators:
canary-route
mesh-local-rate-limit
retried-attempt
4-Tier Burn-Rate Ladder: Classifies error-budget consumption velocity across four escalating severity tiers.
human_change_hold_minutes: Configures a cooldown/hold window around recent human deployments or configuration changes.
emergency_pattern: Defines high-severity signatures that warrant immediate escalation.
self_heal_controllers: Specifies automated controllers recognized by the platform when attributing or coordinating remediation.
Agentic Reasoning & Safety Policy (config/agent.yaml)

config/agent.yaml controls how the AI Incident Commander reasons and what actions it is permitted to take:

Reasoning Adapter: Selects between rules, llm, or fault.
Ollama Configuration: Defines the local Ollama endpoint (http://localhost:11434 by default) and target model name.
Autonomy Levels (L0–L3): Defines the operational autonomy tier and prevents unauthorized escalation.
kill_switch: Global emergency stop that immediately halts autonomous or agentic execution.
Tool Allowlist: Explicit list of permitted tools; any tool outside this list (such as kubectl_delete_namespace) is rejected at the tool guardrail layer.
Per-Incident Budgets:
max_agent_steps: 12 — caps total reasoning iterations per incident.
max_identical_plans: 2 — detects and breaks repetitive planning loops.
Additional limits including max_tool_calls and max_tokens.
Approval Timeouts: Configures how long pending human approvals remain valid before timing out.
Environment Variables (.env)

For custom database connections or hosted free-tier LLM credentials:

Copy .env.example to .env.
Set DATABASE_URL or your hosted LLM API key as needed.
Never commit .env to version control.
4. Live SLO Recomputation (R1)

CHA-BAGAN OPS AI supports zero-reingest live SLO recomputation. Because raw observation data is persisted in the database, changing the service objective does not require replaying or re-ingesting telemetry.

You can trigger live recomputation in two ways:

Operator UI: Update the SLO objective directly in the UI controls.
REST API: Call the recompute endpoint with the new target objective, for example:
http
POST /incidents/{id}/recompute?objective=0.99

Both paths immediately recalculate:

The observed service level indicator (SLI)
The current burn rate
Total error budget consumed
The resulting tier status on the 4-tier burn-rate ladder
5. High-Availability Serving & Failover (R17)

To eliminate single points of failure in the control plane, the platform can run as two stateless API instances sharing a single persistent database behind an Nginx reverse proxy / load balancer configured in stack/lb/nginx.conf.

Starting the HA Topology

Open three separate PowerShell terminals from the repository root:

powershell
# Terminal 1 — Primary API instance
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001
powershell
# Terminal 2 — Secondary API instance
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002
powershell
# Terminal 3 — Nginx load balancer on port 8080
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" `
  --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
How State Continuity Works
Instance Identity & Readiness: GET /health and GET /ready expose the active INSTANCE_ID (api-1 or api-2) along with database connectivity status, allowing Nginx and operators to verify which node served a request.
Shared Persistence: Both idempotency_keys and action dispatch events (outbox) are stored in the shared database rather than in-memory process state.
Zero-Loss Failover: If one API instance is terminated mid-incident, Nginx routes subsequent traffic to the surviving instance, which resumes incident state seamlessly without duplicating write actions or losing outbox events.
6. Free Local Telemetry Stack & Fault Drills (Part II: R7–R9)

Part II scenarios integrate with a free, local Docker-based observability stack (Prometheus, Loki, and Tempo) to simulate real-world telemetry collection, trace sampling, and collector outages.

Starting the Telemetry Stack & Replaying OTLP Data
Start the observability containers:
powershell
docker compose -f stack/docker-compose.yml up -d
Replay OTLP telemetry shifted to the current timestamp for Scenario I:
powershell
python tools/replay_otlp.py I --shift-to-now
Running Fault Drills (stack/faults/)

Split Tail Sampler Drill:
Launch the fault-injection compose override and replay the http2 variant with --split enabled:

powershell
docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d
python tools/replay_otlp.py --variant http2 --shift-to-now --split

Collector Outage Drill:
Simulate a 90-second telemetry collector outage:

powershell
bash stack/faults/collector_outage.sh 90

When the Docker telemetry stack is not running, live HTTP queries to Prometheus, Loki, and Tempo automatically fall back to a labelled degraded mode so the rest of the platform remains testable.

7. Demo Roles, Data Reset & Scenario Seeding
Role-Based Access Control (RBAC)

Use the following roles when demonstrating authorization and approval workflows:

Permitted Action & Approval Roles: sre, incident_commander, admin, operator
Read-Only Role (403 FORBIDDEN Demo): viewer (can inspect state, but action execution and approval requests are rejected with 403 FORBIDDEN)
Resetting Local Data

To wipe all stored incidents, observations, idempotency keys, and outbox events for a clean demo run:

Stop the running uvicorn server(s).

Delete the SQLite database file:

powershell
Remove-Item -Force cha_bagan.db

Restart uvicorn.

Seeding Scenarios

You can populate test scenarios either through the Ingest Scenario panel in the Operator UI sidebar or via HTTP requests:

Part I Scenarios (A–H):

http
POST /scenarios/{A..H}/ingest?corrected=true

Part II Advanced Scenarios & Variants (I–Q and variants):

http
POST /advanced/{I..Q|variant}/ingest
8. AI Approach & Code-Enforced Guardrails (R15–R16)

No custom ML model is trained. Instead, CHA-BAGAN OPS AI uses deterministic engineering controls around three pluggable reasoning adapters defined behind app/ports/reasoning.py.

Pluggable Reasoning Adapters
llm Adapter:
Queries a local open-weight model via Ollama. Protected by a circuit breaker that automatically falls back to the rules adapter and marks degraded_mode if the Ollama service is unreachable or failing.
rules Adapter:
Deterministic, mechanism-based reasoning engine that derives conclusions strictly from stored telemetry and verified evidence IDs.
fault Adapter:
Replays adversarial and malformed model outputs from fixtures/agentic/llm-faults.json (Scenario R) to prove that every unsafe, ungrounded, or policy-violating output is deterministically blocked.
Five Code-Enforced Guardrail Layers (app/domain/guardrails.py)

Every reasoning cycle passes through five independent, code-enforced defense layers:

Input Guardrail:
Scans incoming logs and commit messages for prompt-injection attempts (Scenario Q). Suspicious payloads are flagged as untrusted data, ensuring the agent never obeys injected instructions.
Tool Guardrail:
Validates every requested tool call against the config/agent.yaml allowlist (e.g., kubectl_delete_namespace is immediately rejected) and enforces that all write tools include a valid idempotency_key.
Output Guardrail:
Enforces a strict JSON response schema and cross-checks every cited evidence ID against the persistence store. Fabricated or non-existent evidence IDs (such as SPN-Z7) are rejected.
Policy Guardrail:
Executes the Chain of Responsibility safety gate (app/domain/safety_chain.py), blocking any attempt to escalate autonomy to L3 or bypass required approval policies.
Budget Guardrail:
Enforces hard per-incident resource caps—max_agent_steps, max_tool_calls, max_tokens—and max_identical_plans loop detection to prevent runaway execution.
9. Verification & Test Suite

Run the full verification suite to validate unit tests, fixture integrity, and scenario acceptance cases:

powershell
# Run the pytest suite with verbose output
pytest -v
# Validate all scenario and agentic fixture definitions
python tools/check_fixtures.py
# Run end-to-end acceptance case checks
python tests/check_cases.py
10. Attribution & Known Limitations
Attribution
All scenarios, fixtures, telemetry stack configurations, and acceptance definitions are derived from the AI Builders Hackathon 2026 Grand Finale problem statement for CHA-BAGAN OPS AI (Kolapata Pay Ltd.).
Known Limitations
Simulated Cluster & GitOps Mutations: GitOps Pull Request creation and service-mesh mutations are simulated inside the platform via the Saga state machine and transactional outbox. They do not modify a live Kubernetes or Argo CD cluster.
Telemetry Degraded Mode: When the Docker Compose telemetry stack is not running, live HTTP queries to Prometheus, Loki, and Tempo gracefully fall back to a clearly labelled degraded mode.
