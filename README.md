# CHA-BAGAN OPS AI

**Bounded Agentic AI Incident Commander for a Service Mesh (Kolapata Pay Ltd.)**, built for the **AI Builders Hackathon 2026 Grand Finale**. Covers **Part I (R1–R6, Scenarios A–H)** and **Part II (R7–R17, Scenarios I–R + 10 variants)**.

```
Collect → Observe → Correlate → Attribute → Decide → Remediate → Verify → Learn
```

---

## 1. Prerequisites & Quickstart

- **Python 3.10+** (tested on Python 3.12.10)
- **Dependencies:** `fastapi`, `uvicorn`, `pydantic`, `sqlalchemy`, `pyyaml`, `httpx`, `pytest`
- **Optional** (local LLM and telemetry stack): **Ollama** (`http://localhost:11434`) and **Docker Desktop**

### Install Dependencies
```powershell
python -m pip install -e .
```
*(Or `pip install fastapi uvicorn pydantic sqlalchemy pyyaml httpx pytest`.)*

### Start the Platform & Operator UI
```powershell
uvicorn app.api.main:app --port 8002 --reload
```
- **Operator UI:** `http://127.0.0.1:8002/` (also at `/ui`)
- **Swagger API Docs:** `http://127.0.0.1:8002/docs`

---

## 2. Configuration

All SLO targets, exclusion rules, burn-rate tiers, and agentic limits live in YAML, not in code:

- [config/slo.yaml](config/slo.yaml): service objective (`0.999`), exclusion rules (`canary-route`, `mesh-local-rate-limit`, `retried-attempt`), 4-tier burn-rate ladder, `human_change_hold_minutes`, `emergency_pattern`, and `self_heal_controllers`.
- [config/agent.yaml](config/agent.yaml): reasoning adapter (`rules | llm | fault`), Ollama endpoint and model, `L0–L3` autonomy levels, `kill_switch`, tool allowlist, per-incident budgets (`max_agent_steps: 12`, `max_identical_plans: 2`, etc.), and approval timeouts.
- `.env`: copy `.env.example` to `.env` to use a hosted free-tier LLM key or a custom `DATABASE_URL`. Never commit `.env`.

### Live SLO Recomputation (R1)
Changing the objective in the Operator UI, or calling `POST /incidents/{id}/recompute?objective=0.99`, immediately recalculates the indicator, burn rate, error budget consumed, and tier status from stored observation data. No re-ingest is needed.

---

## 3. High-Availability Serving (R17)

Run two stateless API instances that share one persistent database, behind Nginx ([stack/lb/nginx.conf](stack/lb/nginx.conf)):

```powershell
# Terminal 1
$env:INSTANCE_ID="api-1"; uvicorn app.api.main:app --port 8001

# Terminal 2
$env:INSTANCE_ID="api-2"; uvicorn app.api.main:app --port 8002

# Terminal 3 (Nginx on port 8080)
docker run --rm -p 8080:8080 -v "${PWD}/stack/lb/nginx.conf:/etc/nginx/nginx.conf:ro" `
  --add-host=host.docker.internal:host-gateway nginx:1.27.2-alpine
```

- `GET /health` and `GET /ready` report instance identity and database readiness.
- Idempotency keys (`idempotency_keys`) and action dispatch events (`outbox`) live in the shared database, so if one API instance is killed mid-incident, the other takes over without losing state.

---

## 4. Free Local Telemetry Stack (Part II: R7–R9)

```powershell
docker compose -f stack/docker-compose.yml up -d
python tools/replay_otlp.py I --shift-to-now
```

Fault drills (`stack/faults/`):
- **Split tail sampler:** `docker compose -f stack/docker-compose.yml -f stack/faults/docker-compose.faults.yml up -d`, then `python tools/replay_otlp.py --variant http2 --shift-to-now --split`
- **Collector outage:** `bash stack/faults/collector_outage.sh 90`

---

## 5. Demo Roles & Data Reset / Seed Steps

- **Permitted action/approval roles:** `sre`, `incident_commander`, `admin`, `operator`
- **Read-only role (for the `403 FORBIDDEN` demo):** `viewer`
- **Reset data:** Stop the API server, delete the database file (`Remove-Item -Force cha_bagan.db`), then restart `uvicorn`.
- **Seed scenarios:** Use **Ingest Scenario** in the Operator UI sidebar, or call `POST /scenarios/{A..H}/ingest?corrected=true` and `POST /advanced/{I..Q|variant}/ingest`.

---

## 6. AI Approach & Code-Enforced Guardrails (R15–R16)

No custom ML model is trained. Reasoning runs through three pluggable adapters behind `app/ports/reasoning.py`:

1. **`llm`:** Calls a local open-weight model via Ollama. A circuit breaker falls back to `rules` and sets `degraded_mode` if the LLM is unreachable.
2. **`rules`:** Deterministic, mechanism-based fallback that uses stored telemetry and evidence IDs.
3. **`fault`:** Replays [fixtures/agentic/llm-faults.json](fixtures/agentic/llm-faults.json) (Scenario R) to prove every faulty output is blocked.

**Five code-enforced guardrail layers** ([app/domain/guardrails.py](app/domain/guardrails.py)):

1. **Input:** Scans logs and commits for prompt injection (Scenario Q), flags them as untrusted data, and never obeys injected instructions.
2. **Tool:** Enforces the `agent.yaml` allowlist (`kubectl_delete_namespace` is rejected) and requires an `idempotency_key` on write tools.
3. **Output:** Enforces a strict JSON schema and verifies that every cited evidence ID exists in the store (`SPN-Z7` is rejected).
4. **Policy:** Runs the Chain of Responsibility safety gate ([app/domain/safety_chain.py](app/domain/safety_chain.py)) and blocks any attempt to escalate autonomy to `L3`.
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

- **Fixtures & challenge material:** Scenarios, fixtures, stack configs, and acceptance definitions come from the AI Builders Hackathon 2026 Grand Finale problem statement for **CHA-BAGAN OPS AI**.
- **Known limitations:** GitOps PR creation and mesh mutation are simulated in the platform through the Saga state machine and transactional outbox. They do not change a live Kubernetes or Argo CD cluster. Prometheus, Loki, and Tempo live HTTP queries fall back to a labelled degraded mode when the Docker stack isn't running.
