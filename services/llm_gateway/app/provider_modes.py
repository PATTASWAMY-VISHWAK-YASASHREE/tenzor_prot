from __future__ import annotations

import os
import re
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from urllib.parse import urlparse


class LlmTestMode(StrEnum):
    DETERMINISTIC = "deterministic"
    VSCODE = "vscode"
    COPILOT_SDK = "copilot_sdk"
    COPILOT_SDK_BYOK = "copilot_sdk_byok"


class ProxyMode(StrEnum):
    DISABLED = "disabled"
    BROWSER = "browser"
    SERVER = "server"


class ModelSelectionLayer(StrEnum):
    BASE = "base"
    OVERRIDE = "override"
    SCOPED = "scoped"
    SAVED_DEFAULT = "saved_default"


@dataclass(frozen=True)
class LlmProviderSettings:
    mode: LlmTestMode
    preferred_model: str
    fallback_models: tuple[str, ...]
    available_models: tuple[str, ...]
    copilot_base_url: str | None
    copilot_enterprise_domain: str | None
    saved_default_model: str | None = None
    prompt_policy_version: str | None = None
    enable_custom_prompts: bool = False
    strict_prompt_validation: bool = False
    proxy_mode: ProxyMode = ProxyMode.DISABLED
    proxy_url: str | None = None
    proxy_auth_token_present: bool = False
    allowed_outbound_hosts: tuple[str, ...] = ()
    enforce_outbound_allowlist: bool = False
    copilot_base_url_allowed: bool = True


@dataclass(frozen=True)
class ModelSelection:
    selected_model: str | None
    selection_reason: str
    selection_layer: ModelSelectionLayer = ModelSelectionLayer.BASE


def parse_test_mode(raw_value: str | None) -> LlmTestMode:
    if raw_value is None:
        return LlmTestMode.DETERMINISTIC
    normalized = raw_value.strip().lower().replace("-", "_")
    for mode in LlmTestMode:
        if mode.value == normalized:
            return mode
    return LlmTestMode.DETERMINISTIC


def _parse_csv_models(raw_value: str | None) -> tuple[str, ...]:
    if raw_value is None:
        return ()
    seen: set[str] = set()
    ordered: list[str] = []
    for token in raw_value.split(","):
        model_id = token.strip()
        if not model_id or model_id in seen:
            continue
        seen.add(model_id)
        ordered.append(model_id)
    return tuple(ordered)


def _parse_bool_flag(raw_value: str | None, *, default: bool = False) -> bool:
    if raw_value is None:
        return default
    normalized = raw_value.strip().lower()
    if not normalized:
        return default
    return normalized in {"1", "true", "yes", "on"}


def _parse_proxy_mode(raw_value: str | None) -> ProxyMode:
    if raw_value is None:
        return ProxyMode.DISABLED
    normalized = raw_value.strip().lower().replace("-", "_")
    for mode in ProxyMode:
        if mode.value == normalized:
            return mode
    return ProxyMode.DISABLED


def _normalize_model_candidate(raw_value: str | None) -> str | None:
    if raw_value is None:
        return None
    normalized = raw_value.strip()
    return normalized or None


def _normalize_host(raw_host: str) -> str | None:
    host = raw_host.strip().lower()
    return host or None


def _parse_csv_hosts(raw_value: str | None) -> tuple[str, ...]:
    if raw_value is None:
        return ()
    seen: set[str] = set()
    ordered: list[str] = []
    for token in raw_value.split(","):
        host = _normalize_host(token)
        if host is None or host in seen:
            continue
        seen.add(host)
        ordered.append(host)
    return tuple(ordered)


def _extract_hostname(raw_url: str | None) -> str | None:
    if not raw_url:
        return None
    parsed = urlparse(raw_url)
    host = parsed.hostname
    return host.lower() if host else None


def is_outbound_url_allowed(*, url: str | None, allowed_hosts: tuple[str, ...]) -> bool:
    if url is None:
        return True
    if not allowed_hosts:
        return True
    host = _extract_hostname(url)
    if host is None:
        return False
    allowed = set(allowed_hosts)
    if host in allowed:
        return True
    return any(host.endswith(f".{candidate}") for candidate in allowed)


def _model_is_available(*, candidate: str, available_models: tuple[str, ...]) -> bool:
    if not available_models:
        return True
    return candidate in set(available_models)


def resolve_copilot_api_base_url(
    access_token: str | None,
    *,
    explicit_base_url: str | None,
    enterprise_domain: str | None,
) -> str | None:
    if explicit_base_url is not None:
        explicit_base_url = explicit_base_url.strip()
        if explicit_base_url:
            return explicit_base_url

    if access_token:
        match = re.search(r"proxy-ep=([^;]+)", access_token)
        if match is not None:
            proxy_host = match.group(1).strip()
            if proxy_host:
                api_host = re.sub(r"^proxy\.", "api.", proxy_host, count=1)
                return f"https://{api_host}"

    if enterprise_domain:
        normalized_domain = enterprise_domain.strip()
        if normalized_domain:
            return f"https://copilot-api.{normalized_domain}"

    return None


def load_llm_provider_settings(
    environ: Mapping[str, str] | None = None,
) -> LlmProviderSettings:
    if environ is None:
        environ = os.environ

    mode = parse_test_mode(environ.get("LLM_TEST_MODE"))
    preferred_model = environ.get("LLM_PREFERRED_MODEL", "gpt-5-mini").strip() or "gpt-5-mini"
    fallback_models = _parse_csv_models(environ.get("LLM_FALLBACK_MODELS", "gpt-4.1,gpt-4o"))
    available_models = _parse_csv_models(environ.get("LLM_AVAILABLE_MODELS"))
    enterprise_domain = environ.get("COPILOT_ENTERPRISE_DOMAIN")
    saved_default_model = _normalize_model_candidate(
        environ.get("LLM_SAVED_DEFAULT_MODEL")
    )
    prompt_policy_version = _normalize_model_candidate(environ.get("LLM_PROMPT_POLICY"))
    enable_custom_prompts = _parse_bool_flag(
        environ.get("LLM_ENABLE_CUSTOM_PROMPTS"),
        default=False,
    )
    strict_prompt_validation = _parse_bool_flag(
        environ.get("LLM_STRICT_PROMPT_VALIDATION"),
        default=False,
    )
    proxy_mode = _parse_proxy_mode(environ.get("LLM_PROXY_MODE"))
    proxy_url = _normalize_model_candidate(environ.get("LLM_PROXY_URL"))
    proxy_auth_token = _normalize_model_candidate(environ.get("LLM_PROXY_AUTH_TOKEN"))
    allowed_outbound_hosts = _parse_csv_hosts(environ.get("LLM_ALLOWED_OUTBOUND_HOSTS"))
    enforce_outbound_allowlist = _parse_bool_flag(
        environ.get("LLM_ENFORCE_OUTBOUND_ALLOWLIST"),
        default=False,
    )
    copilot_base_url = resolve_copilot_api_base_url(
        environ.get("COPILOT_GITHUB_TOKEN")
        or environ.get("GH_TOKEN")
        or environ.get("GITHUB_TOKEN"),
        explicit_base_url=environ.get("COPILOT_BASE_URL"),
        enterprise_domain=enterprise_domain,
    )
    copilot_base_url_allowed = is_outbound_url_allowed(
        url=copilot_base_url,
        allowed_hosts=allowed_outbound_hosts,
    )
    if enforce_outbound_allowlist and not copilot_base_url_allowed:
        copilot_base_url = None

    return LlmProviderSettings(
        mode=mode,
        preferred_model=preferred_model,
        fallback_models=fallback_models,
        available_models=available_models,
        copilot_base_url=copilot_base_url,
        copilot_enterprise_domain=enterprise_domain,
        saved_default_model=saved_default_model,
        prompt_policy_version=prompt_policy_version,
        enable_custom_prompts=enable_custom_prompts,
        strict_prompt_validation=strict_prompt_validation,
        proxy_mode=proxy_mode,
        proxy_url=proxy_url,
        proxy_auth_token_present=proxy_auth_token is not None,
        allowed_outbound_hosts=allowed_outbound_hosts,
        enforce_outbound_allowlist=enforce_outbound_allowlist,
        copilot_base_url_allowed=copilot_base_url_allowed,
    )


def select_model(settings: LlmProviderSettings) -> ModelSelection:
    if settings.mode == LlmTestMode.DETERMINISTIC:
        return ModelSelection(
            selected_model=None,
            selection_reason="deterministic_mode",
            selection_layer=ModelSelectionLayer.BASE,
        )

    if not settings.available_models:
        return ModelSelection(
            selected_model=settings.preferred_model,
            selection_reason="no_runtime_model_inventory",
            selection_layer=ModelSelectionLayer.BASE,
        )

    available = set(settings.available_models)
    if settings.preferred_model in available:
        return ModelSelection(
            selected_model=settings.preferred_model,
            selection_reason="preferred_model_available",
            selection_layer=ModelSelectionLayer.BASE,
        )

    for candidate in settings.fallback_models:
        if candidate in available:
            return ModelSelection(
                selected_model=candidate,
                selection_reason="preferred_model_unavailable_fallback",
                selection_layer=ModelSelectionLayer.BASE,
            )

    return ModelSelection(
        selected_model=settings.available_models[0],
        selection_reason="fallback_to_first_available",
        selection_layer=ModelSelectionLayer.BASE,
    )


def select_model_layered(
    settings: LlmProviderSettings,
    *,
    model_override: str | None = None,
    scoped_model: str | None = None,
    saved_default_model: str | None = None,
) -> ModelSelection:
    if settings.mode == LlmTestMode.DETERMINISTIC:
        return select_model(settings)

    explicit_saved_default = _normalize_model_candidate(saved_default_model)
    layered_candidates: tuple[tuple[str | None, ModelSelectionLayer, str], ...] = (
        (model_override, ModelSelectionLayer.OVERRIDE, "model_override_selected"),
        (scoped_model, ModelSelectionLayer.SCOPED, "scoped_model_selected"),
        (
            explicit_saved_default or settings.saved_default_model,
            ModelSelectionLayer.SAVED_DEFAULT,
            "saved_default_model_selected",
        ),
    )

    for raw_candidate, layer, reason in layered_candidates:
        candidate = _normalize_model_candidate(raw_candidate)
        if candidate is None:
            continue
        if not _model_is_available(candidate=candidate, available_models=settings.available_models):
            continue
        return ModelSelection(
            selected_model=candidate,
            selection_reason=reason,
            selection_layer=layer,
        )

    return select_model(settings)