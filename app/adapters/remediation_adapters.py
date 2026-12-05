"""Concrete Remediation port adapters (Section 19): simulated-cluster and Git pull-request."""
from __future__ import annotations

import os
from typing import Any

from app.domain.events import DomainEvent


class SimulatedClusterRemediationAdapter:
    """Applies simulated cluster-level rollback, quarantine, or route circuit-breaker."""

    adapter_name = "simulated_cluster"

    def __init__(self) -> None:
        self.applied: list[dict[str, Any]] = []

    def execute_action(
        self,
        action: str,
        target: str,
        idempotency_key: str,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        record = {
            "adapter": self.adapter_name,
            "action": action,
            "target": target,
            "idempotency_key": idempotency_key,
            "dry_run": dry_run,
            "effect": "dry_run_validated" if dry_run else f"simulated_cluster_patch:{action}->{target}",
        }
        if not dry_run:
            self.applied.append(record)
        return record


class GitPullRequestRemediationAdapter:
    """GitOps-native adapter creating a revert or field-level-patch pull request instead of direct mutation."""

    adapter_name = "git_pr"

    def __init__(self, repo_name: str = "cha-bagan/infra-mesh", base_branch: str = "main") -> None:
        self.repo_name = repo_name
        self.base_branch = base_branch
        self.pull_requests: list[dict[str, Any]] = []

    def execute_action(
        self,
        action: str,
        target: str,
        idempotency_key: str,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        branch = f"remediate/{idempotency_key.lower()}"
        pr = {
            "adapter": self.adapter_name,
            "repository": self.repo_name,
            "base_branch": self.base_branch,
            "head_branch": branch,
            "pr_title": f"[GitOps] {action} on {target}",
            "action": action,
            "target": target,
            "idempotency_key": idempotency_key,
            "dry_run": dry_run,
            "effect": "dry_run_pr_preview" if dry_run else f"pr_opened:{branch}",
        }
        if not dry_run:
            self.pull_requests.append(pr)
        return pr


def build_remediation_adapter(mode: str | None = None) -> SimulatedClusterRemediationAdapter | GitPullRequestRemediationAdapter:
    """Factory selecting Remediation adapter from config/env (supports live swap without code change)."""
    selected = (mode or os.getenv("REMEDIATION_ADAPTER", "git_pr")).strip().lower()
    if selected == "simulated_cluster":
        return SimulatedClusterRemediationAdapter()
    if selected == "git_pr":
        return GitPullRequestRemediationAdapter()
    raise ValueError(f"Unsupported remediation adapter '{selected}'")
