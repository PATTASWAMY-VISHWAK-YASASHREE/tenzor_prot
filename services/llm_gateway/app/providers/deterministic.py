from __future__ import annotations

import re
from dataclasses import dataclass

from services.llm_gateway.app.providers.base import ProviderClassifyResult


@dataclass(frozen=True)
class DeterministicProvider:
    provider_id: str = "deterministic"

    def classify(
        self,
        *,
        text: str,
        labels: list[str],
        model: str | None,
        system_prompt: str | None = None,
    ) -> ProviderClassifyResult:
        _ = system_prompt
        normalized_text = text.strip().lower()
        primary_label = labels[0] if labels else "APPROVE"
        secondary_label = labels[1] if len(labels) > 1 else primary_label
        selected_label = (
            primary_label
            if re.search(r"\bapprove\b", normalized_text) is not None
            else secondary_label
        )
        confidence = 0.9 if selected_label == primary_label else 0.7
        rationale = (
            "keyword-match:approve"
            if selected_label == primary_label
            else "default-fallback"
        )
        return ProviderClassifyResult(
            label=selected_label,
            confidence=confidence,
            rationale=rationale,
            provider=self.provider_id,
            model=model,
        )


@dataclass(frozen=True)
class ModeStubProvider:
    mode: str
    fallback_provider: DeterministicProvider

    @property
    def provider_id(self) -> str:
        return self.mode

    def classify(
        self,
        *,
        text: str,
        labels: list[str],
        model: str | None,
        system_prompt: str | None = None,
    ) -> ProviderClassifyResult:
        deterministic_result = self.fallback_provider.classify(
            text=text,
            labels=labels,
            model=model,
            system_prompt=system_prompt,
        )
        return ProviderClassifyResult(
            label=deterministic_result.label,
            confidence=deterministic_result.confidence,
            rationale=deterministic_result.rationale,
            provider=self.provider_id,
            model=model,
        )
