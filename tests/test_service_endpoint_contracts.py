from fastapi.testclient import TestClient

from services.cv.app.main import app as cv_app
from services.offer.app.main import app as offer_app
from services.risk.app.main import app as risk_app
from services.stt.app.main import app as stt_app

_AUTH_HEADERS = {"X-API-Key": "internal-api-key-test"}
cv_client = TestClient(cv_app)
offer_client = TestClient(offer_app)
risk_client = TestClient(risk_app)
stt_client = TestClient(stt_app)


def test_stt_transcribe_endpoint_contract_issue_na() -> None:
    response = stt_client.post(
        "/v1/stt/transcribe",
        json={
            "session_id": "SES-001",
            "chunk_seq": 1,
            "audio_b64": "c2FtcGxl",
            "language": "en-IN",
        },
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["chunk_seq"] == 1
    assert payload["transcript"] == "transcript_chunk_1"
    assert 0.0 <= payload["confidence"] <= 1.0
    assert payload["language"] == "en-IN"


def test_cv_analyze_frame_endpoint_contract_issue_na() -> None:
    response = cv_client.post(
        "/v1/cv/analyze-frame",
        json={
            "session_id": "SES-001",
            "frame_seq": 1,
            "image_b64": "c2FtcGxl",
        },
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["frame_seq"] == 1
    assert payload["estimated_age"] == 31.5
    assert 0.0 <= payload["confidence"] <= 1.0
    assert payload["liveness_passed"] is True


def test_risk_score_endpoint_contract_issue_na() -> None:
    response = risk_client.post(
        "/v1/risk/score",
        json={
            "session_id": "SES-001",
            "risk_inputs": {"credit_score_norm": 0.7, "income_stability": 0.6},
        },
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["risk_band"] == "MEDIUM"
    assert payload["score"] == 0.42
    assert payload["model_version"] == "baseline-v1"


def test_offer_generate_endpoint_contract_issue_na() -> None:
    response = offer_client.post(
        "/v1/offers/generate",
        json={
            "session_id": "SES-001",
            "risk_band": "MEDIUM",
            "requested_amount": 175000.0,
        },
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["product_code"] == "PL-STD"
    assert payload["eligible_amount"] == 150000.0
    assert payload["interest_rate_pa"] == 12.5
    assert payload["tenure_months"] == 24
    assert isinstance(payload["offer_id"], str)
