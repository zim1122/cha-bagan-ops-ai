"""Typed domain models for telemetry, observations, attribution, and incidents."""
from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class IncidentStatus(str, Enum):
    DETECTED = "DETECTED"
    OBSERVING = "OBSERVING"
    ATTRIBUTED = "ATTRIBUTED"
    PLANNING = "PLANNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    REMEDIATING = "REMEDIATING"
    VERIFYING = "VERIFYING"
    CLOSED = "CLOSED"
    ESCALATED = "ESCALATED"
    MANUAL_REVIEW = "MANUAL_REVIEW"


class Severity(str, Enum):
    SEV1 = "SEV-1"
    SEV2 = "SEV-2"
    SEV3 = "SEV-3"
    SEV4 = "SEV-4"


class RequestObservation(BaseModel):
    id: str
    timestamp: str
    route: str
    service: str
    outcome: str  # "success" | "error"
    attempt_number: int = 1
    is_canary: bool = False
    mesh_rejected: bool = False
    latency_ms: int = 0


class MetricSeries(BaseModel):
    id: str
    name: str
    labels: dict[str, Any] = Field(default_factory=dict)
    window_start: str
    window_end: str
    value: float


class LogLine(BaseModel):
    id: str
    timestamp: str
    service: str
    level: str
    message: str
    trace_id: str | None = None
    response_flags: str | None = None
    upstream_cluster: str | None = None
    request_id: str | None = None
    reporter: str | None = None


class TraceSpan(BaseModel):
    id: str
    trace_id: str
    span_id: str
    parent_span_id: str | None = None
    service: str
    span_kind: str
    status_code: str
    attributes: dict[str, Any] = Field(default_factory=dict)


class ConfigRevision(BaseModel):
    id: str
    repository: str
    path: str
    object_kind: str
    object_name: str
    field: str
    previous_value: str | None = None
    current_value: str | None = None
    commit_sha: str
    author: str
    committed_at: str
    message: str
    is_emergency: bool = False


class ScenarioBundle(BaseModel):
    scenario: str
    title: str
    reading: str = "part1"
    window: dict[str, Any]
    context: dict[str, Any] = Field(default_factory=dict)
    requests: list[RequestObservation] = Field(default_factory=list)
    metrics: list[MetricSeries] = Field(default_factory=list)
    logs: list[LogLine] = Field(default_factory=list)
    spans: list[TraceSpan] = Field(default_factory=list)
    revisions: list[ConfigRevision] = Field(default_factory=list)


class ExclusionCount(BaseModel):
    rule_id: str
    excluded_count: int
    indicator_without_rule: float
    explanation: str


class BurnTierEvaluation(BaseModel):
    tier: int
    long_window: str
    short_window: str
    threshold_factor: float
    long_burn_rate: float
    short_burn_rate: float
    is_burning: bool
    action: str


class ObserveResult(BaseModel):
    service: str
    objective: float
    total_requests: int
    raw_errors: int
    raw_error_rate: float
    exclusions: list[ExclusionCount]
    user_visible_total: int
    user_visible_errors: int
    user_visible_error_rate: float
    burn_rate: float
    budget_consumed_fraction: float
    shed_rate: float
    amplification_factor: float
    load_amplification: float
    upstream_rq_total: int
    upstream_rq_retry: int
    burn_tiers: list[BurnTierEvaluation]
    should_page: bool
    severity: Severity
    blast_radius: dict[str, Any] = Field(default_factory=dict)
    metric_path: dict[str, Any] = Field(default_factory=dict)


class AttributionCandidate(BaseModel):
    revision_id: str | None = None
    object_ref: str | None = None  # e.g. "DestinationRule/ledger-service" or "canary-route" or "pod/..."
    field: str | None = None
    previous_value: str | None = None
    current_value: str | None = None
    commit_sha: str | None = None
    author: str | None = None
    committed_at: str | None = None
    score: float = 0.0
    mechanism: str
    evidence_ids: list[str] = Field(default_factory=list)


class AttributionResult(BaseModel):
    status: str  # "attributed" | "unknown" | "canary_isolated" | "pod_isolated"
    primary_cause: AttributionCandidate | None = None
    candidates: list[AttributionCandidate] = Field(default_factory=list)
    ruled_out: list[str] = Field(default_factory=list)
    safety_holds: list[str] = Field(default_factory=list)
    summary: str

