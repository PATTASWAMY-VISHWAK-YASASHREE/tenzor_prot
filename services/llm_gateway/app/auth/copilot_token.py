from __future__ import annotations

import re
import time
from dataclasses import dataclass

_PROXY_EP_PATTERN = re.compile(r"(?:^|;)proxy-ep=([^;]+)")
_EXP_PATTERN = re.compile(r"(?:^|;)exp=(\d+)")


@dataclass(frozen=True)
class CopilotTokenMetadata:
    access_token: str | None
    proxy_endpoint: str | None
    api_base_url: str | None
    expires_at_epoch_seconds: int | None

    def ttl_seconds(self, *, now_epoch_seconds: float | None = None) -> int | None:
        if self.expires_at_epoch_seconds is None:
            return None
        current_time = time.time() if now_epoch_seconds is None else now_epoch_seconds
        return int(self.expires_at_epoch_seconds - current_time)


def _parse_proxy_endpoint(token: str | None) -> str | None:
    if not token:
        return None
    match = _PROXY_EP_PATTERN.search(token)
    if match is None:
        return None
    endpoint = match.group(1).strip()
    return endpoint or None


def _parse_expiry_epoch(token: str | None) -> int | None:
    if not token:
        return None
    match = _EXP_PATTERN.search(token)
    if match is None:
        return None
    try:
        return int(match.group(1))
    except ValueError:
        return None


def _resolve_api_base_url(
    proxy_endpoint: str | None,
    *,
    enterprise_domain: str | None,
) -> str | None:
    if proxy_endpoint:
        normalized = re.sub(r"^proxy\.", "api.", proxy_endpoint.strip(), count=1)
        return f"https://{normalized}"

    if enterprise_domain:
        normalized_domain = enterprise_domain.strip()
        if normalized_domain:
            return f"https://copilot-api.{normalized_domain}"

    return None


def parse_copilot_token(
    access_token: str | None,
    *,
    enterprise_domain: str | None = None,
) -> CopilotTokenMetadata:
    proxy_endpoint = _parse_proxy_endpoint(access_token)
    expires_at_epoch_seconds = _parse_expiry_epoch(access_token)
    api_base_url = _resolve_api_base_url(
        proxy_endpoint,
        enterprise_domain=enterprise_domain,
    )
    return CopilotTokenMetadata(
        access_token=access_token,
        proxy_endpoint=proxy_endpoint,
        api_base_url=api_base_url,
        expires_at_epoch_seconds=expires_at_epoch_seconds,
    )
