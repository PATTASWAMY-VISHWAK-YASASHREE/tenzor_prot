from uuid import uuid4

from fastapi.testclient import TestClient

from services.session.app.main import app

client = TestClient(app)
_AUTH_HEADERS = {"X-API-Key": "internal-api-key-test"}


def test_create_and_get_session() -> None:
    create_response = client.post(
        "/v1/sessions",
        json={"campaign_id": "CMP-100"},
        headers=_AUTH_HEADERS,
    )
    assert create_response.status_code == 200

    created = create_response.json()
    assert created["campaign_id"] == "CMP-100"
    assert created["status"] == "INITIATED"
    assert created["events"] == []

    session_id = created["session_id"]
    get_response = client.get(f"/v1/sessions/{session_id}", headers=_AUTH_HEADERS)
    assert get_response.status_code == 200

    fetched = get_response.json()
    assert fetched["session_id"] == session_id
    assert fetched["campaign_id"] == "CMP-100"


def test_add_event_increments_sequence_and_updates_status() -> None:
    create_response = client.post(
        "/v1/sessions",
        json={"campaign_id": "CMP-200"},
        headers=_AUTH_HEADERS,
    )
    session_id = create_response.json()["session_id"]

    event_one = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"event_type": "SESSION_CREATED", "payload": {"source": "web"}},
        params={"campaign_id": "CMP-200"},
        headers=_AUTH_HEADERS,
    )
    assert event_one.status_code == 200
    assert event_one.json()["seq"] == 1

    event_two = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"event_type": "SESSION_ENDED", "payload": {}},
        params={"campaign_id": "CMP-200"},
        headers=_AUTH_HEADERS,
    )
    assert event_two.status_code == 200
    assert event_two.json()["seq"] == 2

    session_after = client.get(f"/v1/sessions/{session_id}", headers=_AUTH_HEADERS)
    assert session_after.status_code == 200
    assert session_after.json()["status"] == "COMPLETED"
    assert len(session_after.json()["events"]) == 2


def test_add_event_to_unknown_session_returns_404() -> None:
    response = client.post(
        f"/v1/sessions/{uuid4()}/events",
        json={"event_type": "SESSION_CREATED", "payload": {}},
        params={"campaign_id": "CMP-200"},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "session_not_found"


def test_add_event_rejects_unknown_event_type_issue_na() -> None:
    create_response = client.post(
        "/v1/sessions",
        json={"campaign_id": "CMP-300"},
        headers=_AUTH_HEADERS,
    )
    session_id = create_response.json()["session_id"]

    response = client.post(
        f"/v1/sessions/{session_id}/events",
        json={"event_type": "NOT_A_REAL_EVENT", "payload": {}},
        params={"campaign_id": "CMP-300"},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 422
    assert any(error["loc"][-1] == "event_type" for error in response.json()["detail"])


def test_session_endpoints_require_internal_api_key() -> None:
    response = client.post("/v1/sessions", json={"campaign_id": "CMP-401"})
    assert response.status_code == 401
    assert response.json()["detail"] == "invalid_internal_api_key"
