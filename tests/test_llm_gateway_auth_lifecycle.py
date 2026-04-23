import time

import pytest

from services.llm_gateway.app.auth.copilot_token import parse_copilot_token
from services.llm_gateway.app.auth.token_manager import CopilotTokenManager
from services.llm_gateway.app.auth.token_refresher import LockedTokenRefresher
from services.llm_gateway.app.providers import ProviderInvocationError
from services.llm_gateway.app.providers.copilot import CopilotProvider
from services.llm_gateway.app.providers.deterministic import DeterministicProvider


def _build_token(*, exp: int, proxy_endpoint: str = "proxy.individual.githubcopilot.com") -> str:
    return f"tid=test;exp={exp};proxy-ep={proxy_endpoint};foo=bar"


def test_parse_copilot_token_extracts_proxy_and_expiry_issue_na() -> None:
    now = int(time.time())
    token = _build_token(exp=now + 900)

    metadata = parse_copilot_token(token)

    assert metadata.proxy_endpoint == "proxy.individual.githubcopilot.com"
    assert metadata.api_base_url == "https://api.individual.githubcopilot.com"
    assert metadata.expires_at_epoch_seconds == now + 900
    assert isinstance(metadata.ttl_seconds(), int)


def test_copilot_token_manager_prefers_copilot_env_priority_issue_na() -> None:
    now = int(time.time())
    env = {
        "GITHUB_TOKEN": _build_token(exp=now + 500),
        "GH_TOKEN": _build_token(exp=now + 600),
        "COPILOT_GITHUB_TOKEN": _build_token(exp=now + 700),
    }
    manager = CopilotTokenManager(environ=env)

    state = manager.current_state()

    assert state.source == "COPILOT_GITHUB_TOKEN"
    assert state.access_token == env["COPILOT_GITHUB_TOKEN"]


def test_copilot_token_manager_marks_refresh_required_on_margin_issue_na() -> None:
    now = int(time.time())
    env = {
        "COPILOT_GITHUB_TOKEN": _build_token(exp=now + 120),
        "LLM_TOKEN_REFRESH_MARGIN_SECS": "300",
    }
    manager = CopilotTokenManager(environ=env)

    state = manager.current_state()

    assert state.refresh_required is True
    assert state.ttl_seconds is not None
    assert state.ttl_seconds <= 120


def test_copilot_token_manager_refreshes_with_lock_issue_na() -> None:
    now = int(time.time())
    old_token = _build_token(exp=now - 10)
    refreshed_token = _build_token(exp=now + 900)
    env: dict[str, str] = {
        "GH_TOKEN": old_token,
        "LLM_TOKEN_REFRESH_MARGIN_SECS": "300",
    }

    manager = CopilotTokenManager(
        environ=env,
        refresher=LockedTokenRefresher(lambda _: refreshed_token),
    )

    state = manager.get_access_token()

    assert state.access_token == refreshed_token
    assert env["GH_TOKEN"] == refreshed_token
    assert state.refresh_required is False


def test_copilot_provider_raises_when_token_missing_issue_na() -> None:
    provider = CopilotProvider(
        provider_id="copilot_sdk",
        token_manager=CopilotTokenManager(environ={}),
        fallback_provider=DeterministicProvider(),
    )

    with pytest.raises(ProviderInvocationError):
        provider.classify(
            text="approve this case",
            labels=["APPROVE", "REVIEW"],
            model="gpt-5-mini",
        )
