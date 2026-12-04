# ADR-004: Shared-Store Idempotency and Transactional Outbox for HA Serving

## Status
Accepted

## Context
Requirement R17 mandates running at least two stateless API instances behind a load balancer (`stack/lb/nginx.conf` retrying on `error timeout http_502 http_503`). If Nginx retries an action request onto the second instance after a timeout or crash, in-memory state would lose the incident or execute the remediation twice.

## Decision
All incident state (`incidents`), audit events (`history_events`), idempotency records (`idempotency_keys`), and outbound action dispatches (`outbox`) are stored in a shared relational database (`app/adapters/db/models.py`). `POST /incidents/{id}/actions` checks `idempotency_keys` before state/approval transitions per Section 12's validation order, returning HTTP `200` with `replayed: true` and the original outcome without re-applying side effects.

## Consequences
- Any API replica can handle any request mid-incident; killing one instance causes zero data loss or duplicate side effects.
- Production deployments can switch `DATABASE_URL` from SQLite to PostgreSQL with zero code changes.

