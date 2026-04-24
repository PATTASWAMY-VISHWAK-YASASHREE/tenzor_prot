"""HTTP orchestration layer for the GitHub Device Flow OAuth + Copilot token exchange.

Built on top of the existing ``device_flow.py`` polling-decision helpers.
Uses ``httpx.AsyncClient`` for all outbound calls.

Flow (matches ``badlogic/pi-mono`` ``github-copilot.ts``):
1. POST ``https://github.com/login/device/code``  → user_code + device_code
2. Poll ``POST https://github.com/login/oauth/access_token`` → GitHub access_token
3. GET ``https://api.github.com/copilot_internal/v2/token``  → Copilot token
4. Store Copilot token in ``os.environ`` so ``CopilotTokenManager`` picks it up.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field

import httpx

from services.llm_gateway.app.auth.device_flow import evaluate_poll_response

# ---------------------------------------------------------------------------
# Constants aligned with pi-mono github-copilot.ts (lines 137-142, 233)
# ---------------------------------------------------------------------------

COPILOT_HEADERS: dict[str, str] = {
    "User-Agent": "GitHubCopilotChat/0.35.0",
    "Editor-Version": "vscode/1.107.0",
    "Editor-Plugin-Version": "copilot-chat/0.35.0",
    "Copilot-Integration-Id": "vscode-chat",
}

_GITHUB_DOMAIN = "github.com"


def _get_client_id() -> str:
    return os.environ.get("GITHUB_APP_CLIENT_ID", "")


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DeviceFlowStartResult:
    device_code: str
    user_code: str
    verification_uri: str
    interval: int
    expires_in: int


@dataclass(frozen=True)
class DeviceFlowPollResult:
    completed: bool
    access_token: str | None = None
    copilot_token: str | None = None
    copilot_expires_at: int | None = None
    error: str | None = None
    continue_polling: bool = False
    next_interval_seconds: int = 5


@dataclass(frozen=True)
class AuthStatus:
    is_authenticated: bool
    token_source: str | None = None
    ttl_seconds: int | None = None
    api_base_url: str | None = None
    github_login: str | None = None


# ---------------------------------------------------------------------------
# In-memory auth state (singleton for the service process)
# ---------------------------------------------------------------------------


@dataclass
class _RuntimeAuthState:
    github_access_token: str | None = None
    copilot_token: str | None = None
    copilot_expires_at: int | None = None
    github_login: str | None = None
    _pending_device_codes: dict[str, float] = field(default_factory=dict)


_state = _RuntimeAuthState()


def get_runtime_state() -> _RuntimeAuthState:
    return _state


# ---------------------------------------------------------------------------
# 1. Start device flow
# ---------------------------------------------------------------------------


async def start_device_flow() -> DeviceFlowStartResult:
    """POST https://github.com/login/device/code — form-encoded (not JSON)."""
    client_id = _get_client_id()
    if not client_id:
        raise ValueError("GITHUB_APP_CLIENT_ID is not configured in environment")

    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.post(
            f"https://{_GITHUB_DOMAIN}/login/device/code",
            data={"client_id": client_id, "scope": "read:user"},
            headers={
                "Accept": "application/json",
                "User-Agent": "GitHubCopilotChat/0.35.0",
            },
        )
        resp.raise_for_status()
        body = resp.json()

    result = DeviceFlowStartResult(
        device_code=body["device_code"],
        user_code=body["user_code"],
        verification_uri=body["verification_uri"],
        interval=int(body.get("interval", 5)),
        expires_in=int(body.get("expires_in", 900)),
    )
    _state._pending_device_codes[result.device_code] = time.time() + result.expires_in
    return result


# ---------------------------------------------------------------------------
# 2. Poll for GitHub access token
# ---------------------------------------------------------------------------


async def poll_for_github_token(
    device_code: str,
    interval: int = 5,
) -> DeviceFlowPollResult:
    """POST https://github.com/login/oauth/access_token — form-encoded.

    Uses existing ``evaluate_poll_response`` from ``device_flow.py`` for
    interval / continue-polling decisions.
    """
    client_id = _get_client_id()

    async with httpx.AsyncClient(timeout=15.0) as client:
        try:
            resp = await client.post(
                f"https://{_GITHUB_DOMAIN}/login/oauth/access_token",
                data={
                    "client_id": client_id,
                    "device_code": device_code,
                    "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
                },
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/x-www-form-urlencoded",
                    "User-Agent": "GitHubCopilotChat/0.35.0",
                },
            )
            resp.raise_for_status()
            body = resp.json()
        except httpx.TimeoutException:
            decision = evaluate_poll_response(
                previous_interval_seconds=interval,
                connection_timed_out=True,
            )
            return DeviceFlowPollResult(
                completed=False,
                continue_polling=decision.continue_polling,
                next_interval_seconds=decision.next_interval_seconds,
                error="connection_timeout",
            )

    # Success path — GitHub returned an access_token
    if "access_token" in body:
        github_access_token = body["access_token"]
        _state.github_access_token = github_access_token

        # Immediately exchange for Copilot token
        try:
            copilot_result = await exchange_for_copilot_token(github_access_token)
            return DeviceFlowPollResult(
                completed=True,
                access_token=github_access_token,
                copilot_token=copilot_result.get("token"),
                copilot_expires_at=copilot_result.get("expires_at"),
            )
        except Exception as exc:
            return DeviceFlowPollResult(
                completed=True,
                access_token=github_access_token,
                error=f"copilot_token_exchange_failed: {exc}",
            )

    # Error path — evaluate polling decision
    error_code = body.get("error")
    decision = evaluate_poll_response(
        previous_interval_seconds=interval,
        device_interval_seconds=body.get("interval"),
        error_code=error_code,
    )
    return DeviceFlowPollResult(
        completed=False,
        continue_polling=decision.continue_polling,
        next_interval_seconds=decision.next_interval_seconds,
        error=error_code,
    )


# ---------------------------------------------------------------------------
# 3. Exchange GitHub access token for Copilot token
# ---------------------------------------------------------------------------


async def exchange_for_copilot_token(
    github_access_token: str,
) -> dict[str, object]:
    """GET https://api.github.com/copilot_internal/v2/token

    Note: pi-mono uses GET (no method specified → fetch default).
    Headers include COPILOT_HEADERS + Authorization.
    Response shape: ``{ token, expires_at }``.
    """
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"https://api.{_GITHUB_DOMAIN}/copilot_internal/v2/token",
            headers={
                "Accept": "application/json",
                "Authorization": f"Bearer {github_access_token}",
                **COPILOT_HEADERS,
            },
        )
        resp.raise_for_status()
        body = resp.json()

    copilot_token = body.get("token")
    expires_at = body.get("expires_at")

    if not isinstance(copilot_token, str) or not copilot_token:
        raise ValueError(f"Invalid Copilot token response: {body}")

    # Store in runtime state and env var for CopilotTokenManager
    _state.copilot_token = copilot_token
    _state.copilot_expires_at = int(expires_at) if expires_at else None
    os.environ["COPILOT_GITHUB_TOKEN"] = copilot_token

    return {"token": copilot_token, "expires_at": expires_at}


# ---------------------------------------------------------------------------
# 4. Auth status + logout
# ---------------------------------------------------------------------------


def get_auth_status() -> AuthStatus:
    """Check current authentication state by reading CopilotTokenManager."""
    from services.llm_gateway.app.auth.token_manager import CopilotTokenManager

    tm = CopilotTokenManager()
    state = tm.current_state()

    is_authenticated = bool(
        state.access_token
        and state.access_token != "CHANGE_ME"
        and state.access_token.strip() != ""
    )
    return AuthStatus(
        is_authenticated=is_authenticated,
        token_source=state.source,
        ttl_seconds=state.ttl_seconds,
        api_base_url=state.api_base_url,
        github_login=_state.github_login,
    )


def logout() -> None:
    """Clear runtime auth state and env var."""
    _state.github_access_token = None
    _state.copilot_token = None
    _state.copilot_expires_at = None
    _state.github_login = None
    os.environ.pop("COPILOT_GITHUB_TOKEN", None)


async def refresh_copilot_token() -> dict[str, object] | None:
    """Re-exchange the stored GitHub access token for a fresh Copilot token.

    Called when the Copilot token is near expiry but we still have a valid
    GitHub access token (which acts as a refresh token in pi-mono's pattern).
    """
    if not _state.github_access_token:
        return None
    return await exchange_for_copilot_token(_state.github_access_token)
