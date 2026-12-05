"""Outbound LLM adapter: supports local Ollama and free-tier Gemini / OpenAI-compatible APIs."""
from __future__ import annotations

import os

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


def call_llm(prompt: str, agent_config: AgentConfig) -> str:
    """Dispatch to configured free LLM provider (ollama | gemini | groq | openrouter | openai_compatible).

    Raises cleanly on missing keys or HTTP/network errors so the bounded agent circuit breaker
    falls back to the deterministic rules engine without crashing.
    """
    provider = os.getenv("LLM_PROVIDER", agent_config.reasoning.llm.provider).strip().lower()
    env_model = os.getenv("LLM_MODEL", "").strip()
    model = env_model if (env_model and env_model != "CHANGE_ME") else agent_config.reasoning.llm.model
    endpoint = os.getenv("LLM_ENDPOINT", agent_config.reasoning.llm.endpoint).strip().rstrip("/")
    timeout = agent_config.reasoning.llm.timeout_seconds

    if provider == "ollama":
        if endpoint == agent_config.reasoning.llm.endpoint.rstrip("/") and model == agent_config.reasoning.llm.model:
            return call_ollama(prompt, agent_config)
        with httpx.Client(timeout=timeout) as client:
            r = client.post(
                f"{endpoint}/api/generate",
                json={"model": model, "prompt": prompt, "stream": False, "format": "json"},
            )
            r.raise_for_status()
            return r.json().get("response", "{}")

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY")
        if not api_key or api_key == "CHANGE_ME":
            raise RuntimeError("GEMINI_API_KEY / LLM_API_KEY is not configured")
        gemini_model = model if "gemini" in model else "gemini-2.0-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{gemini_model}:generateContent"
        with httpx.Client(timeout=timeout) as client:
            r = client.post(
                url,
                params={"key": api_key},
                json={
                    "contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"responseMimeType": "application/json"},
                },
            )
            r.raise_for_status()
            candidates = r.json().get("candidates", [])
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            return parts[0].get("text", "{}") if parts else "{}"

    if provider in ("groq", "openrouter", "openai_compatible"):
        api_key = os.getenv("LLM_API_KEY") or os.getenv("GROQ_API_KEY")
        if not api_key or api_key == "CHANGE_ME":
            raise RuntimeError(f"LLM_API_KEY is not configured for provider '{provider}'")
        default_ep = (
            "https://api.groq.com/openai/v1"
            if provider == "groq"
            else ("https://openrouter.ai/api/v1" if provider == "openrouter" else endpoint)
        )
        base_ep = endpoint if ("http" in endpoint and "localhost" not in endpoint) else default_ep
        with httpx.Client(timeout=timeout) as client:
            r = client.post(
                f"{base_ep.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
            )
            r.raise_for_status()
            choices = r.json().get("choices", [])
            return choices[0].get("message", {}).get("content", "{}") if choices else "{}"

    raise RuntimeError(f"Unsupported LLM provider '{provider}'")

