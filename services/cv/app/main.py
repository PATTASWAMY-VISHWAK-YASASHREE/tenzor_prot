from pathlib import Path

from fastapi import Depends, FastAPI
from pydantic import BaseModel, Field

from services.common import (
    AuditTrail,
    enforce_request_policy,
    load_policy,
    payload_to_text,
    require_internal_api_key,
)

app = FastAPI(title="cv-service", version="0.1.0")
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


class CvAnalyzeFrameRequest(BaseModel):
    session_id: str = Field(min_length=1)
    frame_seq: int = Field(ge=1)
    image_b64: str = Field(min_length=1, max_length=2_000_000)


class CvAnalyzeFrameResponse(BaseModel):
    frame_seq: int = Field(ge=1)
    estimated_age: float = Field(ge=0.0)
    confidence: float = Field(ge=0.0, le=1.0)
    liveness_passed: bool


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "cv", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "cv",
        "domain": "computer-vision",
        "sprint": "1",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/cv/analyze-frame", response_model=CvAnalyzeFrameResponse)
def analyze_frame(
    request: CvAnalyzeFrameRequest,
    _: None = Depends(require_internal_api_key),
) -> CvAnalyzeFrameResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="cv.analyze-frame",
        content=payload_to_text(request.model_dump()),
        service="cv",
        audit_trail=_AUDIT_TRAIL,
    )
    return CvAnalyzeFrameResponse(
        frame_seq=request.frame_seq,
        estimated_age=31.5,
        confidence=0.93,
        liveness_passed=True,
    )
