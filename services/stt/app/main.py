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

app = FastAPI(title="stt-service", version="0.1.0")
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


class SttTranscribeRequest(BaseModel):
    session_id: str = Field(min_length=1)
    chunk_seq: int = Field(ge=1)
    audio_b64: str = Field(min_length=1, max_length=2_000_000)
    language: str = Field(min_length=2, default="en-IN")


class SttTranscribeResponse(BaseModel):
    chunk_seq: int = Field(ge=1)
    transcript: str
    confidence: float = Field(ge=0.0, le=1.0)
    language: str


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"service": "stt", "status": "ok"}


@app.get("/meta")
def meta() -> dict[str, str]:
    return {
        "service": "stt",
        "domain": "speech-to-text",
        "sprint": "1",
        "governance_profile": _POLICY.profile,
    }


@app.post("/v1/stt/transcribe", response_model=SttTranscribeResponse)
def transcribe_audio(
    request: SttTranscribeRequest,
    _: None = Depends(require_internal_api_key),
) -> SttTranscribeResponse:
    enforce_request_policy(
        policy=_POLICY,
        endpoint_name="stt.transcribe",
        content=payload_to_text(request.model_dump()),
        service="stt",
        audit_trail=_AUDIT_TRAIL,
    )
    return SttTranscribeResponse(
        chunk_seq=request.chunk_seq,
        transcript=f"transcript_chunk_{request.chunk_seq}",
        confidence=0.97,
        language=request.language,
    )
