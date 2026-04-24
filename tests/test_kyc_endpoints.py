import os
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch

from services.llm_gateway.app.main import app
from contracts.events import PanVerificationCompletePayload

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_internal_api_key(monkeypatch):
    monkeypatch.setenv("INTERNAL_API_KEY", "internal-api-key-test")

@patch("services.llm_gateway.app.main.verify_pan", new_callable=AsyncMock)
def test_kyc_verify_pan_success(mock_verify_pan):
    # Mock the response from the external Setu API integration
    mock_payload = PanVerificationCompletePayload(
        pan_number="ABCDE1234F",
        is_valid=True,
        name_match_score=1.0,
        provider_response_time_ms=150
    )
    mock_verify_pan.return_value = mock_payload

    response = client.post(
        "/v1/kyc/pan/verify",
        headers={"X-API-Key": "internal-api-key-test"},
        json={"pan_number": "ABCDE1234F"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["pan_number"] == "ABCDE1234F"
    assert data["is_valid"] is True
    assert data["name_match_score"] == 1.0
    
    mock_verify_pan.assert_called_once_with("ABCDE1234F")

@patch("services.llm_gateway.app.main._token_state_is_active", return_value=False)
def test_kyc_verify_pan_unauthorized(mock_token_state):
    response = client.post(
        "/v1/kyc/pan/verify",
        headers={"X-API-Key": "wrong-key"},
        json={"pan_number": "ABCDE1234F"}
    )
    assert response.status_code == 401

def test_kyc_verify_pan_invalid_payload():
    response = client.post(
        "/v1/kyc/pan/verify",
        headers={"X-API-Key": "internal-api-key-test"},
        json={"pan_number": "SHORT"} # Violates min_length=10
    )
    assert response.status_code == 422
