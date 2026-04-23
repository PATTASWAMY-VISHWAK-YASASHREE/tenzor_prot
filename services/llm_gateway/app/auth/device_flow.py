from __future__ import annotations

from dataclasses import dataclass

_DEFAULT_POLL_INTERVAL_SECONDS = 5
_MAX_POLL_INTERVAL_SECONDS = 300
_SLOW_DOWN_INCREMENT_SECONDS = 5


@dataclass(frozen=True)
class DeviceFlowPollDecision:
    continue_polling: bool
    next_interval_seconds: int
    error_code: str | None


def _normalize_interval(raw_value: int | None) -> int:
    if raw_value is None:
        return _DEFAULT_POLL_INTERVAL_SECONDS
    return min(max(int(raw_value), 1), _MAX_POLL_INTERVAL_SECONDS)


def normalize_device_flow_error(error_code: str | None) -> str | None:
    if error_code is None:
        return None
    normalized = error_code.strip().lower()
    return normalized or None


def should_continue_polling(error_code: str | None) -> bool:
    normalized_error = normalize_device_flow_error(error_code)
    return normalized_error in {"authorization_pending", "slow_down"}


def resolve_next_poll_interval_seconds(
    *,
    previous_interval_seconds: int | None,
    device_interval_seconds: int | None = None,
    error_code: str | None = None,
    connection_timed_out: bool = False,
) -> int:
    previous_interval = _normalize_interval(previous_interval_seconds)
    interval = _normalize_interval(device_interval_seconds)
    interval = max(interval, previous_interval)

    normalized_error = normalize_device_flow_error(error_code)
    if normalized_error == "slow_down":
        interval = max(interval, min(previous_interval + _SLOW_DOWN_INCREMENT_SECONDS, _MAX_POLL_INTERVAL_SECONDS))

    if connection_timed_out:
        interval = min(interval * 2, _MAX_POLL_INTERVAL_SECONDS)

    return interval


def evaluate_poll_response(
    *,
    previous_interval_seconds: int | None,
    device_interval_seconds: int | None = None,
    error_code: str | None = None,
    connection_timed_out: bool = False,
) -> DeviceFlowPollDecision:
    normalized_error = normalize_device_flow_error(error_code)
    return DeviceFlowPollDecision(
        continue_polling=should_continue_polling(normalized_error),
        next_interval_seconds=resolve_next_poll_interval_seconds(
            previous_interval_seconds=previous_interval_seconds,
            device_interval_seconds=device_interval_seconds,
            error_code=normalized_error,
            connection_timed_out=connection_timed_out,
        ),
        error_code=normalized_error,
    )
