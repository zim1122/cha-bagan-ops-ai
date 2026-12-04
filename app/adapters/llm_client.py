"""Outbound LLM adapter (Ollama / local HTTP endpoint)."""
from __future__ import annotations

import httpx

from app.domain.config import AgentConfig


def call_ollama(prompt: str, agent_config: AgentConfig) -> str:
    """Call local Ollama endpoint; raises on network/timeout so circuit breaker can fall back."""
    endpoint = agent_config.reasoning.llm.endpoint.rstrip("/")
    model = agent_config.reasoning.llm.model
    timeout = agent_config.reasoning.llm.timeout_seconds
    with httpx.Client(timeout=timeout) as client:
        r = client.post(
            f"{endpoint}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False, "format": "json"},
        )
        r.raise_for_status()
        return r.json().get("response", "{}")

