import hashlib
import hmac
import importlib
import json
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

import pytest
from fastapi.testclient import TestClient

_TEST_OFFER_SIGNATURE_KEY = "offer-signature-key-v1"
_TEST_INTERNAL_API_KEY = "internal-api-key-test"


def _load_offer_module(monkeypatch: pytest.MonkeyPatch) -> Any:
    monkeypatch.setenv("OFFER_SIGNATURE_KEY", _TEST_OFFER_SIGNATURE_KEY)
    monkeypatch.setenv("INTERNAL_API_KEY", _TEST_INTERNAL_API_KEY)
    import services.offer.app.main as offer_main

    return importlib.reload(offer_main)


def _offer_client(monkeypatch: pytest.MonkeyPatch) -> tuple[TestClient, Any]:
    offer_main = _load_offer_module(monkeypatch)
    return TestClient(offer_main.app), offer_main


def _auth_headers() -> dict[str, str]:
    return {"X-API-Key": _TEST_INTERNAL_API_KEY}


def _emi_with_six_decimal_rounding(
    principal: Decimal,
    annual_rate_percent: Decimal,
    tenure_months: int,
) -> float:
    monthly_rate = annual_rate_percent / Decimal("1200")
    factor = (Decimal("1") + monthly_rate) ** tenure_months
    emi = principal * monthly_rate * factor / (factor - Decimal("1"))
    return float(emi.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP))


def test_offer_generate_emi_options_are_deterministic_with_six_decimal_precision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    offer_client, _ = _offer_client(monkeypatch)
    response = offer_client.post(
        "/v1/offers/generate",
        json={
            "session_id": "SES-SP3-001",
            "risk_band": "MEDIUM",
            "requested_amount": 150000.0,
        },
        headers=_auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["tenure_options"] == [12, 24, 36]
    assert payload["emi_options"] == [
        _emi_with_six_decimal_rounding(Decimal("150000"), Decimal("12.5"), 12),
        _emi_with_six_decimal_rounding(Decimal("150000"), Decimal("12.5"), 24),
        _emi_with_six_decimal_rounding(Decimal("150000"), Decimal("12.5"), 36),
    ]


def test_offer_generate_signature_is_present_and_sha256_formatted(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    offer_client, _ = _offer_client(monkeypatch)
    response = offer_client.post(
        "/v1/offers/generate",
        json={
            "session_id": "SES-SP3-002",
            "risk_band": "LOW",
            "requested_amount": 100000.0,
        },
        headers=_auth_headers(),
    )

    assert response.status_code == 200
    signature = response.json()["offer_signature"]
    assert signature.startswith("sha256:")
    assert len(signature) == len("sha256:") + 64
    assert all(char in "0123456789abcdef" for char in signature.removeprefix("sha256:"))


def test_offer_generate_signature_matches_deterministic_hmac_payload(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    offer_client, offer_main = _offer_client(monkeypatch)
    response = offer_client.post(
        "/v1/offers/generate",
        json={
            "session_id": "SES-SP3-003",
            "risk_band": "LOW",
            "requested_amount": 100000.0,
        },
        headers=_auth_headers(),
    )

    assert response.status_code == 200
    payload = response.json()

    signature_payload = {
        "session_id": payload["session_id"],
        "eligible_amount": str(
            Decimal(str(payload["eligible_amount"])).quantize(
                Decimal("0.000001"), rounding=ROUND_HALF_UP
            )
        ),
        "interest_rate_pa": str(
            Decimal(str(offer_main._INTEREST_RATE_PA)).quantize(Decimal("0.000001"))
        ),
        "tenure_options": list(offer_main._TENURE_OPTIONS),
        "emi_options": [
            str(Decimal(str(emi)).quantize(Decimal("0.000001"))) for emi in payload["emi_options"]
        ],
        "offer_valid_until": offer_main._OFFER_VALID_UNTIL.isoformat(),
        "personalisation_text": payload["personalisation_text"],
    }
    # Maintain payload_to_text behavior (json.dumps sort_keys=True, default=str)
    digest = hmac.new(
        _TEST_OFFER_SIGNATURE_KEY.encode("utf-8"),
        json.dumps(signature_payload, sort_keys=True, default=str).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    assert payload["offer_signature"] == f"sha256:{digest}"


def test_offer_generate_missing_signature_key_fails_fast(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    offer_main = _load_offer_module(monkeypatch)
    monkeypatch.delenv("OFFER_SIGNATURE_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OFFER_SIGNATURE_KEY"):
        importlib.reload(offer_main)
