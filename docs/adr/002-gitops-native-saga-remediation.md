# ADR-002: GitOps-Native Saga Remediation Avoiding Controller Fighting

## Status
Accepted

## Context
In a GitOps-managed mesh (Argo CD with `self_heal: true` or Flux Kustomization with a 10-minute `interval`), mutating live cluster resources directly causes flapping (Scenario G) or silent regression after the controller's next reconciliation (`gitops-flux-slow`). Conversely, blindly running `git revert` on a bad commit can wipe out an intervening `EMERGENCY-` fix on the same manifest (`gitops-revert-conflict`), while a `deny` sync window suspends self-heal (`gitops-sync-window`).

## Decision
1. **Safety Gate First (`app/domain/safety_chain.py`):** `SelfHealControllerGuard` blocks out-of-band direct mutations whenever `self_heal_active` is true unless a `deny` sync window is active (`deny_sync_window_active`).
2. **Git-Native Remediation as a Saga (`app/domain/remediate.py`):** Remediation runs through `safety_gate → open_pr → ci_and_approval → gitops_sync`. If any step fails, completed steps run reverse compensations (`rollback_sync_revision`, `revert_merge_commit`, `close_revert_pr`).
3. **Field-Level Patching on Conflict:** When `analyze_gitops_hazards` detects a later `EMERGENCY-` commit or change record, the Saga selects `field_level_patch` to restore only the offending field while preserving emergency changes.

## Consequences
- Eliminates controller-vs-agent flapping and protects emergency hotfixes during reverts.
- Failed GitOps syncs leave no dangling PRs or partial state.

