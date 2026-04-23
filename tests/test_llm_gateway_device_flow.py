from services.llm_gateway.app.auth.device_flow import (
    evaluate_poll_response,
    resolve_next_poll_interval_seconds,
    should_continue_polling,
)


def test_resolve_next_poll_interval_uses_default_issue_na() -> None:
    interval = resolve_next_poll_interval_seconds(previous_interval_seconds=None)
    assert interval == 5


def test_resolve_next_poll_interval_handles_slow_down_issue_na() -> None:
    interval = resolve_next_poll_interval_seconds(
        previous_interval_seconds=5,
        error_code="slow_down",
    )
    assert interval == 10


def test_resolve_next_poll_interval_honors_server_interval_issue_na() -> None:
    interval = resolve_next_poll_interval_seconds(
        previous_interval_seconds=5,
        device_interval_seconds=12,
        error_code="authorization_pending",
    )
    assert interval == 12


def test_resolve_next_poll_interval_exp_backoff_on_timeout_issue_na() -> None:
    interval = resolve_next_poll_interval_seconds(
        previous_interval_seconds=8,
        connection_timed_out=True,
    )
    assert interval == 16


def test_should_continue_polling_for_pending_states_issue_na() -> None:
    assert should_continue_polling("authorization_pending") is True
    assert should_continue_polling("slow_down") is True
    assert should_continue_polling("expired_token") is False
    assert should_continue_polling(None) is False


def test_evaluate_poll_response_marks_terminal_error_issue_na() -> None:
    decision = evaluate_poll_response(
        previous_interval_seconds=5,
        error_code="access_denied",
    )

    assert decision.continue_polling is False
    assert decision.next_interval_seconds == 5
    assert decision.error_code == "access_denied"
