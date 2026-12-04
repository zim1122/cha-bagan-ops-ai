# 🌿 CHA-BAGAN OPS AI

### Bounded Agentic AI Incident Commander for a Service Mesh

**Kolapata Pay Ltd. | AI Builders Hackathon 2026 – Grand Finale**

<p align="center">
  <strong>Collect → Observe → Correlate → Attribute → Decide → Remediate → Verify → Learn</strong>
</p>

---

## 📌 Project Overview

**CHA-BAGAN OPS AI** is a bounded, policy-driven Agentic AI Incident Commander designed to intelligently detect, investigate, analyze, and respond to operational incidents in a microservices environment powered by a Service Mesh.

Developed for the **AI Builders Hackathon 2026 Grand Finale**, the platform addresses the challenges of modern distributed systems, where a single service failure can trigger cascading failures across multiple interconnected services.

Instead of depending on unrestricted autonomous AI agents or black-box machine learning models, CHA-BAGAN OPS AI combines:

- Deterministic Service Level Objective (SLO) calculations.
- Distributed telemetry analysis.
- Evidence-based root cause attribution.
- Policy-driven AI reasoning.
- Controlled and auditable remediation.
- Human-in-the-loop approval mechanisms.
- Transactional reliability and high-availability architecture.

The system operates as an intelligent incident commander, coordinating the entire incident lifecycle while ensuring that every decision remains explainable, verifiable, and constrained by predefined operational policies.

**Coverage:** Part I (R1–R6, Scenarios A–H) and Part II (R7–R17, Scenarios I–R and 10 variants).

---

## 🎯 Core Objectives

1. **Intelligent Incident Detection:** Identify service degradation, abnormal traffic patterns, and reliability violations using operational telemetry.
2. **Evidence-Based Root Cause Analysis:** Correlate metrics, logs, traces, and deployment changes to identify likely failure mechanisms.
3. **Bounded Agentic Decision-Making:** Use AI reasoning to propose remediation plans within strict operational boundaries.
4. **Safe Automated Remediation:** Execute authorized recovery actions with approval requirements and duplicate-action protection.
5. **Continuous Verification:** Evaluate post-remediation telemetry to determine whether an incident has actually recovered.
6. **Operational Resilience:** Maintain incident continuity through persistent storage, transactional execution, and high-availability API instances.

---

## ✨ Key Features

| Feature | Description |
|---|---|
| Agentic AI Incident Commander | Coordinates incident investigation and response |
| Live SLO Recomputation | Recalculates service reliability without re-ingesting telemetry |
| Distributed Observability | Integrates Prometheus, Loki, and Tempo |
| Root Cause Attribution | Connects telemetry evidence with likely failure mechanisms |
| Multi-Agent Reasoning Adapters | Supports Rules, LLM, and Fault adapters |
| Five-Layer AI Guardrails | Blocks unsafe, unauthorized, and ungrounded AI operations |
| Human-in-the-Loop | Requires human approval for restricted actions |
| Idempotent Execution | Prevents duplicate write operations |
| Transactional Outbox & Saga | Provides reliable action dispatch and state transitions |
| High Availability | Supports multiple API instances behind Nginx |
| Degraded Mode | Maintains testability when external telemetry services are unavailable |
| Scenario-Based Testing | Supports incident simulation and adversarial testing |

---

## 🔄 1. Operational Workflow

CHA-BAGAN OPS AI follows an eight-stage closed-loop incident management lifecycle.

```mermaid
flowchart TD
    A["Collect Telemetry"] --> B["Observe Service Health"]
    B --> C["Correlate Signals"]
    C --> D["Attribute Root Cause"]
    D --> E["Decide Remediation"]
    E --> F["Remediate Incident"]
    F --> G["Verify Recovery"]
    G --> H["Learn & Audit"]
    H --> B

    E --> I{"Approval Required?"}
    I -->|Yes| J["Human Approval"]
    J --> F
    I -->|No| F
```

### Understanding the Eight Stages

**1. Collect – Data Acquisition**

Collects operational signals from the service mesh, scenario fixtures, and OpenTelemetry Protocol (OTLP) sources.

**2. Observe – Service Health Monitoring**

Evaluates Service Level Indicators (SLIs) against predefined Service Level Objectives (SLOs), applying exclusion rules to avoid misleading measurements.

**3. Correlate – Evidence Correlation**

Connects related metrics, distributed traces, and log events into a unified incident context using verifiable evidence IDs.

**4. Attribute – Root Cause Analysis**

Identifies probable failure mechanisms, recent human changes, and service-mesh regressions based on stored observations and trace evidence.

**5. Decide – Intelligent Decision-Making**

Generates bounded remediation plans through the active reasoning adapter, considering autonomy levels, tool permissions, and resource budgets.

**6. Remediate – Controlled Recovery**

Executes permitted recovery actions using idempotency keys, transactional outbox events, Saga state management, and human approval gates.

**7. Verify – Recovery Validation**

Re-evaluates service telemetry and error-budget burn rates to confirm whether the incident is stabilizing.

**8. Learn – Audit & Operational Learning**

Records incident outcomes, guardrail rejections, and operational telemetry to support auditability and repeatable scenario verification.

---

## 🏗️ 2. System Architecture

The platform combines an API layer, persistent incident management, telemetry integrations, and bounded AI reasoning.

```mermaid
flowchart TB
    U["SRE / Operator / Admin / Viewer"] --> UI["Operator Dashboard"]
    UI --> API["FastAPI Application"]

    API --> OBS["Observability Layer"]
    API --> AI["Bounded AI Reasoning Engine"]
    API --> DB["SQLAlchemy Persistence"]

    OBS --> P["Prometheus - Metrics"]
    OBS --> L["Loki - Logs"]
    OBS --> T["Tempo - Distributed Traces"]

    AI --> R["Rules Adapter"]
    AI --> M["Local LLM - Ollama"]
    AI --> F["Fault Adapter"]

    AI --> G["Five-Layer Guardrails"]
    G --> S["Safety & Policy Validation"]
    S --> O["Transactional Outbox"]
    O --> SG["Saga State Machine"]

    DB --> I["Incidents & Observations"]
    DB --> K["Idempotency Keys"]
    DB --> E["Outbox Events"]
```

### Major Architectural Components

| Component | Responsibility |
|---|---|
| FastAPI | Exposes REST APIs and serves the operator interface |
| SQLAlchemy | Manages persistent incident and execution records |
| SQLite | Local persistent database used by the demo setup |
| Prometheus | Collects and queries metrics |
| Loki | Stores and queries logs |
| Tempo | Stores and queries distributed traces |
| Ollama | Provides local open-weight LLM inference |
| Nginx | Distributes incoming traffic across API instances |
| Saga State Machine | Coordinates remediation execution stages |
| Transactional Outbox | Reliably records action dispatch events |

---

## 🧠 3. AI Reasoning Architecture

CHA-BAGAN OPS AI uses three pluggable reasoning adapters behind the `app/ports/reasoning.py` interface.

**Important:** The project does not train a custom machine learning model. It uses deterministic engineering controls around configurable AI reasoning adapters.

### A. LLM Adapter

Uses a local open-weight language model through Ollama.

- Analyzes incident context.
- Generates structured remediation proposals.
- Operates behind a circuit breaker.
- Automatically falls back to the Rules Adapter when Ollama becomes unavailable.
- Marks the system as operating in `degraded_mode` when fallback occurs.

### B. Rules Adapter

A deterministic, mechanism-based reasoning engine.

- Uses stored telemetry and verified evidence.
- Produces explainable conclusions.
- Avoids unsupported root-cause claims.
- Provides a reliable fallback when LLM inference is unavailable.

### C. Fault Adapter

An adversarial testing adapter used to validate AI safety.

- Replays malformed and adversarial model outputs.
- Tests unsafe or ungrounded reasoning.
- Validates deterministic rejection of policy violations.
- Supports Scenario R through `fixtures/agentic/llm-faults.json`.

---

## 🛡️ 4. Five Code-Enforced AI Guardrail Layers

Unrestricted autonomous AI can introduce serious operational risks. CHA-BAGAN OPS AI addresses this problem through five independent safety layers implemented in `app/domain/guardrails.py`.

| Guardrail | Purpose |
|---|---|
| Input Guardrail | Detects prompt-injection attempts in logs and commit messages |
| Tool Guardrail | Blocks unauthorized tools and validates idempotency requirements |
| Output Guardrail | Enforces structured JSON and verifies evidence IDs |
| Policy Guardrail | Prevents unauthorized autonomy escalation and approval bypasses |
| Budget Guardrail | Limits reasoning steps, tool calls, tokens, and repetitive plans |

### Autonomy Levels

The platform defines four autonomy levels:

- **L0:** Lowest autonomy level.
- **L1:** Restricted autonomy.
- **L2:** Higher bounded autonomy.
- **L3:** Highest autonomy level, subject to platform restrictions.

The safety chain prevents unauthorized escalation to L3.

Additional controls include:

- Global `kill_switch`.
- Explicit tool allowlists.
- Maximum 12 agent reasoning steps per incident.
- Maximum 2 identical remediation plans.
- Configurable tool-call and token budgets.
- Human approval timeouts.

These controls ensure that AI-generated decisions cannot independently override operational safety policies.

---

## 📊 5. Service Level Objectives & Reliability Engineering

SLO management is a core capability of the incident commander.

### Default SLO Configuration

The default service objective is:

**99.9% availability / success rate (`0.999`).**

The platform evaluates service indicators and error-budget consumption through a four-tier burn-rate ladder.

### SLO Exclusion Rules

The following events are excluded from relevant SLO calculations:

- `canary-route`
- `mesh-local-rate-limit`
- `retried-attempt`

These exclusions help prevent expected or non-actionable mesh behavior from distorting reliability measurements.

### Live SLO Recomputation – R1

The platform supports zero-reingest live SLO recomputation.

Operators can change the SLO objective through:

1. Operator Dashboard.
2. REST API.

Example:

```http
POST /incidents/{id}/recompute?objective=0.99
```

The platform recalculates:

- Observed SLI.
- Current burn rate.
- Total error budget consumed.
- Four-tier burn-rate status.

Because raw observations are persisted, recomputation does not require telemetry re-ingestion.

---

## 🔭 6. Distributed Observability & Fault Injection

The project integrates a free, local Docker-based observability stack.

| Technology | Function |
|---|---|
| Prometheus | Metrics collection and querying |
| Loki | Centralized log management |
| Tempo | Distributed trace storage and querying |
| OTLP | Standard telemetry ingestion protocol |

### Starting the Telemetry Stack

```powershell
docker compose -f stack/docker-compose.yml up -d
```

### Replaying OTLP Telemetry

Example for Scenario I:

```powershell
python tools/replay_otlp.py I --shift-to-now
```

### Fault Injection Drills

**Split Tail Sampler Drill**

```powershell
docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d

python tools/replay_otlp.py --variant http2 --shift-to-now --split
```

**Collector Outage Drill**

```powershell
bash stack/faults/collector_outage.sh 90
```

The platform also supports labelled degraded mode when the Docker observability stack is unavailable.

---

## ⚡ 7. High Availability & Failover – R17

CHA-BAGAN OPS AI supports a high-availability topology with two stateless API instances sharing one persistent database behind an Nginx reverse proxy.

### Architecture

```mermaid
flowchart TD
    C["Incoming Requests"] --> N["Nginx Load Balancer :8080"]
    N --> A["API Instance 1 :8001"]
    N --> B["API Instance 2 :8002"]
    A --> D[("Shared Database")]
    B --> D
```

### Start API Instance 1

```powershell
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001
```

### Start API Instance 2

```powershell
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002
```

### Start Nginx Load Balancer

```powershell
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
```

### Reliability Mechanisms

- Stateless API instances.
- Shared persistent database.
- Persistent idempotency keys.
- Transactional outbox events.
- Health and readiness endpoints.
- Nginx-based traffic distribution.

If one API instance terminates during an incident, the surviving instance can continue processing from shared persisted state without duplicating protected write actions.

---

## 👥 8. Role-Based Access Control

The platform supports multiple operational roles.

| Role | Access |
|---|---|
| `sre` | Permitted operational actions |
| `incident_commander` | Incident coordination and permitted actions |
| `admin` | Administrative and permitted actions |
| `operator` | Operational access and permitted actions |
| `viewer` | Read-only access |

### Authorization Demonstration

The `viewer` role can inspect incident information but cannot execute actions or request approvals.

Unauthorized operations return:

```http
403 FORBIDDEN
```

---

## 🧪 9. Scenario Coverage & Testing

The platform covers the hackathon's two major requirement groups.

| Requirement Group | Coverage |
|---|---|
| Part I | R1–R6, Scenarios A–H |
| Part II | R7–R17, Scenarios I–R and 10 variants |

### Scenario Ingestion

Part I:

```http
POST /scenarios/{A..H}/ingest?corrected=true
```

Part II advanced scenarios and variants:

```http
POST /advanced/{I..Q|variant}/ingest
```

Scenario R is additionally supported by the adversarial fault fixtures used by the Fault Adapter.

### Running the Verification Suite

**1. Run automated tests**

```powershell
pytest -v
```

**2. Validate scenario and agentic fixtures**

```powershell
python tools/check_fixtures.py
```

**3. Run end-to-end acceptance checks**

```powershell
python tests/check_cases.py
```

---

## 🛠️ 10. Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python 3.10+ |
| Backend Framework | FastAPI |
| API Server | Uvicorn |
| Data Validation | Pydantic |
| ORM / Persistence | SQLAlchemy |
| Local Database | SQLite |
| Configuration | YAML / PyYAML |
| HTTP Client | HTTPX |
| AI Inference | Ollama |
| AI Architecture | Rules, LLM, Fault Adapters |
| Observability | Prometheus, Loki, Tempo |
| Telemetry Protocol | OpenTelemetry Protocol (OTLP) |
| Containerization | Docker / Docker Compose |
| Load Balancing | Nginx |
| Testing | Pytest |

---

## 🚀 11. Installation & Quickstart

### Prerequisites

Make sure the following are installed:

- Python 3.10 or newer.
- Git.
- Docker Desktop (for observability and HA demonstrations).
- Ollama (optional, for local LLM inference).

### Step 1: Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

### Step 2: Create a Virtual Environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

Recommended:

```powershell
python -m pip install -e .
```

Alternatively:

```powershell
pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest
```

### Step 4: Configure Environment

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Configure `DATABASE_URL` or hosted LLM credentials if required.

**Security:** Never commit `.env` files, API keys, passwords, or other secrets to GitHub.

### Step 5: Start the Application

```powershell
uvicorn app.api.main:app --port 8002 --reload
```

### Step 6: Access the Platform

| Resource | URL |
|---|---|
| Operator Dashboard | http://127.0.0.1:8002/ |
| Alternative UI | http://127.0.0.1:8002/ui |
| Swagger API Documentation | http://127.0.0.1:8002/docs |

---

## 🧹 12. Resetting Demo Data

For a clean demonstration, stop the running Uvicorn instances and remove the local database:

```powershell
Remove-Item -Force cha_bagan.db
```

Restart the application to initialize a fresh local database.

This reset removes stored incidents, observations, idempotency keys, and outbox events.

---

## 🔐 13. Safety, Reliability & Engineering Principles

CHA-BAGAN OPS AI is built around the following engineering principles:

**1. Bounded Autonomy**

AI operates only within predefined autonomy levels, tool permissions, and execution budgets.

**2. Explainability**

Reasoning decisions are connected to stored telemetry and verifiable evidence IDs.

**3. Human Oversight**

Restricted operations are protected by approval requirements and policy enforcement.

**4. Idempotent Execution**

Repeated requests are protected through idempotency keys.

**5. Transactional Reliability**

The transactional outbox and Saga state machine coordinate reliable action execution.

**6. Graceful Degradation**

If the local LLM or telemetry services become unavailable, fallback mechanisms maintain testability.

**7. Auditability**

Incident outcomes and guardrail rejections are recorded for operational verification.

---

## ⚠️ 14. Known Limitations

The current implementation has the following limitations:

- **Simulated Cluster Mutations:** GitOps Pull Request creation and service-mesh mutations are simulated through the Saga state machine and transactional outbox. The platform does not directly modify a live Kubernetes or Argo CD cluster.
- **Telemetry Degraded Mode:** When the Docker observability stack is unavailable, live HTTP queries to Prometheus, Loki, and Tempo fall back to a clearly labelled degraded mode.
- **No Custom ML Training:** The system uses deterministic reasoning and pluggable LLM integration rather than training a custom machine learning model.

---

## 🏆 15. Hackathon Project Information

| Item | Details |
|---|---|
| Project | CHA-BAGAN OPS AI |
| Organization | AI Builders Hackathon 2026 |
| Event | Grand Finale |
| Problem Context | Kolapata Pay Ltd. |
| Project Domain | Agentic AI / DevOps / Site Reliability Engineering |
| Architecture | Bounded Agentic AI Incident Commander |
| Coverage | Part I and Part II |
| Core Focus | Intelligent Incident Management and Safe Remediation |

---

## 📚 16. Acknowledgement & Attribution

This project was developed for the **AI Builders Hackathon 2026 Grand Finale**.

The scenarios, fixtures, telemetry stack configurations, and acceptance definitions are derived from the official hackathon problem statement for **CHA-BAGAN OPS AI – Kolapata Pay Ltd.**

---

## 🌱 Final Thoughts

**CHA-BAGAN OPS AI is not just an AI-powered monitoring dashboard. It is a bounded, evidence-driven incident response system.**

By combining distributed observability, deterministic reliability engineering, pluggable AI reasoning, and code-enforced safety mechanisms, the platform demonstrates how Agentic AI can assist modern infrastructure teams without sacrificing operational control.

Our central philosophy:

> **Intelligence without control is a risk. Automation without verification is incomplete. CHA-BAGAN OPS AI brings intelligence, control, and verification together.**

---

<p align="center">
  **CHA-BAGAN OPS AI**
  <br/>
  *Observe Intelligently. Decide Safely. Recover Reliably.*
</p>
