"""Model clients. OpenRouterClient talks to real models; FakeClient is for tests."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Protocol

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


@dataclass
class Completion:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    finish_reason: str = ""


class ModelClient(Protocol):
    def complete(
        self, model: str, system: str, user: str, max_tokens: int, reasoning_max_tokens: int | None = None
    ) -> Completion: ...


class OpenRouterClient:
    """Calls OpenRouter's OpenAI-compatible chat API. The key comes only from the environment."""

    def __init__(self, api_key: str | None = None, timeout: float = 180.0):
        self._key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not self._key:
            raise RuntimeError("OPENROUTER_API_KEY is not set")
        self._http = httpx.Client(timeout=timeout)

    def complete(
        self, model: str, system: str, user: str, max_tokens: int, reasoning_max_tokens: int | None = None
    ) -> Completion:
        body = {
            "model": model,
            "max_tokens": max_tokens,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "usage": {"include": True},
        }
        if reasoning_max_tokens:
            # Keeps hidden reasoning under a cap so the model has room left for its answer.
            body["reasoning"] = {"max_tokens": reasoning_max_tokens, "exclude": True}
        resp = self._http.post(
            OPENROUTER_URL,
            headers={"Authorization": f"Bearer {self._key}", "X-Title": "The Tribunal"},
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
        usage = data.get("usage") or {}
        return Completion(
            text=data["choices"][0]["message"]["content"] or "",
            model=data.get("model", model),
            input_tokens=int(usage.get("prompt_tokens", 0)),
            output_tokens=int(usage.get("completion_tokens", 0)),
            cost_usd=float(usage.get("cost", 0.0)),
            finish_reason=str(data["choices"][0].get("finish_reason") or ""),
        )


@dataclass
class FakeClient:
    """Deterministic client for tests. Records every call it receives."""

    cost_per_call: float = 0.01
    calls: list[dict] = field(default_factory=list)

    def complete(
        self, model: str, system: str, user: str, max_tokens: int, reasoning_max_tokens: int | None = None
    ) -> Completion:
        self.calls.append(
            {"model": model, "system": system, "user": user, "reasoning_max_tokens": reasoning_max_tokens}
        )
        role = system.split("You are ", 1)[-1].split(" in the Tribunal", 1)[0]
        if role.startswith("Judge"):
            text = (
                f"**Verdict:** NOT JUSTIFIED\n**Main principle:** fake principle of {role}\n"
                f"**Reasons:** fake reasons by {role}\n**Strongest objection:** fake\n**Doubt:** fake"
            )
        else:
            text = (
                f"**Position:** fake position of {role}\n**Argument:** fake\n"
                "**Strongest point against you:** fake\n**Doubt:** fake\n**Closing:** fake"
            )
        return Completion(text, model, 100, 50, self.cost_per_call, "stop")
