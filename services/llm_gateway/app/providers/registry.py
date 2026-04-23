from __future__ import annotations

from services.llm_gateway.app.auth.token_manager import CopilotTokenManager
from services.llm_gateway.app.provider_modes import LlmProviderSettings, LlmTestMode
from services.llm_gateway.app.providers.base import LlmProvider
from services.llm_gateway.app.providers.copilot import CopilotProvider
from services.llm_gateway.app.providers.deterministic import (
    DeterministicProvider,
    ModeStubProvider,
)

_DETERMINISTIC_PROVIDER = DeterministicProvider()


def get_deterministic_provider() -> DeterministicProvider:
    return _DETERMINISTIC_PROVIDER


def get_provider(settings: LlmProviderSettings) -> LlmProvider:
    if settings.mode == LlmTestMode.DETERMINISTIC:
        return _DETERMINISTIC_PROVIDER

    if settings.mode in (LlmTestMode.COPILOT_SDK, LlmTestMode.COPILOT_SDK_BYOK):
        return CopilotProvider(
            provider_id=settings.mode.value,
            token_manager=CopilotTokenManager(
                enterprise_domain=settings.copilot_enterprise_domain,
            ),
            fallback_provider=_DETERMINISTIC_PROVIDER,
        )

    return ModeStubProvider(
        mode=settings.mode.value,
        fallback_provider=_DETERMINISTIC_PROVIDER,
    )
