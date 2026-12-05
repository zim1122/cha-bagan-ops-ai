# Architecture Overview — CHA-BAGAN OPS AI

## 1. C4 Context Diagram

```mermaid
flowchart LR
    Operator["SRE / Incident Commander"] -->|"Reviews incidents, approves plans, toggles kill switch"| Platform["CHA-BAGAN OPS AI Platform"]
    Mesh["Service Mesh Telemetry (Fixtures / OTel Stack)"] -->|"Metrics, Logs, Traces, 4-Source Changes"| Platform
    LLM["Local Open-Weight LLM (Ollama)"] <-->|"Bounded JSON Proposals (Circuit-Broken)"| Platform
    Platform -->|"Field-level Revert PRs & Compensations"| GitOps["Git & GitOps Controllers (Argo CD / Flux)"]
    Platform -->|"Self-Telemetry & Dead-Man Switch"| Meta["Platform Observability"]
```

## 2. C4 Container Diagram

```mermaid
flowchart TD
    UI["Operator UI (app/ui/index.html)"] -->|"HTTP/JSON"| LB["Nginx Load Balancer (:8080)"]
    LB -->|"Passive Health Checks & Retry"| API1["FastAPI Instance 1 (:8001)"]
    LB -->|"Passive Health Checks & Retry"| API2["FastAPI Instance 2 (:8002)"]

    subgraph Core["Hexagonal Core (app/domain + app/ports)"]
        Obs["Observe Engine (R1, R3, R8)"]
        Corr["Correlate Engine (R9)"]
        Attr["Attribute Engine (R2, R10)"]
        Agent["Bounded Agent + 5 Guardrails (R15, R16)"]
        Safety["Chain of Responsibility Safety Gate"]
        Saga["GitOps Saga + Verification (R4-R6, R11, R12)"]
    end

    API1 --> Core
    API2 --> Core
    Core -->|"IncidentRepository Port"| DB["Shared Persistent DB (SQLite / PostgreSQL)"]
    DB --- Tables["incidents | history_events | idempotency_keys | outbox"]
    Core -->|"LLMCaller Port"| Ollama["Ollama Adapter (app/adapters/llm_client.py)"]
    Core -->|"TelemetryQueryClient"| Stack["Prometheus / Loki / Tempo"]
```

## 3. Hexagonal Boundary & Mandatory Patterns (Section 19)

The domain core (`app/domain/`) owns all business logic and port protocols (`app/ports/`). Infrastructure adapters (`app/adapters/`, `app/api/`) sit strictly outside the core, enforced by an automated AST boundary test in `tests/test_phase6_ui_and_architecture.py`.

| Pattern | Where Implemented | Purpose |
|---|---|---|
| **Pipes & Filters** | `observe` → `correlate` → `attribute` → `agent` → `remediate` → `verify` → `learn` | Typed stage outputs; any stage can halt or route to manual review |
| **Strategy + Specification** | `app/domain/config.py`, `app/domain/observe.py` | Config-driven exclusion rules, `occurrences`/`timeslices`, ladder, autonomy |
| **Chain of Responsibility** | `app/domain/safety_chain.py` | `KillSwitch → HumanRecency → Emergency → SelfHeal → SyncWindow → Idempotency → BlastRadius → Autonomy → Approval` |
| **State Machine** | `app/domain/lifecycle.py` | Enforces valid Section 9 incident transitions (including `CLOSED → ATTRIBUTED` reopen) |
| **Command + Saga** | `app/domain/remediate.py`, `app/adapters/remediation_adapters.py` | Dual adapters (`simulated_cluster` / `git_pr`), idempotency, reverse compensations |
| **Transactional Outbox** | `app/adapters/db/repository.py` (`execute_action_transaction`) | Incident state, idempotency, outbox & audit written in ONE DB transaction |
| **Event Sourcing + CQRS** | `app/domain/events.py` (`rebuild_incident_from_events`) | State & `/projection` rebuilt directly from append-only event stream |
| **Anti-Corruption Layer** | `normalize_span_attributes`, `validate_model_output` | Normalizes OTLP semconv and validates raw LLM JSON at boundaries |
| **Circuit Breaker, Bulkhead, Retry Budget** | `app/domain/resilience.py`, `app/adapters/telemetry_clients.py` | Stateful `CLOSED → OPEN → HALF_OPEN` breaker, bounded concurrency & retry cap |
| **Observer / Domain Events** | `app/domain/events.py` (`DomainEventBus`) | Decouples stages from `InMemoryNotificationAdapter` & `SelfTelemetryRegistry` |

