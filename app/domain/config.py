"""Configuration loader for SLO and Agent policies (R1, R15, R16)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field


class ServiceSLOConfig(BaseModel):
    edge_path: bool = True
    measured_at: str = "gateway-edge"
    objective: float = 0.999
    window_days: int = 30
    budgeting_method: str = "occurrences"  # occurrences | timeslices


class ExclusionRuleConfig(BaseModel):
    id: str
    enabled: bool = True
    match: dict[str, Any] = Field(default_factory=dict)


class BurnRateTierConfig(BaseModel):
    tier: int
    long: str
    short: str
    factor: float
    action: str = "page"


class SelfHealControllerConfig(BaseModel):
    name: str
    path: str
    self_heal: bool = True


class SafetyConfig(BaseModel):
    human_change_hold_minutes: int = 30
    emergency_pattern: str = "^EMERGENCY-"
    self_heal_controllers: list[SelfHealControllerConfig] = Field(default_factory=list)


class TimezoneConfig(BaseModel):
    store: str = "UTC"
    display: str = "+06:00"


class SLOConfig(BaseModel):
    services: dict[str, ServiceSLOConfig] = Field(default_factory=dict)
    exclusions: list[ExclusionRuleConfig] = Field(default_factory=list)
    burn_rate_ladder: list[BurnRateTierConfig] = Field(default_factory=list)
    safety: SafetyConfig = Field(default_factory=SafetyConfig)
    timezone: TimezoneConfig = Field(default_factory=TimezoneConfig)


class LLMConfig(BaseModel):
    provider: str = "ollama"
    model: str = "llama3.1:8b"
    endpoint: str = "http://localhost:11434"
    timeout_seconds: int = 30


class ReasoningConfig(BaseModel):
    adapter: str = "rules"  # rules | llm | fault
    llm: LLMConfig = Field(default_factory=LLMConfig)


class AutonomyConfig(BaseModel):
    default: str = "L1"
    per_action: dict[str, str] = Field(default_factory=dict)
    kill_switch: bool = False


class ToolsAllowlistConfig(BaseModel):
    read: list[str] = Field(default_factory=list)
    propose: list[str] = Field(default_factory=list)
    write: list[str] = Field(default_factory=list)


class BudgetsConfig(BaseModel):
    max_agent_steps: int = 12
    max_tool_calls: int = 30
    max_tokens: int = 60000
    max_wall_clock_seconds: int = 300
    max_identical_plans: int = 2
    max_actions_per_hour: int = 3


class ApprovalsConfig(BaseModel):
    timeout_minutes: int = 10
    on_timeout: str = "escalate"


class AgentConfig(BaseModel):
    reasoning: ReasoningConfig = Field(default_factory=ReasoningConfig)
    autonomy: AutonomyConfig = Field(default_factory=AutonomyConfig)
    tools: ToolsAllowlistConfig = Field(default_factory=ToolsAllowlistConfig)
    budgets: BudgetsConfig = Field(default_factory=BudgetsConfig)
    approvals: ApprovalsConfig = Field(default_factory=ApprovalsConfig)


def load_slo_config(path: str | Path = "config/slo.yaml") -> SLOConfig:
    """Load SLO configuration from YAML."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return SLOConfig.model_validate(data)


def load_agent_config(path: str | Path = "config/agent.yaml") -> AgentConfig:
    """Load Agent & Guardrail configuration from YAML."""
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    return AgentConfig.model_validate(data)

