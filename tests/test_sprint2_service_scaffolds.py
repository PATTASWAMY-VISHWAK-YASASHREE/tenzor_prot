from fastapi.testclient import TestClient

from services.data_fusion.app.main import app as data_fusion_app
from services.llm_gateway.app.main import app as llm_gateway_app

_AUTH_HEADERS = {"X-API-Key": "internal-api-key-test"}

data_fusion_client = TestClient(data_fusion_app)
llm_gateway_client = TestClient(llm_gateway_app)


def test_data_fusion_endpoints_issue_na() -> None:
    healthz_response = data_fusion_client.get("/healthz")
    assert healthz_response.status_code == 200
    assert healthz_response.json() == {"service": "data_fusion", "status": "ok"}

    meta_response = data_fusion_client.get("/meta")
    assert meta_response.status_code == 200
    assert meta_response.json()["sprint"] == "2"

    aggregate_response = data_fusion_client.post(
        "/v1/data-fusion/aggregate",
        json={"session_id": "SES-201", "data_points": [0.2, 0.3, 0.5]},
        headers=_AUTH_HEADERS,
    )
    assert aggregate_response.status_code == 200
    payload = aggregate_response.json()
    assert payload["session_id"] == "SES-201"
    assert payload["feature_count"] == 3
    assert payload["aggregate_score"] == 1.0


def test_data_fusion_aggregate_governance_denies_blocked_pattern() -> None:
    aggregate_response = data_fusion_client.post(
        "/v1/data-fusion/aggregate",
        json={"session_id": "password=abc", "data_points": [0.1]},
        headers=_AUTH_HEADERS,
    )
    assert aggregate_response.status_code == 403
    assert aggregate_response.json()["detail"] == "governance_policy_denied"


def test_data_fusion_aggregate_rejects_malformed_data_points_issue_na() -> None:
    aggregate_response = data_fusion_client.post(
        "/v1/data-fusion/aggregate",
        json={"session_id": "SES-201A", "data_points": "bad-type"},
        headers=_AUTH_HEADERS,
    )
    assert aggregate_response.status_code == 422


def test_data_fusion_aggregate_rejects_oversized_data_points() -> None:
    aggregate_response = data_fusion_client.post(
        "/v1/data-fusion/aggregate",
        json={"session_id": "SES-201B", "data_points": [0.1] * 10001},
        headers=_AUTH_HEADERS,
    )
    assert aggregate_response.status_code == 422


def test_llm_gateway_endpoints_issue_na() -> None:
    healthz_response = llm_gateway_client.get("/healthz")
    assert healthz_response.status_code == 200
    assert healthz_response.json() == {"service": "llm_gateway", "status": "ok"}

    meta_response = llm_gateway_client.get("/meta")
    assert meta_response.status_code == 200
    assert meta_response.json()["sprint"] == "2"

    classify_response = llm_gateway_client.post(
        "/v1/llm/classify",
        json={"text": "please approve this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )
    assert classify_response.status_code == 200
    payload = classify_response.json()
    assert payload["label"] == "APPROVE"
    assert payload["confidence"] == 0.9
    assert payload["rationale"] == "keyword-match:approve"


def test_llm_gateway_classify_governance_denies_blocked_pattern() -> None:
    classify_response = llm_gateway_client.post(
        "/v1/llm/classify",
        json={
            "text": "please approve this case password=abc",
            "labels": ["APPROVE", "REVIEW"],
        },
        headers=_AUTH_HEADERS,
    )
    assert classify_response.status_code == 403
    assert classify_response.json()["detail"] == "governance_policy_denied"


def test_llm_gateway_classify_disapprove_does_not_match_approve() -> None:
    classify_response = llm_gateway_client.post(
        "/v1/llm/classify",
        json={"text": "we should disapprove this case", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )
    assert classify_response.status_code == 200
    payload = classify_response.json()
    assert payload["label"] == "REVIEW"
    assert payload["confidence"] == 0.7
    assert payload["rationale"] == "default-fallback"


def test_llm_gateway_classify_rejects_malformed_labels_issue_na() -> None:
    classify_response = llm_gateway_client.post(
        "/v1/llm/classify",
        json={"text": "please approve this case", "labels": "APPROVE"},
        headers=_AUTH_HEADERS,
    )
    assert classify_response.status_code == 422


def test_llm_gateway_root_redirects_to_testing_console() -> None:
    root_response = llm_gateway_client.get("/", follow_redirects=False)
    assert root_response.status_code != 404
    assert root_response.status_code in {301, 302, 303, 307, 308}
    assert root_response.headers.get("location") == "/ui/llm-testing-console"


def test_llm_gateway_favicon_is_non_404() -> None:
    favicon_response = llm_gateway_client.get("/favicon.ico")
    assert favicon_response.status_code != 404
    assert favicon_response.status_code == 204
