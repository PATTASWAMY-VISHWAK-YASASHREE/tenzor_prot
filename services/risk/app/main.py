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

app = FastAPI(title="risk-service", version="0.1.0")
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


class RiskScoreRequest(BaseModel):
    session_id: str = Field(min_length=1)
    risk_inputs: dict[str, float] = Field(default_factory=dict)


class RiskScoreResponse(BaseModel):
    risk_band: str
    score: float = Field(ge=0.0, le=1.0)
    model_version: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "risk", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "risk",
        "domain": "risk-and-classification",
        "sprint": "1",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/risk/score", response_model=RiskScoreResponse)
def score_risk(
    request: RiskScoreRequest,
    _: None = Depends(require_internal_api_key),
) -> RiskScoreResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="risk.score",
        content=payload_to_text(request.model_dump()),
        service="risk",
        audit_trail=_AUDIT_TRAIL,
    )
    score = 0.42
    return RiskScoreResponse(
        risk_band="MEDIUM" if score >= 0.4 else "LOW",
        score=score,
        model_version="baseline-v1",
    )
