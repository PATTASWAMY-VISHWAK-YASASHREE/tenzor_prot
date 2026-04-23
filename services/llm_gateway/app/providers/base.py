from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ProviderClassifyResult:
    label: str
    confidence: float
    rationale: str
    provider: str
    model: str | None


class ProviderInvocationError(RuntimeError):
    """Raised when provider invocation fails and a fallback path is required."""


class LlmProvider(Protocol):
    provider_id: str

    def classify(
        self,
        *,
        text: str,
        labels: list[str],
        model: str | None,
        system_prompt: str | None = None,
    ) -> ProviderClassifyResult:
        """Classify input text into one of the provided labels."""
