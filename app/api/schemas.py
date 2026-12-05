"""API request/response schemas and structured error helpers (Section 11 & 12)."""
from __future__ import annotations

from typing import Any

from fastapi import HTTPException
from pydantic import BaseModel, Field


def api_error(status_code: int, code: str, message: str, detail: str) -> HTTPException:
    """Return an HTTPException matching examples/api/error-body.json."""
    return HTTPException(
        status_code=status_code,
        detail={"error": code, "message": message, "detail": detail},
    )


class AttributionConfirmRequest(BaseModel):
    decision: str = Field(..., pattern="^(confirm|decline)$")
    actor: str = Field(..., min_length=1)
    rationale: str = Field(..., min_length=1)


class IncidentPatchRequest(BaseModel):
    severity: str | None = None
    status: str | None = None
    actor: str = Field(..., min_length=1)
    reason: str = Field(..., min_length=1)


class PlanCreateRequest(BaseModel):
    ladder_level: str = Field(..., min_length=1)
    action: str = Field(..., min_length=1)
    target: str = Field(..., min_length=1)
    actor: str = Field(..., min_length=1)
    parameters: dict[str, Any] = Field(default_factory=dict)


class PlanEditRequest(BaseModel):
    action: str | None = None
    target: str | None = None
    parameters: dict[str, Any] | None = None
    actor: str = Field(..., min_length=1)
    rationale: str = Field(..., min_length=1)


class ApprovalRequest(BaseModel):
    decision: str = Field(..., pattern="^(approve|reject|escalate)$")
    actor: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    rationale: str = Field(..., min_length=1)


class ActionExecuteRequest(BaseModel):
    idempotency_key: str = Field(..., min_length=1)
    actor: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    dry_run: bool = False
    override_human_hold: bool = False


class VerificationRequest(BaseModel):
    cause_removed: bool
    symptom_resolved: bool
    actor: str = Field(..., min_length=1)
    notes: str = Field(..., min_length=1)


class ClosureRequest(BaseModel):
    actor: str = Field(..., min_length=1)
    summary: str = Field(..., min_length=1)


class ReopenRequest(BaseModel):
    actor: str = Field(..., min_length=1)
    rationale: str = Field(..., min_length=1)
    target_status: str = Field(default="ATTRIBUTED", pattern="^(ATTRIBUTED|OBSERVING)$")

