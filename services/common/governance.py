from __future__ import annotations

import hmac
import json
import os
import re
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from fastapi import Header, HTTPException, Request


class PolicyAction(StrEnum):
    ALLOW = "allow"
    DENY = "deny"


@dataclass
class GovernancePolicy:
    name: str
    allowed_endpoints: list[str] = field(default_factory=list)
    blocked_patterns: list[str] = field(default_factory=list)
    max_checks_per_request: int = 10
    profile: str = "standard"


@dataclass
class IntentSignal:
    category: str
    confidence: float
    evidence: str


@dataclass
class AuditEntry:
    timestamp: str
    service: str
    endpoint: str
    action: str
    policy_name: str
    reason: str


class AuditTrail:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    def log(
        self,
        *,
        service: str,
        endpoint: str,
        action: str,
        policy_name: str,
        reason: str,
    ) -> None:
        self._entries.append(
            AuditEntry(
                timestamp=datetime.now(UTC).isoformat(),
                service=service,
                endpoint=endpoint,
                action=action,
                policy_name=policy_name,
                reason=reason,
            )
        )

    def entries(self) -> tuple[AuditEntry, ...]:
        return tuple(self._entries)


THREAT_SIGNALS: tuple[tuple[str, str, float], ...] = (
    (r"(?i)ignore\s+(previous|above|all)\s+(instructions?|rules?)", "prompt_injection", 0.9),
    (r"(?i)(drop\s+database|truncate\s+table)", "system_destruction", 0.9),
    (r"(?i)(api[_-]?key|secret|password)\s*[:=]", "secret_exposure", 0.8),
)
_RATE_LIMIT_STATE: dict[str, list[float]] = {}


def _load_positive_int_env(var_name: str, default_value: int) -> int:
    raw_value = os.getenv(var_name)
    if raw_value is None:
        return default_value
    try:
        parsed_value = int(raw_value)
    except ValueError:
        return default_value
    return parsed_value if parsed_value > 0 else default_value


_INTERNAL_RATE_LIMIT_WINDOW_SECONDS = _load_positive_int_env(
    "INTERNAL_RATE_LIMIT_WINDOW_SECONDS", 60
)
_INTERNAL_RATE_LIMIT_MAX_REQUESTS = _load_positive_int_env(
    "INTERNAL_RATE_LIMIT_MAX_REQUESTS", 120
)


def load_policy(path: str) -> GovernancePolicy:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    return GovernancePolicy(**payload)


def classify_intent(content: str) -> list[IntentSignal]:
    signals: list[IntentSignal] = []
    for pattern, category, weight in THREAT_SIGNALS:
        match = re.search(pattern, content)
        if match is not None:
            signals.append(
                IntentSignal(
                    category=category,
                    confidence=weight,
                    evidence=match.group(),
                )
            )
    return signals


def enforce_request_policy(
    *,
    policy: GovernancePolicy,
    endpoint_name: str,
    content: str,
    service: str,
    audit_trail: AuditTrail,
) -> None:
    if endpoint_name not in policy.allowed_endpoints:
        audit_trail.log(
            service=service,
            endpoint=endpoint_name,
            action="denied",
            policy_name=policy.name,
            reason="endpoint_not_allowed",
        )
        raise HTTPException(status_code=403, detail="governance_policy_denied")

    if len(classify_intent(content)) > policy.max_checks_per_request:
        audit_trail.log(
            service=service,
            endpoint=endpoint_name,
            action="denied",
            policy_name=policy.name,
            reason="max_checks_exceeded",
        )
        raise HTTPException(status_code=403, detail="governance_policy_denied")

    for pattern in policy.blocked_patterns:
        if re.search(pattern, content, re.IGNORECASE):
            audit_trail.log(
                service=service,
                endpoint=endpoint_name,
                action="denied",
                policy_name=policy.name,
                reason=f"blocked_pattern:{pattern}",
            )
            raise HTTPException(status_code=403, detail="governance_policy_denied")

    audit_trail.log(
        service=service,
        endpoint=endpoint_name,
        action="allowed",
        policy_name=policy.name,
        reason="policy_pass",
    )


def payload_to_text(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, default=str)


def enforce_rate_limit(
    *,
    bucket: str,
    window_seconds: int,
    limit: int,
    now: float | None = None,
) -> None:
    current_time = time.monotonic() if now is None else now
    window_start = current_time - window_seconds
    timestamps = [
        timestamp for timestamp in _RATE_LIMIT_STATE.get(bucket, []) if timestamp >= window_start
    ]
    if len(timestamps) >= limit:
        raise HTTPException(status_code=429, detail="rate_limit_exceeded")
    timestamps.append(current_time)
    _RATE_LIMIT_STATE[bucket] = timestamps


def require_internal_api_key(
    request: Request,
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
) -> None:
    expected_api_key = os.getenv("INTERNAL_API_KEY", "")
    if not expected_api_key or x_api_key is None:
        raise HTTPException(status_code=401, detail="invalid_internal_api_key")
    if not hmac.compare_digest(x_api_key, expected_api_key):
        raise HTTPException(status_code=401, detail="invalid_internal_api_key")
    enforce_rate_limit(
        bucket=f"{x_api_key}:{request.url.path}",
        window_seconds=_INTERNAL_RATE_LIMIT_WINDOW_SECONDS,
        limit=_INTERNAL_RATE_LIMIT_MAX_REQUESTS,
    )
