import pytest
from fastapi.testclient import TestClient

from services.llm_gateway.app.main import app
from services.llm_gateway.app.provider_modes import (
    LlmProviderSettings,
    LlmTestMode,
    ModelSelectionLayer,
    ProxyMode,
    is_outbound_url_allowed,
    load_llm_provider_settings,
    parse_test_mode,
    resolve_copilot_api_base_url,
    select_model,
    select_model_layered,
)
from services.llm_gateway.app.providers import ProviderInvocationError
from services.llm_gateway.app.providers.registry import (
    get_deterministic_provider,
    get_provider,
)

_AUTH_HEADERS = {"X-API-Key": "internal-api-key-test"}
client = TestClient(app)


def test_parse_test_mode_defaults_on_invalid_value_issue_na() -> None:
    assert parse_test_mode("unsupported") == LlmTestMode.DETERMINISTIC
    assert parse_test_mode("copilot-sdk") == LlmTestMode.COPILOT_SDK


def test_resolve_copilot_api_base_url_from_proxy_ep_issue_na() -> None:
    token = "tid=abc;exp=123;proxy-ep=proxy.individual.githubcopilot.com;foo=bar"
    assert (
        resolve_copilot_api_base_url(
            token,
            explicit_base_url=None,
            enterprise_domain=None,
        )
        == "https://api.individual.githubcopilot.com"
    )


def test_select_model_prefers_fallback_when_preferred_unavailable_issue_na() -> None:
    settings = LlmProviderSettings(
        mode=LlmTestMode.COPILOT_SDK,
        preferred_model="gpt-5-mini",
        fallback_models=("gpt-4.1", "gpt-4o"),
        available_models=("gpt-4o",),
        copilot_base_url=None,
        copilot_enterprise_domain=None,
    )
    selection = select_model(settings)
    assert selection.selected_model == "gpt-4o"
    assert selection.selection_reason == "preferred_model_unavailable_fallback"


def test_provider_meta_endpoint_reflects_runtime_selection_issue_na(
    monkeypatch,
) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "gpt-4.1,gpt-4o")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-4o")
    monkeypatch.setenv(
        "COPILOT_GITHUB_TOKEN",
        "tid=abc;exp=123;proxy-ep=proxy.individual.githubcopilot.com;foo=bar",
    )

    response = client.get("/v1/llm/provider-meta", headers=_AUTH_HEADERS)

    assert response.status_code == 200
    payload = response.json()
    assert payload["mode"] == "copilot_sdk"
    assert payload["preferred_model"] == "gpt-5-mini"
    assert payload["selected_model"] == "gpt-4o"
    assert payload["selection_reason"] == "preferred_model_unavailable_fallback"
    assert payload["copilot_base_url"] == "https://api.individual.githubcopilot.com"
    assert payload["copilot_token_source"] == "COPILOT_GITHUB_TOKEN"
    assert payload["copilot_refresh_required"] is True
    assert isinstance(payload["copilot_token_ttl_seconds"], int)
    assert payload["proxy_mode"] == "disabled"
    assert payload["proxy_url"] is None
    assert payload["proxy_auth_configured"] is False
    assert payload["allowed_outbound_hosts"] == []
    assert payload["outbound_allowlist_enforced"] is False
    assert payload["copilot_base_url_allowed"] is True


def test_classify_in_provider_mode_includes_selection_rationale_issue_na(
    monkeypatch,
) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "gpt-4.1,gpt-4o")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-4o")

    response = client.post(
        "/v1/llm/classify",
        json={"text": "we should disapprove this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "REVIEW"
    assert payload["rationale"].startswith(
        "copilot_sdk:preferred_model_unavailable_fallback:gpt-4o|"
    )
    assert payload["rationale"].endswith("default-fallback")


def test_provider_registry_selects_by_mode_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "deterministic")
    deterministic_settings = load_llm_provider_settings()
    deterministic_provider = get_provider(deterministic_settings)
    assert deterministic_provider.provider_id == get_deterministic_provider().provider_id

    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    copilot_settings = load_llm_provider_settings()
    copilot_provider = get_provider(copilot_settings)
    assert copilot_provider.provider_id == "copilot_sdk"


def test_classify_falls_back_when_provider_invocation_fails_issue_na(
    monkeypatch,
) -> None:
    class BrokenProvider:
        provider_id = "broken"

        def classify(self, *, text: str, labels: list[str], model: str | None):
            raise ProviderInvocationError("provider_unavailable")

    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "gpt-4.1,gpt-4o")
    monkeypatch.setattr(
        "services.llm_gateway.app.main.get_provider",
        lambda _: BrokenProvider(),
    )

    response = client.post(
        "/v1/llm/classify",
        json={"text": "we should disapprove this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "REVIEW"
    assert payload["confidence"] == pytest.approx(0.7)
    assert payload["rationale"].startswith("copilot_sdk:")
    assert payload["rationale"].endswith("default-fallback")


def test_select_model_layered_prefers_override_issue_na() -> None:
    settings = LlmProviderSettings(
        mode=LlmTestMode.COPILOT_SDK,
        preferred_model="gpt-5-mini",
        fallback_models=("gpt-4.1", "gpt-4o"),
        available_models=("gpt-5-mini", "gpt-4o"),
        copilot_base_url=None,
        copilot_enterprise_domain=None,
    )

    selection = select_model_layered(
        settings,
        model_override="gpt-4o",
        scoped_model="gpt-5-mini",
        saved_default_model="gpt-5-mini",
    )

    assert selection.selected_model == "gpt-4o"
    assert selection.selection_reason == "model_override_selected"
    assert selection.selection_layer == ModelSelectionLayer.OVERRIDE


def test_select_model_layered_uses_base_when_no_layers_issue_na() -> None:
    settings = LlmProviderSettings(
        mode=LlmTestMode.COPILOT_SDK,
        preferred_model="gpt-5-mini",
        fallback_models=("gpt-4.1", "gpt-4o"),
        available_models=("gpt-4o",),
        copilot_base_url=None,
        copilot_enterprise_domain=None,
    )

    base_selection = select_model(settings)
    layered_selection = select_model_layered(settings)

    assert layered_selection == base_selection
    assert layered_selection.selection_layer == ModelSelectionLayer.BASE


def test_classify_uses_model_override_with_metadata_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-5-mini,gpt-4o")

    response = client.post(
        "/v1/llm/classify?model_override=gpt-4o",
        json={"text": "please approve this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "APPROVE"
    assert "selection_layer=override" in payload["rationale"]


def test_load_provider_settings_parses_proxy_and_allowlist_issue_na() -> None:
    settings = load_llm_provider_settings(
        {
            "LLM_TEST_MODE": "copilot_sdk",
            "LLM_PROXY_MODE": "server",
            "LLM_PROXY_URL": "https://proxy.example.internal",
            "LLM_PROXY_AUTH_TOKEN": "redacted-token",
            "LLM_ALLOWED_OUTBOUND_HOSTS": "api.individual.githubcopilot.com,github.com",
            "LLM_ENFORCE_OUTBOUND_ALLOWLIST": "true",
        }
    )

    assert settings.proxy_mode == ProxyMode.SERVER
    assert settings.proxy_url == "https://proxy.example.internal"
    assert settings.proxy_auth_token_present is True
    assert settings.allowed_outbound_hosts == (
        "api.individual.githubcopilot.com",
        "github.com",
    )
    assert settings.enforce_outbound_allowlist is True


def test_load_provider_settings_blocks_disallowed_base_url_issue_na() -> None:
    settings = load_llm_provider_settings(
        {
            "LLM_TEST_MODE": "copilot_sdk",
            "COPILOT_BASE_URL": "https://api.evil.example.org",
            "LLM_ALLOWED_OUTBOUND_HOSTS": "api.individual.githubcopilot.com",
            "LLM_ENFORCE_OUTBOUND_ALLOWLIST": "true",
        }
    )

    assert settings.copilot_base_url is None
    assert settings.copilot_base_url_allowed is False


def test_is_outbound_url_allowed_supports_subdomains_issue_na() -> None:
    allowed_hosts = ("githubcopilot.com",)

    assert (
        is_outbound_url_allowed(
            url="https://api.individual.githubcopilot.com",
            allowed_hosts=allowed_hosts,
        )
        is True
    )
    assert (
        is_outbound_url_allowed(
            url="https://api.evil.example.org",
            allowed_hosts=allowed_hosts,
        )
        is False
    )


def test_classify_falls_back_when_outbound_policy_blocks_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-5-mini,gpt-4o")
    monkeypatch.setenv(
        "COPILOT_GITHUB_TOKEN",
        "tid=abc;exp=9999999999;proxy-ep=proxy.evil.example.org;foo=bar",
    )
    monkeypatch.setenv("LLM_ALLOWED_OUTBOUND_HOSTS", "api.individual.githubcopilot.com")
    monkeypatch.setenv("LLM_ENFORCE_OUTBOUND_ALLOWLIST", "true")

    response = client.post(
        "/v1/llm/classify",
        json={"text": "please approve this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "APPROVE"
    assert "outbound_policy=blocked" in payload["rationale"]


def test_provider_meta_allows_copilot_token_without_internal_key_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv(
        "COPILOT_GITHUB_TOKEN",
        "tid=abc;exp=9999999999;proxy-ep=proxy.individual.githubcopilot.com;foo=bar",
    )

    response = client.get("/v1/llm/provider-meta")

    assert response.status_code == 200
    payload = response.json()
    assert payload["copilot_token_source"] == "COPILOT_GITHUB_TOKEN"


def test_classify_allows_copilot_token_without_internal_key_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-5-mini,gpt-4o")
    monkeypatch.setenv(
        "COPILOT_GITHUB_TOKEN",
        "tid=abc;exp=9999999999;proxy-ep=proxy.individual.githubcopilot.com;foo=bar",
    )

    response = client.post(
        "/v1/llm/classify",
        json={"text": "please approve this case", "labels": ["APPROVE", "REVIEW"]},
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "APPROVE"


def test_classify_requires_auth_when_no_key_and_no_token_issue_na(monkeypatch) -> None:
    monkeypatch.delenv("COPILOT_GITHUB_TOKEN", raising=False)
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    response = client.post(
        "/v1/llm/classify",
        json={"text": "please approve this case", "labels": ["APPROVE", "REVIEW"]},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "invalid_internal_api_key"