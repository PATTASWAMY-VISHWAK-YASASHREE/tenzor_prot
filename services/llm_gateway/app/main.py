import hashlib
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, Field

from contracts.events import EventType, PanVerificationCompletePayload
from services.common import (
    AuditTrail,
    enforce_request_policy,
    load_policy,
    payload_to_text,
    require_internal_api_key,
)
from services.integrations.setu import SetuClientError, verify_pan
from services.llm_gateway.app.auth.device_flow_service import (
    get_auth_status,
    poll_for_github_token,
    start_device_flow,
)
from services.llm_gateway.app.auth.device_flow_service import (
    logout as auth_logout,
)
from services.llm_gateway.app.prompts import (
    PROMPT_DELTAS,
    STABLE_CLASSIFY_PROMPT,
    PromptPolicy,
    build_system_prompt,
    load_prompt_policy,
    resolve_template,
    validate_delta,
    validate_template,
)
from services.llm_gateway.app.provider_modes import (
    LlmProviderSettings,
    LlmTestMode,
    ModelSelectionLayer,
    is_outbound_url_allowed,
    load_llm_provider_settings,
    select_model_layered,
)
from services.llm_gateway.app.providers import (
    CopilotTokenManager,
    ProviderInvocationError,
    get_deterministic_provider,
    get_provider,
)

app = FastAPI(title="llm-gateway-service", version="0.2.0")
_POLICY = load_policy(
    str(
        Path(__file__).resolve().parents[3]
        / "infra"
        / "policies"
        / "agent-governance"
        / "service-endpoints-standard.json"
    )
)
_PROMPT_POLICY_PATH = str(
    Path(__file__).resolve().parents[3]
    / "infra"
    / "policies"
    / "agent-governance"
    / "prompt-policies-v1.json"
)
_UI_TESTING_CONSOLE_PATH = (
    Path(__file__).resolve().parent / "ui" / "testing_console.html"
)
_AUDIT_TRAIL = AuditTrail()


class LlmClassifyRequest(BaseModel):
    text: str = Field(min_length=1, max_length=16_384)
    labels: list[str] = Field(default_factory=lambda: ["APPROVE", "REVIEW"], max_length=50)


class PanVerificationRequest(BaseModel):
    pan_number: str = Field(min_length=10, max_length=10)


class LlmClassifyResponse(BaseModel):
    label: str
    confidence: float = Field(ge=0.0, le=1.0)
    rationale: str


class LlmProviderMetaResponse(BaseModel):
    mode: str
    preferred_model: str
    fallback_models: list[str]
    available_models: list[str]
    selected_model: str | None
    selection_reason: str
    selected_layer: str
    copilot_base_url: str | None
    copilot_token_source: str | None
    copilot_token_ttl_seconds: int | None
    copilot_refresh_required: bool
    prompt_policy_version: str | None
    custom_prompts_enabled: bool
    strict_prompt_validation: bool
    proxy_mode: str
    proxy_url: str | None
    proxy_auth_configured: bool
    allowed_outbound_hosts: list[str]
    outbound_allowlist_enforced: bool
    copilot_base_url_allowed: bool


_COPILOT_MODES: tuple[LlmTestMode, ...] = (
    LlmTestMode.COPILOT_SDK,
    LlmTestMode.COPILOT_SDK_BYOK,
)


def _token_state_is_active() -> bool:
    token_state = CopilotTokenManager().current_state()
    if not token_state.access_token:
        return False
    if token_state.ttl_seconds is None:
        return True
    return token_state.ttl_seconds > 0


def require_llm_gateway_access(
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    try:
        require_internal_api_key(request=request, x_api_key=x_api_key)
        return
    except HTTPException:
        if _token_state_is_active():
            return
        raise HTTPException(status_code=401, detail="invalid_internal_api_key")


def _resolve_effective_copilot_base_url(
    *,
    settings: LlmProviderSettings,
    token_api_base_url: str | None,
) -> str | None:
    candidate = token_api_base_url or settings.copilot_base_url
    if not settings.enforce_outbound_allowlist:
        return candidate
    if is_outbound_url_allowed(
        url=candidate,
        allowed_hosts=settings.allowed_outbound_hosts,
    ):
        return candidate
    return None


def _load_ui_testing_console_html() -> str:
    try:
        return _UI_TESTING_CONSOLE_PATH.read_text(encoding="utf-8")
    except OSError:
        return """
<!doctype html>
<html lang=\"en\">
    <head><meta charset=\"utf-8\"><title>LLM Gateway Testing Console</title></head>
    <body>
        <h1>LLM Gateway Testing Console</h1>
        <p>UI file was not found at expected path: /services/llm_gateway/app/ui/testing_console.html</p>
    </body>
</html>
"""


def _is_outbound_policy_blocked(settings: LlmProviderSettings) -> bool:
    if settings.mode not in _COPILOT_MODES or not settings.enforce_outbound_allowlist:
        return False

    token_state = CopilotTokenManager(
        enterprise_domain=settings.copilot_enterprise_domain,
    ).current_state()
    effective_copilot_base_url = token_state.api_base_url or settings.copilot_base_url
    return not is_outbound_url_allowed(
        url=effective_copilot_base_url,
        allowed_hosts=settings.allowed_outbound_hosts,
    )


def _build_classify_metadata_tokens(
    *,
    provider_selection_layer: ModelSelectionLayer,
    prompt_policy_version: str | None,
    prompt_template_used: str | None,
    prompt_delta_hash: str | None,
    outbound_policy_blocked: bool,
) -> list[str]:
    metadata_tokens: list[str] = []
    if provider_selection_layer != ModelSelectionLayer.BASE:
        metadata_tokens.append(f"selection_layer={provider_selection_layer.value}")
    if prompt_policy_version:
        metadata_tokens.append(f"prompt_policy={prompt_policy_version}")
    if prompt_template_used:
        metadata_tokens.append(f"prompt_template={prompt_template_used}")
    if prompt_delta_hash:
        metadata_tokens.append(f"prompt_delta_sha256={prompt_delta_hash}")
    if outbound_policy_blocked:
        metadata_tokens.append("outbound_policy=blocked")
    return metadata_tokens


def _load_prompt_policy_for_settings(
    settings: LlmProviderSettings,
) -> PromptPolicy | None:
    try:
        return load_prompt_policy(
            _PROMPT_POLICY_PATH,
            expected_version=settings.prompt_policy_version,
        )
    except ValueError:
        return None


def _prompt_policy_error(reason: str) -> None:
    raise HTTPException(
        status_code=400,
        detail=f"invalid_prompt_configuration:{reason}",
    )


def _base_prompt_resolution(
    policy_version: str | None,
) -> tuple[str, str | None, None, None]:
    return (
        build_system_prompt(STABLE_CLASSIFY_PROMPT),
        policy_version,
        None,
        None,
    )


def _resolve_template_component(
    *,
    template_name: str | None,
    labels: list[str],
    strict_prompt_validation: bool,
) -> tuple[str | None, str | None]:
    if not template_name:
        return None, None
    try:
        return resolve_template(template_name, {"labels": ",".join(labels)}), template_name
    except ValueError as exc:
        if strict_prompt_validation:
            _prompt_policy_error(str(exc))
        return None, None


def _resolve_delta_component(
    *,
    delta_id: str | None,
    strict_prompt_validation: bool,
) -> tuple[str | None, str | None]:
    if not delta_id:
        return None, None

    delta_text = PROMPT_DELTAS.get(delta_id)
    if delta_text is None:
        if strict_prompt_validation:
            _prompt_policy_error(f"unknown_delta:{delta_id}")
        return None, None

    delta_hash = hashlib.sha256(delta_id.encode("utf-8")).hexdigest()
    return delta_text, delta_hash


def _resolve_custom_system_prompt(
    *,
    settings: LlmProviderSettings,
    labels: list[str],
    prompt_delta: str | None,
    prompt_template: str | None,
) -> tuple[str | None, str | None, str | None, str | None]:
    if not settings.enable_custom_prompts:
        return None, settings.prompt_policy_version, None, None

    delta_id = prompt_delta.strip() if prompt_delta else None
    template_name = prompt_template.strip() if prompt_template else None

    if not delta_id and not template_name:
        return None, settings.prompt_policy_version, None, None

    policy = _load_prompt_policy_for_settings(settings)
    policy_version = policy.version if policy is not None else settings.prompt_policy_version

    delta_validation = validate_delta(delta_id, policy)
    template_validation = validate_template(template_name, policy)
    validation_reasons = [
        reason
        for reason in (delta_validation.reason, template_validation.reason)
        if reason
    ]

    if (
        not delta_validation.valid or not template_validation.valid
    ) and settings.strict_prompt_validation:
        reason_fragment = ",".join(validation_reasons) if validation_reasons else "unknown"
        _prompt_policy_error(reason_fragment)

    if not delta_validation.valid or not template_validation.valid:
        return _base_prompt_resolution(policy_version)

    resolved_template_text, resolved_template_name = _resolve_template_component(
        template_name=template_name,
        labels=labels,
        strict_prompt_validation=settings.strict_prompt_validation,
    )
    resolved_delta_text, delta_hash = _resolve_delta_component(
        delta_id=delta_id,
        strict_prompt_validation=settings.strict_prompt_validation,
    )

    if resolved_template_text is None and resolved_delta_text is None:
        return _base_prompt_resolution(policy_version)

    return (
        build_system_prompt(
            STABLE_CLASSIFY_PROMPT,
            delta=resolved_delta_text,
            template=resolved_template_text,
        ),
        policy_version,
        resolved_template_name,
        delta_hash,
    )


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "llm_gateway", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "llm_gateway",
        "domain": "llm-routing-and-classification",
        "sprint": "2",
        "governance_profile": _POLICY.profile,
    }


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/ui/llm-testing-console")


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)


# ---------------------------------------------------------------------------
# Auth endpoints — GitHub Device Flow + Copilot token exchange
# ---------------------------------------------------------------------------


class DeviceFlowStartResponse(BaseModel):
    device_code: str
    user_code: str
    verification_uri: str
    interval: int
    expires_in: int


class DeviceFlowPollRequest(BaseModel):
    device_code: str
    interval: int = 5


class DeviceFlowPollResponse(BaseModel):
    completed: bool
    copilot_token_set: bool = False
    error: str | None = None
    continue_polling: bool = False
    next_interval_seconds: int = 5


class AuthStatusResponse(BaseModel):
    is_authenticated: bool
    token_source: str | None = None
    ttl_seconds: int | None = None
    api_base_url: str | None = None


@app.post("/v1/auth/device-flow/start")
async def auth_device_flow_start() -> DeviceFlowStartResponse:
    try:
        result = await start_device_flow()
        return DeviceFlowStartResponse(
            device_code=result.device_code,
            user_code=result.user_code,
            verification_uri=result.verification_uri,
            interval=result.interval,
            expires_in=result.expires_in,
        )
    except ValueError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"github_device_flow_error: {exc}",
        ) from exc


@app.post("/v1/auth/device-flow/poll")
async def auth_device_flow_poll(
    body: DeviceFlowPollRequest,
) -> DeviceFlowPollResponse:
    result = await poll_for_github_token(
        device_code=body.device_code,
        interval=body.interval,
    )
    return DeviceFlowPollResponse(
        completed=result.completed,
        copilot_token_set=result.copilot_token is not None,
        error=result.error,
        continue_polling=result.continue_polling,
        next_interval_seconds=result.next_interval_seconds,
    )


@app.get("/v1/auth/status")
def auth_status() -> AuthStatusResponse:
    status = get_auth_status()
    return AuthStatusResponse(
        is_authenticated=status.is_authenticated,
        token_source=status.token_source,
        ttl_seconds=status.ttl_seconds,
        api_base_url=status.api_base_url,
    )


@app.post("/v1/auth/logout")
def auth_do_logout() -> dict[str, str]:
    auth_logout()
    return {"status": "logged_out"}


@app.get(
    "/ui/llm-testing-console",
    response_class=HTMLResponse,
    include_in_schema=False,
)
def llm_testing_console() -> HTMLResponse:
    return HTMLResponse(content=_load_ui_testing_console_html())


@app.get("/v1/llm/provider-meta")
def provider_meta(
    _: Annotated[None, Depends(require_llm_gateway_access)],
) -> LlmProviderMetaResponse:
    settings = load_llm_provider_settings()
    selection = select_model_layered(settings)
    token_state = CopilotTokenManager(
        enterprise_domain=settings.copilot_enterprise_domain,
    ).current_state()
    effective_copilot_base_url = _resolve_effective_copilot_base_url(
        settings=settings,
        token_api_base_url=token_state.api_base_url,
    )
    return LlmProviderMetaResponse(
        mode=settings.mode.value,
        preferred_model=settings.preferred_model,
        fallback_models=list(settings.fallback_models),
        available_models=list(settings.available_models),
        selected_model=selection.selected_model,
        selection_reason=selection.selection_reason,
        selected_layer=selection.selection_layer.value,
        copilot_base_url=effective_copilot_base_url,
        copilot_token_source=token_state.source,
        copilot_token_ttl_seconds=token_state.ttl_seconds,
        copilot_refresh_required=token_state.refresh_required,
        prompt_policy_version=settings.prompt_policy_version,
        custom_prompts_enabled=settings.enable_custom_prompts,
        strict_prompt_validation=settings.strict_prompt_validation,
        proxy_mode=settings.proxy_mode.value,
        proxy_url=settings.proxy_url,
        proxy_auth_configured=settings.proxy_auth_token_present,
        allowed_outbound_hosts=list(settings.allowed_outbound_hosts),
        outbound_allowlist_enforced=settings.enforce_outbound_allowlist,
        copilot_base_url_allowed=settings.copilot_base_url_allowed,
    )


@app.post(
    "/v1/llm/classify",
    responses={400: {"description": "Invalid prompt configuration"}},
)
def classify_text(
    request: LlmClassifyRequest,
    _: Annotated[None, Depends(require_llm_gateway_access)],
    model_override: Annotated[str | None, Query(min_length=1, max_length=256)] = None,
    scoped_model: Annotated[str | None, Query(min_length=1, max_length=256)] = None,
    prompt_delta: Annotated[str | None, Query(min_length=1, max_length=128)] = None,
    prompt_template: Annotated[str | None, Query(min_length=1, max_length=128)] = None,
) -> LlmClassifyResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="llm_gateway.classify",
        content=payload_to_text(
            {
                **request.model_dump(),
                "model_override": model_override,
                "scoped_model": scoped_model,
                "prompt_delta": prompt_delta,
                "prompt_template": prompt_template,
            }
        ),
        service="llm_gateway",
        audit_trail=_AUDIT_TRAIL,
    )
    provider_settings = load_llm_provider_settings()
    provider_selection = select_model_layered(
        provider_settings,
        model_override=model_override,
        scoped_model=scoped_model,
        saved_default_model=provider_settings.saved_default_model,
    )
    outbound_policy_blocked = _is_outbound_policy_blocked(provider_settings)

    model_fragment = provider_selection.selected_model or provider_settings.preferred_model
    custom_system_prompt, prompt_policy_version, prompt_template_used, prompt_delta_hash = (
        _resolve_custom_system_prompt(
            settings=provider_settings,
            labels=request.labels,
            prompt_delta=prompt_delta,
            prompt_template=prompt_template,
        )
    )

    classify_kwargs = {
        "text": request.text,
        "labels": request.labels,
        "model": model_fragment,
    }
    if custom_system_prompt is not None:
        classify_kwargs["system_prompt"] = custom_system_prompt

    provider = get_provider(provider_settings)
    try:
        if outbound_policy_blocked:
            raise ProviderInvocationError("copilot_base_url_blocked_by_allowlist")
        provider_result = provider.classify(**classify_kwargs)
    except ProviderInvocationError:
        provider_result = get_deterministic_provider().classify(**classify_kwargs)

    deterministic_rationale = provider_result.rationale
    rationale = deterministic_rationale
    if provider_settings.mode != LlmTestMode.DETERMINISTIC:
        metadata_tokens = _build_classify_metadata_tokens(
            provider_selection_layer=provider_selection.selection_layer,
            prompt_policy_version=prompt_policy_version,
            prompt_template_used=prompt_template_used,
            prompt_delta_hash=prompt_delta_hash,
            outbound_policy_blocked=outbound_policy_blocked,
        )
        if metadata_tokens:
            deterministic_rationale = "|".join([*metadata_tokens, deterministic_rationale])

        rationale = (
            f"{provider_settings.mode.value}:"
            f"{provider_selection.selection_reason}:"
            f"{model_fragment}|{deterministic_rationale}"
        )

    return LlmClassifyResponse(
        label=provider_result.label,
        confidence=provider_result.confidence,
        rationale=rationale,
    )


@app.post(
    "/v1/kyc/pan/verify",
    responses={400: {"description": "Invalid PAN or API Failure"}},
)
async def kyc_verify_pan(
    request: PanVerificationRequest,
    _: Annotated[None, Depends(require_llm_gateway_access)],
) -> PanVerificationCompletePayload:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="kyc.verify_pan",
        content=payload_to_text(request.model_dump()),
        service="llm_gateway",
        audit_trail=_AUDIT_TRAIL,
    )
    try:
        payload = await verify_pan(request.pan_number)
        return payload
    except SetuClientError as e:
        raise HTTPException(status_code=400, detail=str(e))
