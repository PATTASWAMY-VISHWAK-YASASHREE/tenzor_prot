from pathlib import Path
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from services.common import (
    AuditTrail,
    enforce_request_policy,
    load_policy,
    payload_to_text,
    require_internal_api_key,
)

app = FastAPI(title="consent-service", version="0.3.0")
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


class ConsentCaptureRequest(BaseModel):
    session_id: str = Field(min_length=1)
    consent_text: str = Field(min_length=1, max_length=4_096)
    consent_given: bool


class ConsentCaptureResponse(BaseModel):
    consent_id: UUID
    session_id: str
    consent_captured: bool
    capture_status: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "consent", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "consent",
        "domain": "consent-capture",
        "sprint": "3",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/consent/capture", response_model=ConsentCaptureResponse)
def capture_consent(
    request: ConsentCaptureRequest,
    _: None = Depends(require_internal_api_key),
) -> ConsentCaptureResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="consent.capture",
        content=payload_to_text(request.model_dump()),
        service="consent",
        audit_trail=_AUDIT_TRAIL,
    )
    return ConsentCaptureResponse(
        consent_id=uuid4(),
        session_id=request.session_id,
        consent_captured=request.consent_given,
        capture_status="CAPTURED" if request.consent_given else "REJECTED",
    )
