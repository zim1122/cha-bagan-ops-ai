"""Hexagonal reasoning port for calling external/local LLM providers."""
from __future__ import annotations

from typing import Protocol

from app.domain.config import AgentConfig


class LLMCaller(Protocol):
    def __call__(self, prompt: str, agent_config: AgentConfig) -> str: ...

