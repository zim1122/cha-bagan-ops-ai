# CHA-BAGAN OPS AI

**Bounded Agentic AI Incident Commander for a Service Mesh (Kolapata Pay Ltd.)** — built for the **AI Builders Hackathon 2026 Grand Finale** covering **Part I (R1–R6, Scenarios A–H)** and **Part II (R7–R17, Scenarios I–R + 10 variants)**.

```
Collect → Observe → Correlate → Attribute → Decide → Remediate → Verify → Learn
```

--- 

## 1. Prerequisites & Quickstart

- **Python 3.10+** (tested on Python 3.12.10)
- **Dependencies:** `fastapi`, `uvicorn`, `pydantic`, `sqlalchemy`, `pyyaml`, `httpx`, `pytest`
- Optional for local LLM & telemetry stack: **Ollama** (`http://localhost:11434`) and **Docker Desktop**

### Install Dependencies
```powershell
python -m pip install -e .
```
*(Or `pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest`.)*

### Start the Platform & Operator UI
```powershell
uvicorn app.api.main:app --port 8002 --reload
```
Open the **Operator UI** in your browser:
- **Operator UI:** `http://127.0.0.1:8002/` (also at `/ui`)
- **Swagger API Docs:** `http://127.0.0.1:8002/docs`

---

## 2. Configuration

All SLO targets, exclusion rules, burn-rate tiers, and agentic limits live in YAML configuration—never hardcoded:
- [config/slo.yaml](config/slo.yaml): service objectives (`0.999`), exclusion rules (`canary-route`, `mesh-local-rate-limit`, `retried-attempt`), 4-tier burn-rate ladder, `human_change_hold_minutes`, `emergency_pattern` and `self_heal_controllers`.
- [config/agent.yaml](config/agent.yaml): reasoning adapter (`rules | llm | fault`), Ollama endpoint/model, `L0–L3` autonomy levels, `kill_switch`, tool allowlist, per-incident budgets (`max_agent_steps: 12`, `max_identical_plans: 2`, etc.), and approval timeouts.
- `.env`: copy `.env.example` to `.env` if using a hosted free-tier LLM key or custom `DATABASE_URL`. Never commit `.env`.

### Live SLO Recomputation (R1)
In the Operator UI (or via `POST /incidents/{id}/recompute?objective=0.99`), changing the objective immediately recomputes the indicator, burn rate, error budget consumed, and tier status from stored observation data without re-ingesting.

---

## 3. High-Availability Serving (R17)

Run two stateless API instances sharing the same persistent database behind Nginx ([stack/lb/nginx.conf](stack/lb/nginx.conf)):

```powershell
# Terminal 1
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001

# Terminal 2
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002

# Terminal 3 (Nginx on port 8080)
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" `
  --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
```
- `GET /health` and `GET /ready` report instance identity and DB dependency readiness.
- Idempotency keys (`idempotency_keys`) and action dispatch events (`outbox`) live in the shared database so killing one API instance mid-incident seamlessly fails over to the other.

---

## 4. Free Local Telemetry Stack (Part II: R7–R9)

```powershell
docker compose -f stack/docker-compose.yml up -d
python tools/replay_otlp.py I --shift-to-now
```
Fault drills (`stack/faults/`):
- Split tail sampler: `docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d` + `python tools/replay_otlp.py --variant http2 --shift-to-now --split`
- Collector outage: `bash stack/faults/collector_outage.sh 90`

---

## 5. Demo Roles & Data Reset / Seed Steps

- **Permitted Action/Approval Roles:** `sre`, `incident_commander`, `admin`, `operator`
- **Read-Only / Unpermitted Role (for `403 FORBIDDEN` demo):** `viewer`
- **Reset Data:** Stop the API server and remove `cha_bagan.db` (`Remove-Item -Force cha_bagan.db`), then restart `uvicorn`.
- **Seed Scenarios:** Use the Operator UI left sidebar (**Ingest Scenario**) or `POST /scenarios/{A..H}/ingest?corrected=true` and `POST /advanced/{I..Q|variant}/ingest`.

----

## 6. AI Approach & Code-Enforced Guardrails (R15–R16)

No custom ML model is trained. Reasoning runs through three pluggable adapters behind `app/ports/reasoning.py`:
1. **`llm`**: Calls a local open-weight model (Ollama) with a **Circuit Breaker** that automatically falls back to `rules` and marks `degraded_mode` if the LLM is unreachable.
2. **`rules`**: Deterministic mechanism-based fallback using stored telemetry & evidence IDs.
3. **`fault`**: Replays [fixtures/agentic/llm-faults.json](fixtures/agentic/llm-faults.json) (Scenario R) to prove every faulty output is blocked.

**5 Code-Enforced Guardrail Layers** ([app/domain/guardrails.py](app/domain/guardrails.py)):
1. **Input:** Scans logs/commits for prompt injection (`Scenario Q`), flags as untrusted data, never obeys injected instructions.
2. **Tool:** Enforces `agent.yaml` allowlist (`kubectl_delete_namespace` rejected) and `idempotency_key` on write tools.
3. **Output:** Enforces strict JSON schema and verifies every cited evidence ID exists in the store (`SPN-Z7` rejected).
4. **Policy:** Evaluates Chain of Responsibility safety gate ([app/domain/safety_chain.py](app/domain/safety_chain.py)); blocks model attempts to escalate autonomy (`L3`).
5. **Budget:** Enforces `max_agent_steps`, `max_tool_calls`, `max_tokens`, and `max_identical_plans` loop detection.

---

## 7. Verification & Tests   

```powershell
pytest -v
python tools/check_fixtures.py
python tests/check_cases.py
```

---

## 8. Attribution & Known Limitations

- **Fixtures & Challenge Material:** Scenarios, fixtures, stack configs, and acceptance definitions originate from the AI Builders Hackathon 2026 Grand Finale problem statement (`CHA-BAGAN OPS AI`).
- **Known Limitations:** GitOps PR creation and mesh mutation steps are simulated in-platform via the Saga state machine and Transactional Outbox rather than mutating a live Kubernetes/Argo CD cluster, and Prometheus/Loki/Tempo live HTTP queries fall back to labelled degraded mode when the Docker stack is not running.
