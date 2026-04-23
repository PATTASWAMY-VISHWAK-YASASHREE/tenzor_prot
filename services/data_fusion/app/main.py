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

app = FastAPI(title="data-fusion-service", version="0.2.0")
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


class DataFusionAggregateRequest(BaseModel):
    session_id: str = Field(min_length=1)
    data_points: list[float] = Field(default_factory=list, max_length=10_000)


class DataFusionAggregateResponse(BaseModel):
    session_id: str
    feature_count: int = Field(ge=0)
    aggregate_score: float


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "data_fusion", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "data_fusion",
        "domain": "data-fusion",
        "sprint": "2",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/data-fusion/aggregate", response_model=DataFusionAggregateResponse)
def aggregate_data(
    request: DataFusionAggregateRequest,
    _: None = Depends(require_internal_api_key),
) -> DataFusionAggregateResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="data_fusion.aggregate",
        content=payload_to_text(request.model_dump()),
        service="data_fusion",
        audit_trail=_AUDIT_TRAIL,
    )
    aggregate_score = round(sum(request.data_points), 3)
    return DataFusionAggregateResponse(
        session_id=request.session_id,
        feature_count=len(request.data_points),
        aggregate_score=aggregate_score,
    )
