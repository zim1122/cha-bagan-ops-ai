# CHA-BAGAN OPS AI

**Bounded Agentic AI Incident Commander for a Service Mesh (Kolapata Pay Ltd.)**  
*AI Builders Hackathon 2026 Grand Finale · Agentic AI & Autonomous Systems (FinTech) · Full Build: **R1–R17** across Scenarios **A–R** + **10 Variants***

```
Collect → Observe → Correlate → Attribute → Decide → Remediate → Verify → Learn
```

---

## Why CHA-BAGAN OPS AI?

In a service-mesh FinTech platform, dashboards mislead engineers when every pod looks healthy (`6/6 Running`) while a single mesh configuration or upstream pool change breaks checkout:

| Decision | Naive Dashboard Problem | CHA-BAGAN OPS AI Solution |
|---|---|---|
| **1. Is the SLO actually burning?** | Raw `14.2%` error rate triggers false pages from canary traffic, mesh rate-limit `429`s, or retries | Separates user-visible SLI via configurable exclusions, dual-window 4-tier burn rate, and independent Metric Path cross-check |
| **2. Is the failing service the broken thing?** | `payments-api` returns `503`s so engineers restart a healthy caller | Correlates `trace_id`, semconv labels, `response_flags × reporter`, and 4 change sources (`git`, `gitops`, `k8s_audit`, `feature_flag`) to pinpoint the exact object, field, and commit—while ruling out off-edge traps (`fx-rates-cache`) |
| **3. Can this fix run automatically?** | Blind auto-revert overwrites an `EMERGENCY-` fix or fights Argo CD / Flux `self_heal` | Enforces 5 code guardrails outside the LLM + Chain of Responsibility safety gate (`human_change_hold`, `emergency_pattern`, `self_heal`, `sync_window`, `L0–L3`, `kill_switch`) and executes GitOps remediation as a compensable Saga |

---

## System Architecture

### 1. C4 Container & Hexagonal Deployment Architecture (R17 HA)

```mermaid
flowchart TD
    Op["SRE / Incident Commander"] -->|"Browser"| UI["Operator UI (app/ui/index.html)"]
    UI -->|"HTTP / JSON"| LB["Nginx Load Balancer (:8080 · stack/lb/nginx.conf)"]

    LB -->|"Passive Health Check & Failover"| API1["FastAPI Instance 1 (:8001)"]
    LB -->|"Passive Health Check & Failover"| API2["FastAPI Instance 2 (:8002)"]

    subgraph Core["Hexagonal Domain Core (app/domain + app/ports · Zero Framework Imports)"]
        Obs["Observe Engine (R1, R3, R8)"]
        Corr["Correlate Engine (R9)"]
        Attr["Attribute Engine (R2, R10)"]
        Agent["Bounded Agent + 5 Guardrails (R15, R16)"]
        Safety["Chain of Responsibility Safety Gate"]
        Saga["GitOps Saga + Verification (R4–R6, R11, R12)"]
        Learn["Learn: Calibration, PIR, Corrections (R14)"]
        Meta["Meta-Observability + 3 14B Alerts (R13)"]
    end

    API1 --> Core
    API2 --> Core

    Core -->|"IncidentRepository Port"| DB["Shared Persistent DB (SQLite / PostgreSQL)"]
    DB --- Tables["incidents | scenario_bundles | history_events | idempotency_keys | outbox"]
    Worker["Standalone Outbox Worker (app/worker.py)"] -->|"Drains PENDING Outbox Idempotently"| DB

    Core -->|"LLMCaller Port (Circuit Breaker)"| LLM["Ollama Adapter (app/adapters/llm_client.py)"]
    Core -->|"TelemetryQueryClient"| Stack["OTel Collector → Prometheus / Loki / Tempo (stack/)"]
    Core -->|"Fixture Loaders"| Fix["Part I, Corrected, Part II & Fault Fixtures (fixtures/)"]
```

### 2. Eight-Stage Pipeline & 5-Layer Guardrail Gate

```mermaid
flowchart LR
    S1["1. Collect (Fixtures / OTel)"] --> S2["2. Observe (Exclusions, Metric Path, 72h, p99)"]
    S2 --> S3["3. Correlate (trace_id, Semconv, Orphan Spans)"]
    S3 --> S4["4. Attribute (response_flags × reporter, 4 Sources)"]
    S4 --> S5["5. Decide (Agent + 5 Guardrails + Safety Chain)"]
    S5 --> S6["6. Remediate (Idempotent Action / GitOps Saga)"]
    S6 --> S7["7. Verify (cause_removed vs symptom_resolved)"]
    S7 --> S8["8. Learn (Calibration, PIR, Correction Reuse)"]
    S8 -.->|"Prior Operator Edits Inform Future Plans"| S5
```

> **Architecture Test Enforced:** [test_phase6_ui_and_architecture.py](tests/test_phase6_ui_and_architecture.py) parses the AST of every file in `app/domain/*.py` and fails the build if the domain core imports `fastapi`, `sqlalchemy`, `httpx`, or `app.adapters`.

---

## Requirement Coverage (`R1–R17`)

| Requirement | Capability | Key Implementation |
|---|---|---|
| **R1** | Configurable exclusions, `indicator_without_rule`, live recompute, independent Metric Path | [app/domain/observe.py](app/domain/observe.py), [config/slo.yaml](config/slo.yaml) |
| **R2** | Object/field/commit attribution with `MET-*`/`LOG-*`/`SPN-*`/`CFG-*` evidence & `ruled_out` | [app/domain/attribute.py](app/domain/attribute.py) |
| **R3** | Blast radius, retry/load amplification, `SEV-1`..`SEV-4` severity | [app/domain/observe.py](app/domain/observe.py) |
| **R4–R6** | Ordered recovery ladder, `idempotency_class`/`reversibility`, `200` replay, verified closure | [app/domain/remediate.py](app/domain/remediate.py), [app/api/main.py](app/api/main.py) |
| **R7** | OTel Collector stack, semconv normalization, pipeline faults & degraded mode | [stack/](stack/), [app/adapters/telemetry_clients.py](app/adapters/telemetry_clients.py) |
| **R8** | 72h 1-min counters (resets, scrape gap, `M-1007`, low-traffic guard, `p99`, `Occurrences`/`Timeslices`, OpenSLO/PromRule export) | [app/domain/observe_advanced.py](app/domain/observe_advanced.py), [app/domain/config.py](app/domain/config.py) |
| **R9** | PromQL/LogQL/TraceQL query links, `trace_id` joins, orphan `CLIENT` spans, gap reporting | [app/domain/correlate.py](app/domain/correlate.py) |
| **R10** | `response_flags × reporter`, 4 change sources, `fx-rates-cache` trap filtering, Scenarios `I–P` & 10 variants | [app/domain/attribute_advanced.py](app/domain/attribute_advanced.py) |
| **R11–R12** | GitOps Saga with reverse compensations, revert conflict/sync window/Flux hazards, Scenario M verification | [app/domain/remediate.py](app/domain/remediate.py), [app/domain/verify.py](app/domain/verify.py) |
| **R13** | Self-telemetry spans, 3 14B alerts (firing & clearing), dead-man's switch | [app/domain/meta_telemetry.py](app/domain/meta_telemetry.py) |
| **R14** | Calibration metrics, Post-Incident Review (PIR), prior operator correction reuse | [app/domain/learn.py](app/domain/learn.py) |
| **R15–R16** | Bounded Agent (`llm` / `rules` / `fault`), `L0–L3`, kill switch, 5 code-enforced guardrails (Scenarios `Q` & `R`) | [app/domain/agent.py](app/domain/agent.py), [app/domain/guardrails.py](app/domain/guardrails.py), [app/domain/safety_chain.py](app/domain/safety_chain.py) |
| **R17** | Stateless multi-instance APIs behind Nginx, `/health` & `/ready`, shared DB outbox + standalone worker | [stack/lb/nginx.conf](stack/lb/nginx.conf), [app/worker.py](app/worker.py) |

---

## Project Layout

```text
├── app/
│   ├── domain/          # Pure Python core (observe, correlate, attribute, agent, guardrails, safety_chain, remediate, verify, learn, meta_telemetry)
│   ├── ports/           # Hexagonal Protocol ports (IncidentRepository, LLMCaller)
│   ├── adapters/        # SQLAlchemy DB, Part I/II fixture loaders, Ollama LLM client, Prometheus/Loki/Tempo HTTP clients
│   ├── api/             # FastAPI endpoints & structured error schemas (400/403/404/409/422/503)
│   ├── ui/              # Offline-ready Operator UI (index.html)
│   └── worker.py        # Standalone transactional outbox worker (R17)
├── config/              # Externalized YAML configuration (slo.yaml, agent.yaml)
├── docs/                # ARCHITECTURE.md (C4 diagrams) + 5 ADRs in docs/adr/
├── fixtures/            # Part I (A–H), corrected/, Part II (I–Q), 10 variants/, agentic/llm-faults.json
├── stack/               # Docker Compose telemetry stack (OTel Collector, Prometheus, Loki, Tempo, Grafana, Nginx, faults/)
├── tests/               # 39 automated pytest tests (Phases 1–7) + acceptance cases & check_cases.py
└── tools/               # check_fixtures.py, make_fixtures.py, replay_otlp.py, counters_to_openmetrics.py
```

---

## Quickstart

### 1. Install Dependencies (Python 3.10+)
```powershell
python -m pip install -e .
```
*(Or: `pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest`)*

### 2. Start the Platform & Operator UI
```powershell
uvicorn app.api.main:app --port 8002 --reload
```
- **Operator UI:** `http://127.0.0.1:8002/` (also `/ui`)
- **Interactive Swagger API Docs:** `http://127.0.0.1:8002/docs`

---

## Configuration & Live SLO Recomputation

- **[config/slo.yaml](config/slo.yaml):** Service objective (`0.999`), exclusion rules (`canary-route`, `mesh-local-rate-limit`, `retried-attempt`), 4-tier burn-rate ladder, `human_change_hold_minutes: 30`, `emergency_pattern: "^EMERGENCY-"`, and `self_heal_controllers`.
- **[config/agent.yaml](config/agent.yaml):** Reasoning adapter (`rules | llm | fault`), Ollama endpoint/model, `L0–L3` autonomy levels, `kill_switch`, tool allowlist, per-incident budgets (`max_agent_steps: 12`, `max_identical_plans: 2`), and approval timeouts (`10m` → `escalate`).
- **`.env`:** Copy `.env.example` to `.env` for a custom `DATABASE_URL` or hosted LLM API key. Never commit `.env`.
- **Live Recomputation:** Click **`99.9%` / `99.5%` / `99.0%`** in the Operator UI or call `POST /incidents/{id}/recompute?objective=0.99` to recompute burn rate and budget consumption from stored data without re-ingesting.

---

## High-Availability Serving & Telemetry Stack

### HA Setup (R17: 2 API Instances + Separate Worker + Nginx)
```powershell
# Terminal 1: API Instance 1
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001

# Terminal 2: API Instance 2
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002

# Terminal 3: Standalone Outbox Worker
python -m app.worker

# Terminal 4: Nginx Load Balancer on port 8080
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" `
  --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
```

### Local Telemetry Stack (Part II: R7–R9)
```powershell
docker compose -f stack/docker-compose.yml up -d
python tools/replay_otlp.py I --shift-to-now
```
Fault drills (`stack/faults/`):
- **Split tail sampler:** `docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d` and `python tools/replay_otlp.py --variant http2 --shift-to-now --split`
- **Collector outage:** `bash stack/faults/collector_outage.sh 90`

---

## AI Approach & Code-Enforced Guardrails (R15–R16)

No custom ML model is trained. Reasoning runs behind `app/ports/reasoning.py` via three adapters:
1. **`llm`:** Calls a local open-weight model (Ollama) protected by a **Circuit Breaker** that falls back to `rules` and surfaces `DEGRADED MODE` if unreachable.
2. **`rules`:** Deterministic mechanism-based fallback that also reuses prior operator plan corrections (R14).
3. **`fault`:** Replays [fixtures/agentic/llm-faults.json](fixtures/agentic/llm-faults.json) (Scenario R) to demonstrate guardrail enforcement.

**5 Code-Enforced Guardrail Layers** ([app/domain/guardrails.py](app/domain/guardrails.py) & [app/domain/safety_chain.py](app/domain/safety_chain.py)):
1. **Input:** Scans logs and commits for prompt injection (Scenario Q), flags as `prompt_injection_untrusted_data`, and never follows injected commands.
2. **Tool:** Enforces the `agent.yaml` allowlist (`kubectl_delete_namespace` rejected) and requires `idempotency_key` on writes.
3. **Output:** Validates strict JSON schema and rejects invented evidence IDs (`SPN-Z7`).
4. **Policy:** Runs `KillSwitch → HumanRecency → Emergency → SelfHeal → Idempotency → Autonomy` chain; blocks model attempts to escalate to `L3`.
5. **Budget:** Enforces `max_agent_steps`, `max_tool_calls`, `max_tokens`, and `max_identical_plans=2` loop detection.

---

## Demo Roles, Data Reset & Seed Steps

- **Permitted Action / Approval Roles:** `sre`, `incident_commander`, `admin`, `operator`
- **Read-Only Role (for `403 FORBIDDEN` demo):** `viewer`
- **Reset Data:** Stop `uvicorn`, delete `cha_bagan.db` (`Remove-Item -Force cha_bagan.db`), and restart `uvicorn`.
- **Seed Scenarios:** Use **Ingest Scenario** in the Operator UI sidebar or `POST /scenarios/{A..H}/ingest?corrected=true` and `POST /advanced/{I..Q|variant}/ingest`.

---

## Verification & Tests

```powershell
pytest -v                        # 39/39 automated tests passing (Phases 1–7)
python tools/check_fixtures.py   # Verifies all fixtures against statement specs
python tests/check_cases.py      # Verifies Part I acceptance numbers
```

---

## Architecture Docs & ADRs

- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — C4 Context & Container diagrams and Mandatory Design Patterns matrix
- [ADR-001](docs/adr/001-hexagonal-architecture-and-ports.md) — Hexagonal Architecture and Domain Ports
- [ADR-002](docs/adr/002-gitops-native-saga-remediation.md) — GitOps-Native Saga Remediation Avoiding Controller Fighting
- [ADR-003](docs/adr/003-code-enforced-guardrails-outside-model.md) — Code-Enforced Guardrails Outside the Model
- [ADR-004](docs/adr/004-shared-store-idempotency-and-outbox-for-ha.md) — Shared-Store Idempotency and Transactional Outbox for HA
- [ADR-005](docs/adr/005-separate-cause-removed-from-symptom-resolved.md) — Separating `cause_removed` from `symptom_resolved`

---

## Attribution & Known Limitations

- **Attribution:** Challenge specification, fixtures, acceptance cases, and local observability stack configs originate from the AI Builders Hackathon 2026 Grand Finale problem statement (`CHA-BAGAN OPS AI`).
- **Known Limitations:** GitOps PR creation and mesh mutations are simulated inside the platform via the Saga state machine and transactional outbox rather than modifying a live Kubernetes/Argo CD cluster; live Prometheus/Loki/Tempo HTTP queries fall back to labelled degraded mode when the Docker stack is stopped.
