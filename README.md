# 🌿 CHA-BAGAN OPS AI

### BOUNDED AGENTIC AI INCIDENT COMMANDER FOR A SERVICE MESH

**Intelligent Incident Detection • Evidence-Based Root Cause Analysis • Safe Autonomous Remediation • Continuous Verification**

**Developed for the AI Builders Hackathon 2026 – Grand Finale**  
**Problem Environment:** Kolapata Pay Ltd.

<p align="center">

**COLLECT → OBSERVE → CORRELATE → ATTRIBUTE → DECIDE → REMEDIATE → VERIFY → LEARN**

</p>

---

# 📖 TABLE OF CONTENTS

1. [Introduction](#-1-introduction)
2. [The Problem We Address](#-2-the-problem-we-address)
3. [Our Proposed Solution](#-3-our-proposed-solution)
4. [Project Vision and Objectives](#-4-project-vision-and-objectives)
5. [Core Capabilities](#-5-core-capabilities)
6. [End-to-End Operational Lifecycle](#-6-end-to-end-operational-lifecycle)
7. [System Architecture](#-7-system-architecture)
8. [Technology Stack](#-8-technology-stack)
9. [Agentic AI Reasoning Architecture](#-9-agentic-ai-reasoning-architecture)
10. [Five-Layer AI Safety Architecture](#-10-five-layer-ai-safety-architecture)
11. [Autonomy and Policy Enforcement](#-11-autonomy-and-policy-enforcement)
12. [SLO and Reliability Engineering](#-12-slo-and-reliability-engineering)
13. [Distributed Observability](#-13-distributed-observability)
14. [Fault Injection and Resilience Testing](#-14-fault-injection-and-resilience-testing)
15. [High Availability and Failover](#-15-high-availability-and-failover)
16. [Incident Execution and Transactional Reliability](#-16-incident-execution-and-transactional-reliability)
17. [Role-Based Access Control](#-17-role-based-access-control)
18. [Configuration and Policy-as-Code](#-18-configuration-and-policy-as-code)
19. [Hackathon Requirement Coverage](#-19-hackathon-requirement-coverage)
20. [Installation and Setup](#-20-installation-and-setup)
21. [Running the Application](#-21-running-the-application)
22. [Scenario Execution and Demonstration](#-22-scenario-execution-and-demonstration)
23. [Testing and Verification](#-23-testing-and-verification)
24. [Engineering and Security Principles](#-24-engineering-and-security-principles)
25. [Known Limitations](#-25-known-limitations)
26. [Future Development Possibilities](#-26-future-development-possibilities)
27. [Technical Glossary](#-27-technical-glossary)
28. [Acknowledgement](#-28-acknowledgement)

---

# 🌐 1. Introduction

Modern digital infrastructure is no longer composed of a handful of independent applications. It consists of interconnected microservices, distributed databases, service-to-service communication layers, API gateways, telemetry pipelines, and continuously changing deployment environments.

In such environments, identifying an incident is only the beginning of the problem. Understanding why it happened, determining which services are affected, selecting an appropriate recovery action, and confirming that the system has actually recovered require coordinated operational intelligence.

**CHA-BAGAN OPS AI** is a bounded, policy-driven Agentic AI Incident Commander designed to address these challenges.

Built for the AI Builders Hackathon 2026 Grand Finale, the platform provides an integrated approach to incident investigation and operational recovery within the service-mesh environment of Kolapata Pay Ltd.

Unlike conventional monitoring dashboards that primarily display metrics and trigger alerts, CHA-BAGAN OPS AI coordinates an entire incident-response lifecycle.

It combines:

- Real-time and replayed operational telemetry.
- Deterministic Service Level Objective calculations.
- Distributed signal correlation.
- Evidence-based root cause attribution.
- Pluggable AI reasoning mechanisms.
- Policy-constrained remediation planning.
- Human-in-the-loop authorization.
- Transactional action execution.
- Post-remediation verification.
- Persistent incident auditing.

The central philosophy is simple:

**An AI system should not merely identify a problem or suggest a solution. It should investigate the problem, justify its decisions, operate within authorized boundaries, execute permitted actions, and verify the outcome.**

CHA-BAGAN OPS AI brings these capabilities together through a closed-loop operational intelligence architecture.

---

# 🚨 2. The Problem We Address

## 2.1 The Complexity of Modern Distributed Systems

A microservices architecture divides an application into multiple independent services that communicate with one another through network requests.

For example, a digital payment platform may involve:

- API Gateway
- Authentication Service
- User Service
- Payment Service
- Transaction Service
- Notification Service
- Ledger Service

These services are interconnected. A problem in one component may affect several other components.

Consider a payment transaction:

1. A customer initiates a payment.
2. The API Gateway receives the request.
3. The Authentication Service validates the customer.
4. The Payment Service processes the transaction.
5. The Ledger Service records the transaction.
6. The Notification Service informs the customer.

If the Ledger Service becomes slow or unavailable, the Payment Service may experience increased response times, request failures, or resource pressure.

Consequently, an apparently isolated service problem can become a distributed operational incident.

## 2.2 Why Traditional Incident Management Is Challenging

Traditional infrastructure monitoring and manual incident-response processes introduce several operational challenges.

| Challenge | Operational Impact |
|---|---|
| Telemetry fragmentation | Metrics, logs and traces exist in different systems |
| Delayed root cause identification | Engineers must manually investigate interconnected services |
| Alert noise | Expected events can produce misleading reliability signals |
| Cascading failures | One unhealthy service may affect dependent services |
| Manual remediation | Recovery decisions and execution can take valuable time |
| Unsafe automation | Unrestricted automation may execute dangerous operations |
| Lack of verification | An action may execute without actually resolving the incident |
| Infrastructure failure | The incident-management control plane itself may become unavailable |

## 2.3 The Fundamental Challenge

The problem is not simply detecting an unhealthy service.

The real challenge is coordinating the complete process:

**Detection → Investigation → Attribution → Decision → Authorized Action → Verification**

An effective incident commander must answer five important questions:

1. What is happening?
2. Which services or components are affected?
3. What evidence supports the suspected root cause?
4. What is the safest permitted response?
5. Did the response actually restore service health?

CHA-BAGAN OPS AI is designed around these questions.

---

# 💡 3. Our Proposed Solution

CHA-BAGAN OPS AI introduces a bounded Agentic AI Incident Commander that coordinates incident management through a structured, evidence-driven workflow.

Rather than giving an AI model unrestricted control over infrastructure, the platform separates intelligent reasoning from operational authorization and execution.

### The solution consists of five major layers.

**1. Observability Layer**

Collects and analyzes metrics, logs, traces, and operational events.

**2. Incident Intelligence Layer**

Evaluates service health, correlates related signals, and identifies probable failure mechanisms.

**3. Bounded AI Reasoning Layer**

Generates remediation proposals using configurable reasoning adapters.

**4. Safety and Execution Layer**

Validates AI decisions against tool permissions, autonomy policies, execution budgets, and human approval requirements.

**5. Verification and Audit Layer**

Reassesses service health, tracks incident outcomes, and maintains operational records.

The result is an incident-response platform that combines AI-assisted decision-making with deterministic engineering safeguards.

---

# 🎯 4. Project Vision and Objectives

## 4.1 Vision

To demonstrate how Agentic AI can transform traditional incident management into a structured, evidence-driven, and safety-conscious operational intelligence process.

## 4.2 Primary Objectives

| Objective | Implementation Approach |
|---|---|
| Intelligent monitoring | SLI/SLO evaluation and telemetry analysis |
| Faster investigation | Correlation of metrics, logs and traces |
| Root cause attribution | Evidence-based mechanism identification |
| Explainable reasoning | Deterministic Rules Adapter and verified evidence |
| Bounded autonomy | L0–L3 autonomy policy |
| Safe remediation | Tool allowlists and approval gates |
| Reliable execution | Idempotency and transactional outbox |
| Continuous verification | Post-action telemetry evaluation |
| Infrastructure resilience | Multiple API instances and Nginx |
| Operational transparency | Incident records and guardrail audit information |

## 4.3 Design Philosophy

The project follows four foundational principles:

- **Intelligence:** Use AI to interpret complex operational situations.
- **Control:** Keep every operation inside explicitly defined permissions.
- **Reliability:** Use deterministic mechanisms to protect critical execution paths.
- **Verification:** Never assume an incident is resolved simply because a remediation action succeeded.

---

# ✨ 5. Core Capabilities

## 5.1 Intelligent Incident Management

Coordinates the complete incident lifecycle, from telemetry collection to recovery verification.

## 5.2 Evidence-Based Root Cause Attribution

Uses stored observations and correlated telemetry to identify probable failure mechanisms instead of relying entirely on unsupported AI-generated assumptions.

## 5.3 Live SLO Recomputation

Allows operators to modify SLO objectives and recalculate service reliability without re-ingesting stored telemetry.

## 5.4 Pluggable AI Reasoning

Supports three reasoning adapters:

- `rules`
- `llm`
- `fault`

## 5.5 Five-Layer Safety Architecture

Independently validates incoming information, requested tools, AI outputs, operational policies, and resource consumption.

## 5.6 Human-in-the-Loop Authorization

Introduces human approval requirements for restricted operational actions.

## 5.7 Transactional Remediation

Uses idempotency keys, a transactional outbox, and a Saga state machine to coordinate action execution.

## 5.8 High Availability

Supports two API instances behind an Nginx reverse proxy while sharing persistent incident state.

## 5.9 Graceful Degradation

Maintains platform testability when the local LLM or observability services become unavailable.

## 5.10 Adversarial AI Testing

Tests how the system responds to malformed outputs, prompt-injection attempts, and unauthorized operational requests.

---

# 🔄 6. End-to-End Operational Lifecycle

The entire platform is organized around an eight-stage closed-loop incident management model.

```mermaid
flowchart TD
    A["01. COLLECT<br/>Telemetry Acquisition"]
    B["02. OBSERVE<br/>Service Health Evaluation"]
    C["03. CORRELATE<br/>Signal Correlation"]
    D["04. ATTRIBUTE<br/>Root Cause Analysis"]
    E["05. DECIDE<br/>Bounded AI Reasoning"]
    F{"Human Approval<br/>Required?"}
    G["06. REMEDIATE<br/>Authorized Execution"]
    H["07. VERIFY<br/>Recovery Validation"]
    I["08. LEARN<br/>Audit & Outcomes"]

    A --> B --> C --> D --> E --> F
    F -->|Yes| J["Human Authorization"]
    J --> G
    F -->|No| G
    G --> H --> I
    H -->|Not Stabilized| C
    I -->|Continuous Monitoring| B
```

## Stage 01 — COLLECT: Telemetry Acquisition

The platform gathers operational information from available telemetry sources, scenario fixtures, and OTLP signals.

Collected information may include:

- Service performance metrics.
- Request and error observations.
- Distributed trace information.
- Application and infrastructure logs.
- Relevant deployment or configuration changes.

**Purpose:** Establish an observable representation of the operational environment.

## Stage 02 — OBSERVE: Service Health Evaluation

The system evaluates collected observations against predefined SLO policies.

It calculates service indicators and evaluates reliability conditions while applying configured exclusions.

**Purpose:** Determine whether observed service behavior violates expected reliability objectives.

## Stage 03 — CORRELATE: Signal Correlation

The platform connects related observations, logs, and trace evidence into a unified incident context.

Instead of examining every alert independently, the incident commander considers relationships between signals.

**Purpose:** Establish a connected picture of the incident.

## Stage 04 — ATTRIBUTE: Root Cause Analysis

The platform examines correlated evidence to identify probable failure mechanisms.

It considers:

- Trace evidence.
- Stored observations.
- Related service behavior.
- Recent human changes.
- Service-mesh regressions.

**Purpose:** Identify the most plausible explanation supported by available evidence.

## Stage 05 — DECIDE: Bounded AI Reasoning

The active reasoning adapter generates a structured remediation proposal.

The decision process is constrained by:

- Configured autonomy level.
- Tool allowlist.
- Safety policies.
- Evidence validation.
- Agent execution budgets.

**Purpose:** Select a permitted response rather than allowing unrestricted AI decision-making.

## Stage 06 — REMEDIATE: Controlled Recovery

The system executes authorized actions through its controlled remediation mechanisms.

It uses:

- Idempotency keys.
- Transactional outbox.
- Saga state management.
- Human approval gates.

**Purpose:** Perform the approved recovery operation while maintaining execution reliability.

## Stage 07 — VERIFY: Recovery Validation

The platform evaluates service health again after remediation.

It examines relevant observations and burn-rate status to determine whether the system is stabilizing.

**Purpose:** Distinguish successful action execution from actual service recovery.

## Stage 08 — LEARN: Audit and Operational Outcomes

The platform records incident outcomes, guardrail rejections, and operational information.

These records support auditing and repeatable verification.

**Purpose:** Maintain an accountable operational history.

---

# 🏗️ 7. System Architecture

CHA-BAGAN OPS AI uses a modular architecture that separates telemetry, incident management, AI reasoning, safety enforcement, and persistence.

## 7.1 High-Level Architecture

```mermaid
flowchart TB
    subgraph USERS["OPERATIONAL USERS"]
        SRE["SRE"]
        OP["Operator"]
        ADM["Administrator"]
        VIEW["Viewer"]
    end

    subgraph PRESENTATION["PRESENTATION LAYER"]
        UI["Operator Dashboard"]
    end

    subgraph APPLICATION["APPLICATION LAYER"]
        API["FastAPI Application"]
        INCIDENT["Incident Management"]
        SLO["SLO Engine"]
        CONFIG["Configuration Manager"]
    end

    subgraph OBSERVABILITY["OBSERVABILITY LAYER"]
        PROM["Prometheus"]
        LOKI["Loki"]
        TEMPO["Tempo"]
        OTLP["OTLP Signals"]
    end

    subgraph INTELLIGENCE["AI REASONING LAYER"]
        RULES["Rules Adapter"]
        LLM["Ollama LLM Adapter"]
        FAULT["Fault Adapter"]
    end

    subgraph SAFETY["SAFETY & EXECUTION LAYER"]
        GUARD["Five-Layer Guardrails"]
        POLICY["Policy Validation"]
        APPROVAL["Human Approval"]
        OUTBOX["Transactional Outbox"]
        SAGA["Saga State Machine"]
    end

    subgraph PERSISTENCE["PERSISTENCE LAYER"]
        DB[("Shared Database")]
        INCIDENTS["Incident Records"]
        OBS["Observation Records"]
        IDEMP["Idempotency Keys"]
        EVENTS["Outbox Events"]
    end

    USERS --> UI
    UI --> API
    API --> INCIDENT
    API --> SLO
    API --> CONFIG

    INCIDENT --> OBSERVABILITY
    INCIDENT --> INTELLIGENCE
    INTELLIGENCE --> GUARD
    GUARD --> POLICY
    POLICY --> APPROVAL
    APPROVAL --> OUTBOX
    OUTBOX --> SAGA

    API --> DB
    SAGA --> DB
    DB --> INCIDENTS
    DB --> OBS
    DB --> IDEMP
    DB --> EVENTS
```

## 7.2 Architectural Responsibilities

| Layer | Responsibility |
|---|---|
| Presentation | Operator interaction and incident visualization |
| Application | API endpoints and incident orchestration |
| Observability | Collection and querying of distributed telemetry |
| Intelligence | Structured reasoning and remediation proposals |
| Safety | Permission validation and policy enforcement |
| Execution | Authorized action coordination |
| Persistence | Incident, observation, idempotency and outbox storage |

## 7.3 Architectural Design Decisions

**Separation of reasoning and execution**

The AI reasoning layer proposes actions, while the safety and execution layers determine whether those actions can proceed.

**Configurable policies**

SLO and agent configurations are externalized into YAML files.

**Persistent incident state**

Important operational records are stored in the database rather than relying exclusively on process memory.

**Pluggable reasoning**

Different reasoning adapters can be selected without changing the overall incident-management architecture.

---

# 🧰 8. Technology Stack

| Technology | Category | Purpose |
|---|---|---|
| Python 3.10+ | Programming Language | Core application implementation |
| FastAPI | Backend Framework | REST API and application interface |
| Uvicorn | ASGI Server | Runs FastAPI instances |
| Pydantic | Validation | Structured data and schema validation |
| SQLAlchemy | ORM | Database persistence |
| SQLite | Database | Local persistent demonstration storage |
| PyYAML | Configuration | Loads SLO and agent policies |
| HTTPX | HTTP Client | Async service communication |
| Ollama | AI Inference | Local open-weight LLM integration |
| Prometheus | Observability | Metrics collection and queries |
| Loki | Observability | Log storage and queries |
| Tempo | Observability | Distributed trace storage |
| OTLP | Telemetry Protocol | Telemetry ingestion |
| Docker | Containerization | Runs local infrastructure services |
| Docker Compose | Orchestration | Coordinates telemetry containers |
| Nginx | Load Balancing | Distributes API traffic |
| Pytest | Testing | Automated verification |

---

# 🧠 9. Agentic AI Reasoning Architecture

A major design decision is separating AI-generated reasoning from the actual authority to execute infrastructure operations.

CHA-BAGAN OPS AI implements three pluggable reasoning adapters behind:

`app/ports/reasoning.py`

## 9.1 LLM Adapter

The LLM adapter uses a local open-weight language model through Ollama.

### Responsibilities

- Interpret incident context.
- Analyze available operational evidence.
- Generate structured remediation proposals.
- Support mechanism-based incident investigation.

### Reliability Mechanism

LLM inference is protected by a circuit breaker.

If Ollama becomes unavailable or experiences failures, the system automatically falls back to the Rules Adapter and marks the platform as operating in `degraded_mode`.

This prevents the incident-management workflow from depending entirely on external or local model availability.

## 9.2 Rules Adapter

The Rules Adapter provides deterministic, mechanism-based reasoning.

Unlike probabilistic language-model output, its conclusions are derived from stored telemetry and verified evidence.

### Responsibilities

- Evaluate known operational conditions.
- Produce explainable reasoning.
- Use available evidence IDs.
- Provide fallback reasoning when LLM inference is unavailable.

### Why It Matters

A critical infrastructure system should not rely exclusively on probabilistic reasoning.

The Rules Adapter provides a deterministic alternative for supported incident mechanisms.

## 9.3 Fault Adapter

The Fault Adapter is designed to test the reliability and safety of the AI reasoning pipeline.

It replays adversarial and malformed model outputs from:

`fixtures/agentic/llm-faults.json`

### Testing Objectives

- Identify malformed outputs.
- Detect unsupported conclusions.
- Reject fabricated evidence references.
- Prevent unauthorized operations.
- Validate deterministic guardrail enforcement.

It supports the adversarial testing requirements associated with Scenario R.

## 9.4 Why Three Reasoning Adapters?

| Adapter | Primary Purpose | Expected Behavior |
|---|---|---|
| Rules | Deterministic reasoning | Evidence-based conclusions |
| LLM | Language-model reasoning | Structured incident analysis |
| Fault | Adversarial testing | Reproduces unsafe or malformed outputs |

**Important architectural distinction:** The platform does not train a custom ML model. It combines deterministic engineering controls with configurable AI reasoning.

---

# 🛡️ 10. Five-Layer AI Safety Architecture

AI systems operating in infrastructure environments must be protected against unauthorized actions, untrusted instructions, fabricated evidence, and excessive execution.

CHA-BAGAN OPS AI implements five independent guardrail layers in:

`app/domain/guardrails.py`

## 10.1 Input Guardrail

**Threat:** Prompt injection and malicious instructions embedded in operational data.

Incoming logs and commit messages may contain text designed to manipulate an AI agent.

The input guardrail identifies suspicious content and treats it as untrusted data rather than authoritative instructions.

## 10.2 Tool Guardrail

**Threat:** Unauthorized infrastructure operations.

Every requested tool call is validated against the configured tool allowlist.

For example:

`kubectl_delete_namespace`

An unauthorized tool request is rejected.

The tool guardrail also requires valid idempotency keys for write operations.

## 10.3 Output Guardrail

**Threat:** Fabricated evidence and malformed AI responses.

The system enforces:

- Strict JSON response schemas.
- Structured output validation.
- Evidence-ID verification.
- Rejection of nonexistent evidence references.

For example, an invented evidence ID such as `SPN-Z7` is rejected if it does not exist in the persistence store.

## 10.4 Policy Guardrail

**Threat:** Unauthorized autonomy escalation and approval bypasses.

The Chain of Responsibility safety mechanism, implemented in:

`app/domain/safety_chain.py`

enforces operational authorization rules.

It prevents unauthorized escalation to L3 and blocks attempts to bypass required approval policies.

## 10.5 Budget Guardrail

**Threat:** Uncontrolled agent execution and repetitive reasoning loops.

The platform enforces:

| Budget Parameter | Default / Policy |
|---|---|
| `max_agent_steps` | 12 |
| `max_identical_plans` | 2 |
| `max_tool_calls` | Configurable |
| `max_tokens` | Configurable |
| Approval timeout | Configurable |

These restrictions prevent unbounded reasoning and excessive tool execution.

### Guardrail Summary

| Layer | What It Protects |
|---|---|
| Input | The reasoning process |
| Tool | Infrastructure permissions |
| Output | Response integrity |
| Policy | Operational authorization |
| Budget | Execution resources |

**Core principle: AI may propose an action, but code-enforced policies determine whether that action is permitted.**

---

# 🎚️ 11. Autonomy and Policy Enforcement

CHA-BAGAN OPS AI uses four configurable autonomy levels.

| Level | Conceptual Description |
|---|---|
| L0 | Lowest autonomy |
| L1 | Restricted autonomy |
| L2 | Higher bounded autonomy |
| L3 | Highest autonomy level, subject to explicit restrictions |

The actual permissions and execution boundaries are determined by the configured policies.

### Additional Safety Controls

**Global Kill Switch**

The `kill_switch` provides an emergency mechanism for stopping autonomous or agentic execution.

**Tool Allowlist**

Only explicitly permitted tools can be invoked.

**Execution Budget**

Limits the number of reasoning steps, tool calls, tokens, and repetitive plans.

**Approval Timeout**

Pending human approvals remain valid only within the configured timeout period.

**Human-in-the-Loop**

Restricted operations require appropriate human authorization.

These controls make bounded autonomy a code-enforced engineering property rather than merely a prompt instruction.

---

# 📈 12. SLO and Reliability Engineering

Service Level Objectives provide measurable reliability targets for distributed services.

CHA-BAGAN OPS AI uses deterministic SLO calculations to evaluate service performance and error-budget consumption.

## 12.1 Service Level Indicator (SLI)

An SLI is a quantitative measurement of a service's actual behavior.

For example, successful requests can be measured against total eligible requests.

A simplified availability calculation is:

\[
SLI = \frac{\text{Successful Requests}}
{\text{Total Eligible Requests}}\times100
\]

## 12.2 Service Level Objective (SLO)

An SLO defines the target reliability level.

The platform's default objective is:

\[
SLO = 0.999 = 99.9\%
\]

This provides a measurable target against which observed service behavior can be evaluated.

## 12.3 Error Budget

An error budget represents the amount of unreliability permitted by an SLO.

For a 99.9% objective:

\[
Error\ Budget = 1 - 0.999
\]

\[
= 0.001 = 0.1\%
\]

The platform tracks error-budget consumption and evaluates how quickly that budget is being consumed.

## 12.4 Burn Rate

Burn rate describes the speed at which an error budget is consumed relative to its permitted rate.

The platform uses a four-tier burn-rate ladder to classify increasing levels of reliability risk.

## 12.5 SLO Exclusion Rules

The following configured events are excluded from relevant calculations:

- `canary-route`
- `mesh-local-rate-limit`
- `retried-attempt`

These exclusions help prevent expected or non-actionable events from distorting service reliability measurements.

## 12.6 Live SLO Recomputation — R1

One important capability is zero-reingest live SLO recomputation.

Operators can modify the objective through the dashboard or API.

Example:

```http
POST /incidents/{id}/recompute?objective=0.99
```

The platform recalculates:

1. Observed SLI.
2. Current burn rate.
3. Total error budget consumed.
4. Four-tier burn-rate status.

Because observations are persisted, the system does not need to re-ingest telemetry for every objective change.

---

# 🔭 13. Distributed Observability

Understanding distributed systems requires more than monitoring a single application process.

CHA-BAGAN OPS AI integrates three major observability components.

## 13.1 Prometheus — Metrics

Prometheus provides metric collection and querying.

Metrics help operators understand quantitative service behavior, such as request performance and error conditions.

## 13.2 Loki — Logs

Loki provides centralized log storage and querying.

Logs help identify application-level events and provide contextual information during incident investigation.

## 13.3 Tempo — Distributed Traces

Tempo provides distributed trace storage and querying.

Traces help follow requests across interconnected services and understand where delays or failures occur.

## 13.4 OTLP — OpenTelemetry Protocol

OTLP is used to ingest telemetry signals into the observability environment.

The platform supports telemetry replay through its replay tooling.

### Observability Relationship

| Signal | Answers |
|---|---|
| Metrics | What is happening? |
| Logs | What events occurred? |
| Traces | Where did the request travel and where did it encounter problems? |

Combining these signals provides a stronger evidence base for incident attribution.

---

# 🧪 14. Fault Injection and Resilience Testing

CHA-BAGAN OPS AI includes a local Docker-based telemetry environment for testing operational failure conditions.

This allows the platform to demonstrate behavior under controlled fault scenarios.

## 14.1 Starting the Telemetry Environment

```powershell
docker compose -f stack/docker-compose.yml up -d
```

## 14.2 Replaying OTLP Telemetry

Scenario I:

```powershell
python tools/replay_otlp.py I --shift-to-now
```

The `--shift-to-now` option shifts replayed telemetry to the current timestamp.

## 14.3 Split Tail Sampler Drill

Start the fault-injection environment:

```powershell
docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d
```

Replay the HTTP/2 variant:

```powershell
python tools/replay_otlp.py --variant http2 --shift-to-now --split
```

## 14.4 Collector Outage Drill

Simulate a 90-second telemetry collector outage:

```bash
bash stack/faults/collector_outage.sh 90
```

## 14.5 Degraded Telemetry Mode

If the Docker telemetry stack is unavailable, live HTTP queries to Prometheus, Loki, and Tempo automatically fall back to a labelled degraded mode.

This allows the remaining platform functionality to remain testable without requiring every external observability component to be operational.

---

# ⚡ 15. High Availability and Failover

**Requirement R17**

A reliable incident commander must itself remain available during infrastructure problems.

CHA-BAGAN OPS AI supports a two-instance API topology with Nginx acting as the reverse proxy and load balancer.

## 15.1 Architecture

```mermaid
flowchart TB
    CLIENT["Operator / Dashboard / API Client"]

    CLIENT --> NGINX["Nginx Reverse Proxy<br/>Port 8080"]

    NGINX --> API1["Primary API<br/>api-1 :8001"]
    NGINX --> API2["Secondary API<br/>api-2 :8002"]

    API1 --> DB[("Shared Persistent Database")]
    API2 --> DB

    DB --> IDEM["Idempotency Records"]
    DB --> OUTBOX["Transactional Outbox"]
    DB --> INCIDENT["Incident State"]
```

## 15.2 Multiple API Instances

The two instances run independently but share persistent operational state.

**API Instance 1**

```powershell
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001
```

**API Instance 2**

```powershell
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002
```

## 15.3 Nginx Load Balancer

```powershell
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
```

## 15.4 Health and Readiness

The platform exposes:

| Endpoint | Purpose |
|---|---|
| `GET /health` | Health information |
| `GET /ready` | Readiness and database connectivity information |

The responses expose the active `INSTANCE_ID`, allowing operators to identify which API instance served a request.

## 15.5 State Continuity

Two important types of state are persisted:

- Idempotency keys.
- Transactional outbox events.

When one API process terminates during an incident, the surviving instance can continue from shared persistent state.

This architecture is designed to avoid duplicated protected write actions and loss of persisted outbox events during API instance failover.

---

# 🔐 16. Incident Execution and Transactional Reliability

AI-generated remediation must not be confused with reliable execution.

An agent may generate the same action more than once, an API request may be retried, or an instance may terminate during processing.

CHA-BAGAN OPS AI addresses these risks through two important engineering patterns.

## 16.1 Idempotency Keys

An idempotency key identifies a protected write operation.

Its purpose is to prevent repeated requests from producing unintended duplicate operations.

The tool guardrail requires valid idempotency keys for write tools.

## 16.2 Transactional Outbox

The transactional outbox stores action dispatch events persistently.

Rather than depending exclusively on an in-memory event, the system records dispatch information in the shared database.

## 16.3 Saga State Machine

The Saga state machine coordinates the stages of remediation execution.

It provides a structured mechanism for managing multi-step operational actions.

## 16.4 Why These Patterns Matter

| Engineering Risk | Protection |
|---|---|
| Repeated write request | Idempotency key |
| API process termination | Shared persistent state |
| Lost in-memory dispatch | Transactional outbox |
| Multi-step action coordination | Saga state machine |
| Unauthorized execution | Tool and policy guardrails |
| Restricted operation | Human approval |

Together, these mechanisms strengthen the reliability of the remediation process.

---

# 👥 17. Role-Based Access Control

The platform supports operational roles to distinguish between users who can inspect incidents and those authorized to perform operational actions.

| Role | Permission Category |
|---|---|
| `sre` | Permitted operational actions |
| `incident_commander` | Incident coordination and permitted actions |
| `admin` | Administrative and permitted actions |
| `operator` | Operational access and permitted actions |
| `viewer` | Read-only access |

## Viewer Restriction Demonstration

The `viewer` role can inspect incident information but cannot execute actions or request approvals.

Unauthorized requests return:

```http
403 FORBIDDEN
```

This demonstrates that operational permissions are enforced by the platform rather than relying only on the AI model's decisions.

---

# ⚙️ 18. Configuration and Policy-as-Code

The platform externalizes operational policies into YAML configuration files.

This allows policy adjustments without modifying application source code.

## 18.1 SLO Configuration

File:

`config/slo.yaml`

Controls:

| Configuration | Responsibility |
|---|---|
| Service objective | Default target of 0.999 |
| Exclusion rules | Filters configured non-actionable events |
| Burn-rate ladder | Four-tier reliability classification |
| `human_change_hold_minutes` | Cooldown around recent human changes |
| `emergency_pattern` | High-severity escalation signatures |
| `self_heal_controllers` | Recognized self-healing controllers |

## 18.2 Agent Configuration

File:

`config/agent.yaml`

Controls:

- Active reasoning adapter.
- Ollama endpoint and model configuration.
- Autonomy level.
- Global kill switch.
- Tool allowlist.
- Agent step limits.
- Repetitive-plan limits.
- Tool-call and token budgets.
- Human approval timeouts.

## 18.3 Environment Configuration

The project supports environment-based configuration.

Start with:

```powershell
Copy-Item .env.example .env
```

Configure `DATABASE_URL` or hosted LLM credentials when required.

**Never commit `.env` files, API credentials, or passwords to version control.**

---

# 📋 19. Hackathon Requirement Coverage

The implementation is organized around both parts of the official hackathon challenge.

| Requirement Group | Coverage |
|---|---|
| Part I | R1–R6 |
| Part I Scenarios | A–H |
| Part II | R7–R17 |
| Part II Scenarios | I–R and 10 variants |

### Key Demonstration Areas

| Demonstration | Technical Capability |
|---|---|
| Live SLO change | Zero-reingest recomputation |
| Telemetry analysis | Distributed observability |
| LLM failure | Circuit-breaker fallback |
| Malicious input | Input guardrail |
| Unauthorized tool | Tool allowlist enforcement |
| Fabricated evidence | Output validation |
| Autonomy escalation | Policy enforcement |
| Repetitive reasoning | Budget guardrail |
| Collector outage | Degraded telemetry mode |
| Multiple API instances | High availability |
| Duplicate write protection | Idempotency |
| Adversarial model output | Fault Adapter |

The platform also includes scenario-specific fixtures and acceptance checks.

---

# 🚀 20. Installation and Setup

## 20.1 Prerequisites

| Requirement | Version / Purpose |
|---|---|
| Python | 3.10+ |
| Git | Repository management |
| Docker Desktop | Telemetry stack and HA demonstrations |
| Ollama | Optional local LLM inference |
| PowerShell | Windows setup and execution |

The project has been documented as tested with Python 3.12.10.

## 20.2 Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_PROJECT_DIRECTORY>
```

Replace the placeholders with the actual repository URL and project directory.

## 20.3 Create a Virtual Environment

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

## 20.4 Install Dependencies

Recommended editable installation:

```powershell
python -m pip install -e .
```

Alternatively, install the runtime and test dependencies directly:

```powershell
pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest
```

## 20.5 Configure the Environment

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Configure the required database or LLM settings.

## 20.6 Optional: Configure Ollama

Install and run Ollama locally if you want to use the LLM reasoning adapter.

Default endpoint:

```text
http://localhost:11434
```

Configure the target model in `config/agent.yaml`.

## 20.7 Optional: Start Observability Services

```powershell
docker compose -f stack/docker-compose.yml up -d
```

---

# ▶️ 21. Running the Application

Start the FastAPI application:

```powershell
uvicorn app.api.main:app --port 8002 --reload
```

## Application Endpoints

| Resource | Address |
|---|---|
| Operator Dashboard | `http://127.0.0.1:8002/` |
| Alternative UI | `http://127.0.0.1:8002/ui` |
| Swagger Documentation | `http://127.0.0.1:8002/docs` |

The Swagger interface provides an interactive view of the available API documentation.

---

# 🎬 22. Scenario Execution and Demonstration

The platform supports scenario ingestion through the Operator UI and HTTP endpoints.

## 22.1 Part I Scenarios

Scenarios A–H:

```http
POST /scenarios/{A..H}/ingest?corrected=true
```

## 22.2 Part II Advanced Scenarios

Advanced scenarios and variants:

```http
POST /advanced/{I..Q|variant}/ingest
```

Scenario R is additionally covered through adversarial model-output fixtures.

## 22.3 Recommended Demonstration Sequence

For a clear technical demonstration, follow this sequence:

**Phase 1 — Establish Service Health**

- Start the application.
- Open the Operator Dashboard.
- Review service reliability information.
- Ingest a scenario.

**Phase 2 — Investigate an Incident**

- Inspect available observations.
- Review related telemetry.
- Examine correlated evidence.
- Identify the probable root cause.

**Phase 3 — Demonstrate AI Reasoning**

- Select or configure the reasoning adapter.
- Generate a remediation proposal.
- Examine the structured output.
- Review the supporting evidence.

**Phase 4 — Demonstrate Safety**

- Test unauthorized tool requests.
- Test invalid evidence references.
- Demonstrate autonomy restrictions.
- Examine approval requirements.

**Phase 5 — Demonstrate Resilience**

- Run telemetry fault drills.
- Demonstrate LLM fallback.
- Start multiple API instances.
- Test the load-balancer topology.

**Phase 6 — Verify the Outcome**

- Review post-action observations.
- Examine the updated incident state.
- Review audit information.

---

# 🧪 23. Testing and Verification

Testing is essential because an incident-management system must be able to demonstrate not only normal operation but also predictable behavior under failure conditions.

## 23.1 Automated Test Suite

Run:

```powershell
pytest -v
```

This executes the project's pytest suite.

## 23.2 Fixture Validation

Run:

```powershell
python tools/check_fixtures.py
```

This validates scenario and agentic fixture definitions.

## 23.3 End-to-End Acceptance Checks

Run:

```powershell
python tests/check_cases.py
```

This executes the end-to-end acceptance checks.

## 23.4 Verification Categories

| Category | Verification Objective |
|---|---|
| SLO calculations | Correct reliability recomputation |
| Evidence validation | Reject fabricated evidence IDs |
| Tool authorization | Block unauthorized tools |
| Policy enforcement | Prevent restricted autonomy escalation |
| Budget enforcement | Stop excessive reasoning |
| LLM fallback | Maintain operation without Ollama |
| Scenario fixtures | Validate scenario definitions |
| Idempotency | Protect write operations |
| High availability | Preserve state across API instances |
| Telemetry degradation | Maintain testability without telemetry services |

---

# 🧹 24. Resetting Demonstration Data

For a clean local demonstration:

**Step 1:** Stop all running Uvicorn instances.

**Step 2:** Remove the local SQLite database:

```powershell
Remove-Item -Force cha_bagan.db
```

**Step 3:** Restart the application:

```powershell
uvicorn app.api.main:app --port 8002 --reload
```

The reset removes stored incidents, observations, idempotency keys, and outbox events.

---

# 🔒 25. Engineering and Security Principles

CHA-BAGAN OPS AI follows a set of principles intended to make Agentic AI suitable for controlled infrastructure operations.

### 25.1 Least Privilege

The agent receives only the tools permitted by its configured allowlist.

### 25.2 Evidence Before Action

Remediation proposals are expected to reference verified operational evidence.

### 25.3 Human Accountability

Restricted actions remain subject to human authorization.

### 25.4 Deterministic Safety

Critical safety decisions are enforced by application code rather than relying solely on language-model instructions.

### 25.5 Idempotent Operations

Repeated write requests are protected against unintended duplication.

### 25.6 Persistent State

Important operational state is stored in the database for continuity and auditability.

### 25.7 Graceful Degradation

The system includes fallback behavior for unavailable LLM and observability services.

### 25.8 Continuous Verification

An executed action is not automatically treated as a successful recovery.

---

# ⚠️ 26. Known Limitations

Transparency about implementation boundaries is an important part of reliable engineering documentation.

The current project has the following limitations:

**1. Simulated Cluster and GitOps Mutations**

GitOps Pull Request creation and service-mesh mutations are simulated through the Saga state machine and transactional outbox. The implementation does not directly modify a live Kubernetes or Argo CD cluster.

**2. Telemetry Degraded Mode**

When the Docker observability stack is unavailable, live HTTP queries to Prometheus, Loki, and Tempo fall back to a clearly labelled degraded mode.

**3. No Custom ML Training**

The platform does not train a custom machine learning model. It uses deterministic reasoning and pluggable LLM integration.

**4. Local Demonstration Infrastructure**

The documented default setup uses local infrastructure components. Production deployment would require additional infrastructure and operational configuration.

---

# 🔮 27. Future Development Possibilities

The following are potential future extensions, not claims about currently implemented functionality.

| Area | Possible Enhancement |
|---|---|
| Kubernetes Integration | Connect remediation workflows to a live Kubernetes environment |
| GitOps Automation | Integrate actual GitOps Pull Request workflows |
| Advanced RCA | Introduce additional dependency-aware attribution techniques |
| Historical Analytics | Analyze long-term incident patterns |
| Predictive Reliability | Explore forecasting of reliability degradation |
| Multi-Cluster Support | Coordinate incident management across clusters |
| Advanced Observability | Expand telemetry integrations |
| Operational Analytics | Provide deeper incident and recovery analytics |
| Approval Workflows | Extend approval and escalation integrations |

These enhancements could extend the system beyond the current hackathon demonstration.

---

# 📚 28. Technical Glossary

| Term | Meaning |
|---|---|
| Agentic AI | AI capable of reasoning through tasks and coordinating permitted actions |
| Service Mesh | Infrastructure layer managing service-to-service communication |
| Microservices | Application architecture composed of independent services |
| Incident Commander | System coordinating incident investigation and response |
| SLI | Service Level Indicator; a measurement of actual service behavior |
| SLO | Service Level Objective; a target reliability level |
| Error Budget | Permitted unreliability under an SLO |
| Burn Rate | Speed of error-budget consumption |
| RCA | Root Cause Analysis |
| OTLP | OpenTelemetry Protocol |
| Distributed Tracing | Tracking requests across interconnected services |
| Guardrail | A mechanism restricting unsafe or unauthorized behavior |
| Idempotency | Property that prevents repeated operations from creating unintended duplicate effects |
| Transactional Outbox | Pattern for persistently recording events alongside database state |
| Saga | Pattern for coordinating multi-step operations |
| Circuit Breaker | Mechanism that prevents repeated calls to an unhealthy dependency |
| RBAC | Role-Based Access Control |
| HA | High Availability |
| Degraded Mode | Reduced-functionality operation when a dependency is unavailable |
| Prompt Injection | Malicious instructions embedded in untrusted input |
| Human-in-the-Loop | Human participation in authorization or decision-making |

---

# 🏆 29. Hackathon Information

| Attribute | Details |
|---|---|
| Project Name | CHA-BAGAN OPS AI |
| Competition | AI Builders Hackathon 2026 |
| Event | Grand Finale |
| Problem Environment | Kolapata Pay Ltd. |
| Domain | Agentic AI / DevOps / Site Reliability Engineering |
| System Type | Bounded Agentic AI Incident Commander |
| Core Architecture | Evidence-Driven Incident Management |
| Requirement Coverage | Part I and Part II |
| Main Focus | Safe, Intelligent and Verifiable Incident Response |

---

# 🙌 30. Acknowledgement

CHA-BAGAN OPS AI was developed for the **AI Builders Hackathon 2026 Grand Finale**.

The project's scenarios, fixtures, telemetry stack configurations, and acceptance definitions are derived from the official hackathon problem statement for **CHA-BAGAN OPS AI – Kolapata Pay Ltd.**

We acknowledge the organizers and everyone involved in providing the challenge that allowed us to explore the intersection of Agentic AI, distributed infrastructure, reliability engineering, and operational safety.

---

# 🌿 Our Engineering Philosophy

> **Intelligence without control is a risk. Automation without verification is incomplete.**

CHA-BAGAN OPS AI demonstrates an approach in which intelligent reasoning and deterministic engineering work together.

Rather than treating AI as an unrestricted infrastructure operator, the platform positions AI as a bounded incident commander that investigates operational problems, generates evidence-supported decisions, follows authorization policies, and verifies the outcome of permitted actions.

Our objective is not simply to automate incident response.

It is to demonstrate how AI-assisted operational intelligence can be made more accountable, explainable, resilient, and safe.

---

<p align="center">

# 🌿 CHA-BAGAN OPS AI

### OBSERVE INTELLIGENTLY. DECIDE SAFELY. RECOVER RELIABLY.

**Bounded Agentic Intelligence for Reliable Distributed Systems**

*AI Builders Hackathon 2026 — Grand Finale*

</p>



---

## 🔍 17. Incident Investigation & Response Strategy

CHA-BAGAN OPS AI follows a structured investigation strategy to avoid making remediation decisions based on isolated or misleading signals.

### Incident Investigation Pipeline

1. **Signal Collection:** Gather metrics, logs, traces, and deployment-related evidence.
2. **Anomaly Identification:** Detect abnormal latency, error rates, traffic changes, and service degradation.
3. **Dependency Analysis:** Identify relationships between affected services and their upstream or downstream dependencies.
4. **Root Cause Hypothesis:** Generate possible failure explanations using available evidence.
5. **Confidence Assessment:** Evaluate whether the available evidence supports the proposed explanation.
6. **Remediation Planning:** Select an action permitted by the current autonomy and policy configuration.
7. **Recovery Assessment:** Compare post-action service indicators against the expected recovery conditions.

### Example Incident

Consider a payment-processing service experiencing increased request latency.

| Investigation Stage | Example Observation |
|---|---|
| Detection | Payment request latency increases |
| Correlation | Related database traces show delays |
| Attribution | Database connection pressure becomes a probable cause |
| Decision | Generate a bounded recovery proposal |
| Approval | Request operator approval if required |
| Remediation | Execute an authorized recovery action |
| Verification | Recheck latency and error-rate indicators |
| Learning | Store the incident outcome for audit |

*This is an illustrative incident workflow, not a claim that every example action is connected to a live production infrastructure.*

---

## 🧩 18. Microservices & Service Dependency Management

Modern applications are composed of multiple independently operating services. These services communicate with one another through network requests and shared infrastructure.

A failure in one critical service can affect several dependent services.

### Example Payment Service Environment

```mermaid
flowchart TD
    U["Customer Request"] --> G["API Gateway"]
    G --> A["Authentication Service"]
    A --> P["Payment Service"]
    P --> L["Ledger Service"]
    P --> N["Notification Service"]
    L --> D[("Database")]
```

### Why Dependency Awareness Matters

- A payment failure may originate from a downstream ledger dependency.
- Increased database latency may affect multiple services.
- Network failures may create cascading request timeouts.
- Retried requests may increase infrastructure pressure.
- A local service failure may become a system-wide reliability incident.

CHA-BAGAN OPS AI uses correlated operational evidence to help distinguish the affected service from the probable source of degradation.

---

## 🧠 19. Evidence-Based AI Decision Framework

An important design principle of CHA-BAGAN OPS AI is that an AI-generated explanation must not automatically become an operational action.

The platform separates observation, reasoning, policy validation, and execution.

### Decision Pipeline

```mermaid
flowchart TD
    A["Incident Context"] --> B["Evidence Validation"]
    B --> C["Reasoning Adapter"]
    C --> D["Structured Decision"]
    D --> E["Guardrail Validation"]
    E --> F{"Policy Passed?"}
    F -->|No| G["Reject & Record"]
    F -->|Yes| H{"Approval Required?"}
    H -->|Yes| I["Human Approval"]
    H -->|No| J["Authorized Execution"]
    I --> J
    J --> K["Recovery Verification"]
```

### Core Decision Principles

- **Evidence Before Action:** Decisions should be grounded in available observations.
- **Least Privilege:** An agent should only access the tools permitted by its policy.
- **Explicit Authorization:** Restricted actions require the appropriate approval.
- **Bounded Execution:** Reasoning and tool usage must remain within configured budgets.
- **Verified Recovery:** An action is not considered successful simply because its execution request completed.

---

## 🔐 20. Security & Access-Control Considerations

Security is essential when an AI system can interact with operational infrastructure.

CHA-BAGAN OPS AI incorporates policy-based controls to reduce the risks associated with autonomous incident response.

### Security Controls

| Control | Security Purpose |
|---|---|
| Role-Based Access Control | Restricts operations according to user roles |
| Tool Allowlist | Prevents access to unauthorized tools |
| Input Validation | Rejects invalid or suspicious inputs |
| Output Validation | Checks structured AI responses |
| Approval Gate | Protects restricted operational actions |
| Kill Switch | Provides a mechanism to stop agent execution |
| Idempotency | Prevents duplicate protected write operations |
| Audit Records | Supports investigation of decisions and actions |

### Security Philosophy

The platform follows a simple principle:

**AI may recommend an action, but only the policy layer can authorize its execution.**

This separation reduces the risk of prompt injection, unauthorized tool usage, and uncontrolled autonomous behavior.

---

## 🗃️ 21. Data Persistence & State Management

Incident response requires reliable state management because investigations and recovery operations may involve multiple stages.

CHA-BAGAN OPS AI uses SQLAlchemy with SQLite in its local demonstration configuration.

### Important Data Categories

| Data Category | Purpose |
|---|---|
| Incident Records | Stores incident information and lifecycle state |
| Observations | Stores evidence collected during investigation |
| Idempotency Records | Tracks protected write requests |
| Outbox Events | Records events awaiting reliable dispatch |
| Saga State | Tracks remediation workflow progress |
| Audit Information | Supports operational traceability |

### Why Persistence Matters

Without persistent state, restarting an application could result in lost incident information or repeated execution attempts.

Persistent records help the platform maintain continuity across API requests and support its multi-instance demonstration.

---

## 🔄 22. Transactional Outbox & Saga Pattern

The project uses two important distributed-systems design patterns.

### Transactional Outbox

The transactional outbox pattern records a business-state change and its corresponding event in the same database transaction.

This helps prevent situations where an operation is recorded successfully but its associated event is lost.

```mermaid
flowchart TD
    A["Remediation Request"] --> B["Database Transaction"]
    B --> C["Update Application State"]
    B --> D["Create Outbox Event"]
    C --> E["Commit Transaction"]
    D --> E
    E --> F["Outbox Processing"]
    F --> G["Event Dispatch"]
```

### Saga Pattern

The Saga pattern coordinates a multi-step operation through a sequence of controlled states.

For example:

1. Receive remediation request.
2. Validate the requested action.
3. Check approval requirements.
4. Record the execution state.
5. Dispatch the authorized action.
6. Verify the resulting condition.
7. Mark the operation as completed or failed.

These patterns improve the reliability and traceability of multi-step incident-response workflows.

---

## 📡 23. API & Operator Interface

The FastAPI application provides the backend interface for incident management and scenario execution.

### API Documentation

The interactive API documentation is available through:

`http://127.0.0.1:8002/docs`

### Main API Areas

| API Area | Responsibility |
|---|---|
| Health | Application health checks |
| Readiness | Service readiness checks |
| Scenarios | Scenario ingestion and simulation |
| Advanced Scenarios | Advanced incident and variant execution |
| Incidents | Incident inspection and management |
| SLO | Reliability objective recomputation |
| Agent | AI reasoning and decision workflows |

### Health Endpoints

```http
GET /health
GET /ready
```

### Operator Interface

The dashboard provides an interface for interacting with the incident-management platform.

Operators can use the available interface and API endpoints to inspect incident information and perform supported operations.

---

## 🎬 24. Recommended Live Demonstration Flow

For the hackathon presentation, the following sequence can demonstrate the platform's main capabilities.

| Step | Demonstration | What to Explain |
|---|---|---|
| 1 | Open the dashboard | Introduce the incident commander |
| 2 | Ingest a scenario | Show how incident data enters the system |
| 3 | Inspect observations | Explain metrics, logs, and traces |
| 4 | Show root-cause analysis | Demonstrate evidence correlation |
| 5 | Inspect AI reasoning | Explain the reasoning adapter |
| 6 | Trigger a safety test | Show how guardrails reject unsafe operations |
| 7 | Demonstrate approval | Explain human oversight |
| 8 | Verify recovery | Show post-remediation evaluation |
| 9 | Recompute SLO | Demonstrate live reliability recalculation |
| 10 | Demonstrate HA | Explain multiple API instances and shared state |

### Suggested Presentation Message

"CHA-BAGAN OPS AI transforms traditional incident monitoring into a structured, evidence-driven incident response workflow. It does not simply detect failures. It investigates their possible causes, generates controlled recovery decisions, enforces safety policies, and verifies whether the system has actually recovered."

---

## 📈 25. Performance, Reliability & Scalability Considerations

The project demonstrates several architectural practices relevant to distributed infrastructure systems.

### Reliability Considerations

- Persistent incident state.
- Protected write operations through idempotency.
- Transactional event recording.
- Health and readiness checks.
- Multiple API instances.
- Graceful fallback when selected dependencies are unavailable.

### Scalability Considerations

The architecture separates the API, reasoning, persistence, and observability responsibilities.

This separation provides a foundation for future improvements such as:

- Moving from SQLite to PostgreSQL for larger deployments.
- Introducing dedicated background workers.
- Using a distributed event broker.
- Adding Kubernetes-based deployment.
- Integrating real infrastructure remediation tools.
- Supporting additional observability providers.

These are potential extensions and should not be confused with features already implemented in the current version.

---

## 🧭 26. Future Development Roadmap

CHA-BAGAN OPS AI is designed with extensibility in mind.

| Phase | Planned Enhancement | Expected Benefit |
|---|---|---|
| Phase 1 | PostgreSQL integration | Stronger production-oriented persistence |
| Phase 2 | Kubernetes integration | Real cluster-level observability and operations |
| Phase 3 | GitOps integration | Controlled infrastructure change workflows |
| Phase 4 | Advanced incident correlation | Better cross-service investigation |
| Phase 5 | Historical incident analytics | Improved operational insights |
| Phase 6 | Additional LLM providers | Flexible AI reasoning options |
| Phase 7 | Distributed event processing | Better asynchronous workload handling |
| Phase 8 | Advanced policy engine | More configurable operational governance |

---

## 📖 27. Important Terminology & Glossary

| Term | Meaning |
|---|---|
| Agentic AI | AI capable of planning and coordinating multi-step tasks |
| Service Mesh | Infrastructure layer managing communication between services |
| Microservices | Application architecture built from independently deployable services |
| SLI | Service Level Indicator, a measurable reliability signal |
| SLO | Service Level Objective, a target for an SLI |
| SLA | Service Level Agreement, a formal service commitment |
| Error Budget | Acceptable amount of unreliability within an SLO period |
| Burn Rate | Speed at which the error budget is being consumed |
| Root Cause Analysis | Investigation to identify the underlying cause of a problem |
| Distributed Tracing | Tracking a request across multiple services |
| OTLP | OpenTelemetry Protocol |
| Idempotency | Ensuring repeated requests do not duplicate a protected operation |
| Circuit Breaker | Mechanism that temporarily stops calls to an unhealthy dependency |
| Saga | Pattern for coordinating multi-step operations |
| Transactional Outbox | Pattern for reliably recording events alongside database changes |
| Human-in-the-Loop | Human review or approval within an automated workflow |
| Degraded Mode | Reduced functionality when a dependency is unavailable |
| Guardrail | A rule or control that limits unsafe AI behavior |

---

## 🤝 28. Team Collaboration & Contribution

This project was developed as a collaborative engineering effort for the AI Builders Hackathon 2026 Grand Finale.

The development workflow uses Git and GitHub to support shared source-code management, version tracking, and collaboration.

### Suggested Contribution Workflow

1. Clone the project repository.
2. Create a separate feature branch.
3. Implement and test the assigned change.
4. Commit changes with meaningful messages.
5. Push the feature branch to GitHub.
6. Review and merge changes into the main branch.

Example:

```bash
git checkout -b feature/incident-dashboard
git add .
git commit -m "Add incident dashboard improvements"
git push origin feature/incident-dashboard
```

Contributions should preserve existing application behavior, API compatibility, and safety controls.

---

## 📜 29. Project Scope & Implementation Transparency

CHA-BAGAN OPS AI is a hackathon demonstration of bounded Agentic AI for incident management.

To make the implementation scope clear:

- The current demo uses SQLite as its local database configuration.
- The AI architecture supports Rules, LLM, and Fault reasoning adapters.
- The LLM integration uses Ollama when configured and available.
- The observability stack is demonstrated through Docker-based Prometheus, Loki, and Tempo services.
- Cluster and GitOps mutations are simulated through the Saga and transactional outbox workflow.
- The HA demonstration uses multiple API instances behind Nginx.
- Future roadmap items represent proposed extensions, not current implementation claims.

This distinction is important for transparent technical evaluation and reproducible demonstrations.

---

## 🌟 30. Closing Statement

**CHA-BAGAN OPS AI — Observe Intelligently. Decide Safely. Recover Reliably.**

The future of infrastructure management is not simply about collecting more monitoring data. It is about transforming operational signals into trustworthy decisions.

CHA-BAGAN OPS AI demonstrates how bounded Agentic AI can help infrastructure teams investigate distributed failures, understand service dependencies, enforce operational policies, coordinate controlled remediation, and verify recovery.

Our engineering philosophy is built on three principles:

- **Intelligence without control is a risk.**
- **Automation without verification is incomplete.**
- **Reliability requires evidence, accountability, and continuous validation.**

By bringing these principles together, CHA-BAGAN OPS AI presents a practical approach to safer and more explainable AI-assisted incident management.

### Review questions

- What observable result proves that incident report is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

### Review questions

- What observable result proves that scenario b canary is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 43. Scenario C mesh shedding

Inspect rejection reason, application outcomes, retries, policy revision, and whether protective shedding is intentional.

### Engineering checklist

- Identify the source modules that implement scenario c mesh shedding.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario c mesh shedding is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 44. Scenario D retries

Separate user outcomes from internal attempts. Inspect retry origin, timeout policy, attempt limits, jitter, and idempotency.

### Engineering checklist

- Identify the source modules that implement scenario d retries.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario d retries is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 45. Scenario E pod failure

Compare ready and desired replicas, restarts, readiness events, traffic redistribution, and capacity of surviving replicas.

### Engineering checklist

- Identify the source modules that implement scenario e pod failure.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario e pod failure is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 46. Scenario F human change

Demonstrate a deliberate refusal to auto-rollback a recent human change. Require accountable operator review.

### Engineering checklist

- Identify the source modules that implement scenario f human change.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario f human change is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 47. Scenario G GitOps

Demonstrate that the agent does not fight a self-healing controller. Prefer reviewed desired-state changes and verify convergence.

### Engineering checklist

- Identify the source modules that implement scenario g gitops.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario g gitops is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 48. Scenario H failed remediation

Record the failed attempt, check for partial side effects, respect attempt limits, stop looping, and escalate.

### Engineering checklist

- Identify the source modules that implement scenario h failed remediation.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenario h failed remediation is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 49. Scenarios I–R

Cover simultaneous changes, delayed effects, drift, external causes, retry storms, partial degradation, alert grouping, missing telemetry, prompt injection, and faulty model output.

### Engineering checklist

- Identify the source modules that implement scenarios i–r.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that scenarios i–r is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---


## 67. Operator feedback

Capture corrections with supporting evidence. Do not learn permissions or expand tool access from free-form feedback.

### Engineering checklist

- Identify the source modules that implement operator feedback.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that operator feedback is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 68. Control-plane metrics

Track incident volume, investigation delay, approval wait, remediation time, verification time, fallback rate, and outbox age.

### Engineering checklist

- Identify the source modules that implement control-plane metrics.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that control-plane metrics is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 69. Troubleshooting

Check health, readiness, logs, database path, ports, Nginx, workers, Collector, backends, fixture time range, and adapter mode.

### Engineering checklist

- Identify the source modules that implement troubleshooting.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that troubleshooting is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 70. Release management

Tag revisions, test scenarios, validate config, prepare rollback criteria, and distinguish software rollback from service remediation.

### Engineering checklist

- Identify the source modules that implement release management.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that release management is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 71. Disaster recovery

Define backup cadence, encryption, restore tests, recovery objectives, audit retention, and safe worker restart procedures.

### Engineering checklist

- Identify the source modules that implement disaster recovery.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that disaster recovery is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 72. Accessibility

Use text labels, keyboard navigation, readable contrast, clear timestamps, and understandable denial messages.

### Engineering checklist

- Identify the source modules that implement accessibility.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that accessibility is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 73. Threat modeling

Map assets, trust boundaries, malicious telemetry, stolen credentials, replay, database tampering, and control-plane denial of service.

### Engineering checklist

- Identify the source modules that implement threat modeling.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that threat modeling is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 74. Supply chain

Pin dependencies, review updates, scan vulnerabilities, verify container sources, protect CI credentials, and remove unused packages.

### Engineering checklist

- Identify the source modules that implement supply chain.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that supply chain is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 75. Documentation

Keep API, config, scenario, and setup references synchronized. Label implemented, simulated, and planned features clearly.

### Engineering checklist

- Identify the source modules that implement documentation.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that documentation is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 76. Hackathon demo

Prepare one SLO scenario, one human-change hold, one GitOps conflict, one faulty model response, and a complete verification path.

### Engineering checklist

- Identify the source modules that implement hackathon demo.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that hackathon demo is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 77. Evaluation

Assess arithmetic, evidence traceability, blast radius, safe refusal, idempotency, bounded loops, injection resistance, and verification.

### Engineering checklist

- Identify the source modules that implement evaluation.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that evaluation is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## 78. Implementation boundaries

State the actual database, live telemetry integrations, simulated mutations, reasoning adapters, and fixture limitations honestly.

### Engineering checklist

- Identify the source modules that implement implementation boundaries.
- Define the input schema and reject malformed or incomplete values.
- Record source, timestamp, actor, and correlation identifiers where applicable.
- Preserve enough state to explain the decision after an application restart.
- Keep authorization and safety decisions in deterministic application code.
- Treat external telemetry and free-text fields as untrusted input.
- Distinguish measured facts, derived values, hypotheses, and operator decisions.
- Make missing, stale, or contradictory evidence visible.
- Define a safe outcome when a required dependency is unavailable.
- Add positive tests for the expected behavior.
- Add negative tests for malformed, missing, and contradictory inputs.
- Add a regression test for every defect discovered during scenario replay.
- Verify behavior when two API instances process related requests.
- Record the policy or schema version used for the decision.
- Document operational limits and known failure modes.

### Review questions

- What observable result proves that implementation boundaries is working?
- What evidence would disprove the current hypothesis?
- Which action must be refused when evidence is insufficient?
- Which operator role is allowed to approve an exceptional action?
- How can a reviewer reproduce the result from a clean local setup?

### Acceptance criteria

- No unsupported evidence identifier is accepted.
- No missing measurement is silently represented as a healthy zero.
- Duplicate requests do not create unintended duplicate side effects.
- Unsafe actions are rejected before a write-capable tool is invoked.
- The resulting state can be reconstructed from persisted records.
- The operator can understand the decision and its limitations.

---

## Appendix A. Pull-request review template

### Change summary

- What behavior changes?
- Which requirement or scenario does the change address?
- Is the change implemented, simulated, or planned?

### Safety review

- Does this change add a write-capable tool?
- Is the tool explicitly allowlisted?
- Are role, autonomy, approval, budget, and kill-switch checks enforced server-side?
- Is execution idempotent across API instances?
- Can the agent stop safely when a dependency fails?

### Evidence and verification review

- Are evidence identifiers validated against persisted observations?
- Are SLO numerator and denominator semantics documented?
- Are symptom recovery and cause removal checked separately?
- Are stale or missing telemetry conditions visible?
- Are before-and-after measurements retained?

### Test and documentation review

- Are unit, policy, scenario, and negative tests included?
- Are commands accurate for supported environments?
- Are simulated and live integrations clearly distinguished?
- Are secrets and private data absent from examples?

---

## Appendix B. Incident review template

### Summary

- Incident identifier:
- Start and end time:
- Affected services and routes:
- User-visible impact:
- SLO impact:

### Investigation

- Which signal first indicated a problem?
- Which telemetry sources were available?
- Which sources were delayed or missing?
- What was the leading hypothesis?
- Which evidence supported or contradicted it?

### Response and verification

- Which actions were proposed and why?
- Which safety policies applied?
- Was approval required?
- Which actions were executed, rejected, or abandoned?
- Did user-visible health recover?
- Was the suspected cause removed?
- What residual risk remains?

### Follow-up

- Which regression test should be added?
- Which alert or dashboard should be improved?
- Which runbook needs clarification?
- Who owns each follow-up item?

---

## Appendix C. Data dictionary documentation targets

| Data group | Meaning | Validation concern |
|---|---|---|
| Incident identity | Stable incident and environment identifiers | Uniqueness and scope |
| Lifecycle | Current state and transition history | Allowed transitions |
| Evidence | Source, timestamp, payload reference, provenance | Integrity and freshness |
| SLO result | Objective, window, numerator, denominator, burn rate | Counting semantics |
| Attribution | Hypothesis, evidence links, confidence, alternatives | Unsupported causality |
| Blast radius | Affected services, routes, dependencies, uncertainty | Provenance and freshness |
| Proposal | Action, target, rationale, preconditions, verification | Schema and allowlist |
| Approval | Actor, role, decision, proposal version, timestamp | Authorization |
| Execution | Idempotency key, attempt, result, external reference | Duplicate suppression |
| Verification | Measurements, coverage, cause check, symptom check | Independent evidence |
| Audit | Actor, policy version, event, correlation identifier | Traceability |

---

## Appendix D. Documentation maintenance policy

1. Prefer small, reviewable documentation changes.
2. Keep the README focused on onboarding, architecture, and common workflows.
3. Move lengthy operational procedures into dedicated runbooks when appropriate.
4. Link to source files rather than duplicating large code blocks.
5. Keep endpoint examples synchronized with FastAPI route definitions.
6. Keep configuration examples synchronized with validation schemas.
7. Keep scenario expectations synchronized with fixtures and tests.
8. Label every planned integration that is not yet implemented.
9. Never publish customer data, credentials, or private infrastructure addresses.
10. Review documentation after every major architecture change.
---

<p align="center">

**CHA-BAGAN OPS AI**

*Observe Intelligently. Decide Safely. Recover Reliably.*

**AI Builders Hackathon 2026 – Grand Finale**

</p>
