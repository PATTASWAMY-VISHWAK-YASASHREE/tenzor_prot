from __future__ import annotations

from dataclasses import dataclass

from services.llm_gateway.app.auth.token_manager import CopilotTokenManager
from services.llm_gateway.app.providers.base import (
    ProviderClassifyResult,
    ProviderInvocationError,
)
from services.llm_gateway.app.providers.deterministic import DeterministicProvider


@dataclass(frozen=True)
class CopilotProvider:
    provider_id: str
    token_manager: CopilotTokenManager
    fallback_provider: DeterministicProvider

    def classify(
        self,
        *,
        text: str,
        labels: list[str],
        model: str | None,
        system_prompt: str | None = None,
    ) -> ProviderClassifyResult:
        token_state = self.token_manager.get_access_token()
        if not token_state.access_token:
            raise ProviderInvocationError("copilot_token_unavailable")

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
