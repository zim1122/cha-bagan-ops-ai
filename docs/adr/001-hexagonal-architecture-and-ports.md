# ADR-001: Hexagonal Architecture and Domain Ports

## Status
Accepted

## Context
The platform must ingest both offline JSON fixtures (Part I & Part II) and live observability backends (Prometheus, Loki, Tempo), support interchangeable reasoning providers (`llm`, `rules`, `fault`), and persist state across restarts and multiple API replicas.

## Decision
We isolate pure incident-command logic inside `app/domain/` and define outbound interfaces as Python `Protocol` ports inside `app/ports/` (`IncidentRepository` in `app/ports/repositories.py`, `LLMCaller` in `app/ports/reasoning.py`). Concrete implementations live in `app/adapters/` (SQLAlchemy DB, fixture loaders, Ollama HTTP client, telemetry query client) and inbound HTTP/UI transport lives in `app/api/` and `app/ui/`.

## Consequences
- Every domain engine (`observe`, `observe_advanced`, `correlate`, `attribute`, `attribute_advanced`, `guardrails`, `safety_chain`, `agent`, `remediate`, `verify`) is testable in milliseconds without HTTP servers or external dependencies.
- Enforced automatically via AST inspection in `tests/test_phase6_ui_and_architecture.py` (`app/domain/` cannot import `app.adapters`, `fastapi`, `sqlalchemy`, or `httpx`).

