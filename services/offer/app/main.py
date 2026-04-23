import hashlib
import hmac
import os
from datetime import UTC, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from services.common import (
    AuditTrail,
    enforce_request_policy,
    load_policy,
    payload_to_text,
    require_internal_api_key,
)

app = FastAPI(title="offer-service", version="0.1.0")
_POLICY = load_policy(
    str(
        Path(__file__).resolve().parents[3]
        / "infra"
        / "policies"
        / "agent-governance"
        / "service-endpoints-standard.json"
    )
)
_AUDIT_TRAIL = AuditTrail()
_OFFER_STORE: dict[UUID, "OfferGenerateResponse"] = {}
_MAX_ELIGIBLE_AMOUNT = Decimal("150000.0")
_INTEREST_RATE_PA = Decimal("12.5")
_TENURE_OPTIONS = (12, 24, 36)
_SIX_DECIMAL = Decimal("0.000001")
_OFFER_VALID_UNTIL = datetime(2030, 1, 1, tzinfo=UTC)


def _load_positive_int_env(var_name: str, default_value: int) -> int:
    raw_value = os.getenv(var_name)
    if raw_value is None:
        return default_value
    try:
        parsed_value = int(raw_value)
    except ValueError:
        return default_value
    return parsed_value if parsed_value > 0 else default_value


_MAX_OFFER_STORE_ENTRIES = _load_positive_int_env("OFFER_STORE_MAX_ENTRIES", 10000)


def _load_offer_signature_key() -> bytes:
    offer_signature_key = os.getenv("OFFER_SIGNATURE_KEY", "").strip()
    if not offer_signature_key:
        raise RuntimeError("OFFER_SIGNATURE_KEY environment variable is required")
    return offer_signature_key.encode("utf-8")


_OFFER_SIGNATURE_KEY = _load_offer_signature_key()


class OfferGenerateRequest(BaseModel):
    session_id: str = Field(min_length=1)
    risk_band: str = Field(min_length=1)
    requested_amount: float = Field(gt=0.0)


class OfferGenerateResponse(BaseModel):
    offer_id: UUID
    session_id: str = Field(min_length=1)
    product_code: str
    eligible_amount: float = Field(ge=0.0)
    interest_rate_pa: float = Field(ge=0.0)
    tenure_months: int = Field(ge=1)
    tenure_options: list[int] = Field(default_factory=list)
    emi_options: list[float] = Field(default_factory=list)
    offer_valid_until: datetime
    personalisation_text: str
    offer_signature: str


def _quantize_six(value: Decimal) -> Decimal:
    return value.quantize(_SIX_DECIMAL, rounding=ROUND_HALF_UP)


def _calculate_emi_options(principal: Decimal) -> list[float]:
    monthly_rate = _INTEREST_RATE_PA / Decimal("1200")
    emi_options: list[float] = []
    for tenure in _TENURE_OPTIONS:
        factor = (Decimal("1") + monthly_rate) ** tenure
        emi = principal * monthly_rate * factor / (factor - Decimal("1"))
        emi_options.append(float(_quantize_six(emi)))
    return emi_options


def _build_offer_signature(
    *,
    session_id: str,
    eligible_amount: Decimal,
    tenure_options: tuple[int, ...],
    emi_options: list[float],
    offer_valid_until: datetime,
    personalisation_text: str,
) -> str:
    signature_payload = {
        "session_id": session_id,
        "eligible_amount": str(_quantize_six(eligible_amount)),
        "interest_rate_pa": str(_quantize_six(_INTEREST_RATE_PA)),
        "tenure_options": list(tenure_options),
        "emi_options": [str(_quantize_six(Decimal(str(emi)))) for emi in emi_options],
        "offer_valid_until": offer_valid_until.isoformat(),
        "personalisation_text": personalisation_text,
    }
    digest = hmac.new(
        _OFFER_SIGNATURE_KEY,
        payload_to_text(signature_payload).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"sha256:{digest}"


def _get_offer_or_404(offer_id: UUID) -> OfferGenerateResponse:
    offer = _OFFER_STORE.get(offer_id)
    if offer is None:
        raise HTTPException(status_code=404, detail="offer_not_found")
    return offer


def _store_offer(offer: OfferGenerateResponse) -> None:
    if len(_OFFER_STORE) >= _MAX_OFFER_STORE_ENTRIES:
        oldest_offer_id = next(iter(_OFFER_STORE))
        _OFFER_STORE.pop(oldest_offer_id)
    _OFFER_STORE[offer.offer_id] = offer


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "offer", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "offer",
        "domain": "offer-generation",
        "sprint": "1",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/offers/generate", response_model=OfferGenerateResponse)
def generate_offer(
    request: OfferGenerateRequest,
    _: None = Depends(require_internal_api_key),
) -> OfferGenerateResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="offer.generate",
        content=payload_to_text(request.model_dump()),
        service="offer",
        audit_trail=_AUDIT_TRAIL,
    )
    eligible_amount = min(Decimal(str(request.requested_amount)), _MAX_ELIGIBLE_AMOUNT)
    rounded_eligible_amount = _quantize_six(eligible_amount)
    emi_options = _calculate_emi_options(rounded_eligible_amount)
    personalisation_text = (
        f"Baseline personalised offer for {request.risk_band} risk band."
    )
    offer_signature = _build_offer_signature(
        session_id=request.session_id,
        eligible_amount=rounded_eligible_amount,
        tenure_options=_TENURE_OPTIONS,
        emi_options=emi_options,
        offer_valid_until=_OFFER_VALID_UNTIL,
        personalisation_text=personalisation_text,
    )
    offer = OfferGenerateResponse(
        offer_id=uuid4(),
        session_id=request.session_id,
        product_code="PL-STD",
        eligible_amount=float(rounded_eligible_amount),
        interest_rate_pa=float(_quantize_six(_INTEREST_RATE_PA)),
        tenure_months=24,
        tenure_options=list(_TENURE_OPTIONS),
        emi_options=emi_options,
        offer_valid_until=_OFFER_VALID_UNTIL,
        personalisation_text=personalisation_text,
        offer_signature=offer_signature,
    )
    _store_offer(offer)
    return offer


@app.get("/v1/offers/{offer_id}", response_model=OfferGenerateResponse)
def get_offer(
    offer_id: UUID,
    session_id: str = Query(min_length=1),
    _: None = Depends(require_internal_api_key),
) -> OfferGenerateResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="offer.get",
        content=payload_to_text({"offer_id": str(offer_id), "session_id": session_id}),
        service="offer",
        audit_trail=_AUDIT_TRAIL,
    )
    offer = _get_offer_or_404(offer_id)
    if offer.session_id != session_id:
        raise HTTPException(status_code=403, detail="offer_access_denied")
    return offer
