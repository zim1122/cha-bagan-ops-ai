# ADR-005: Separating Cause Removed from Symptom Resolved in Verification

## Status
Accepted

## Context
In Scenario M, reverting the bad configuration removes the root cause, but client retries sustain upstream overload (a metastable retry storm). If verification conflates "PR merged / config reverted" with "service recovered", the platform either closes an unhealthy incident prematurely or loops back into repeated reverts.

## Decision
`evaluate_verification` (`app/domain/verify.py`) and `POST /incidents/{id}/verification` explicitly track `cause_removed` and `symptom_resolved` as separate booleans. When `cause_removed=True` and `symptom_resolved=False` (or trailing 5xx/retry counters indicate an ongoing storm), verification returns `status="cause_removed_symptom_persists"`, recommends `hold_load_shedding_step` with `loop_prevented=True`, and refuses incident closure (`409 CLOSURE_WITHOUT_VERIFICATION` until both flags are true).

## Consequences
- Prevents premature closure during active outages and prevents infinite remediation revert loops under metastable retry storms.

