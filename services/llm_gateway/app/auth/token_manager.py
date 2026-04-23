from __future__ import annotations

import os
from collections.abc import Mapping, MutableMapping
from dataclasses import dataclass

from services.llm_gateway.app.auth.copilot_token import parse_copilot_token
from services.llm_gateway.app.auth.token_refresher import LockedTokenRefresher

_TOKEN_ENV_PRIORITY: tuple[str, ...] = (
    "COPILOT_GITHUB_TOKEN",
    "GH_TOKEN",
    "GITHUB_TOKEN",
)
_DEFAULT_REFRESH_MARGIN_SECONDS = 300


@dataclass(frozen=True)
class CopilotTokenState:
    source: str | None
    access_token: str | None
    expires_at_epoch_seconds: int | None
    ttl_seconds: int | None
    refresh_required: bool
    api_base_url: str | None
    proxy_endpoint: str | None


class CopilotTokenManager:
    def __init__(
        self,
        *,
        environ: Mapping[str, str] | None = None,
        refresher: LockedTokenRefresher | None = None,
        enterprise_domain: str | None = None,
        refresh_margin_seconds: int | None = None,
    ) -> None:
        self._environ = os.environ if environ is None else environ
        self._refresher = refresher
        self._enterprise_domain = enterprise_domain
        self._refresh_margin_seconds = self._resolve_refresh_margin(refresh_margin_seconds)

    def _resolve_refresh_margin(self, explicit_margin: int | None) -> int:
        if explicit_margin is not None:
            return max(explicit_margin, 0)
        raw_value = self._environ.get("LLM_TOKEN_REFRESH_MARGIN_SECS")
        if raw_value is None:
            return _DEFAULT_REFRESH_MARGIN_SECONDS
        try:
            parsed_value = int(raw_value)
        except ValueError:
            return _DEFAULT_REFRESH_MARGIN_SECONDS
        return max(parsed_value, 0)

    def _select_token(self) -> tuple[str | None, str | None]:
        for key in _TOKEN_ENV_PRIORITY:
            value = self._environ.get(key)
            if value and value.strip():
                return key, value.strip()
        return None, None

    def current_state(self) -> CopilotTokenState:
        source, access_token = self._select_token()
        metadata = parse_copilot_token(
            access_token,
            enterprise_domain=self._enterprise_domain,
        )
        ttl_seconds = metadata.ttl_seconds()
        refresh_required = ttl_seconds is not None and ttl_seconds <= self._refresh_margin_seconds
        return CopilotTokenState(
            source=source,
            access_token=access_token,
            expires_at_epoch_seconds=metadata.expires_at_epoch_seconds,
            ttl_seconds=ttl_seconds,
            refresh_required=refresh_required,
            api_base_url=metadata.api_base_url,
            proxy_endpoint=metadata.proxy_endpoint,
        )

    def get_access_token(self, *, allow_refresh: bool = True) -> CopilotTokenState:
        state = self.current_state()
        if not allow_refresh or self._refresher is None or not state.refresh_required:
            return state

        refreshed_token = self._refresher.refresh(state.access_token)
        if refreshed_token:
            if isinstance(self._environ, MutableMapping):
                if state.source:
                    self._environ[state.source] = refreshed_token
                else:
                    self._environ["COPILOT_GITHUB_TOKEN"] = refreshed_token

        return self.current_state()
