from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class EventType(StrEnum):
    SESSION_CREATED = "SESSION_CREATED"
    STT_CHUNK_COMPLETE = "STT_CHUNK_COMPLETE"
    CV_AGE_RESULT = "CV_AGE_RESULT"
    CONSENT_CAPTURED = "CONSENT_CAPTURED"
    RISK_SCORE_READY = "RISK_SCORE_READY"
    OFFER_GENERATED = "OFFER_GENERATED"
    FRAUD_SIGNAL = "FRAUD_SIGNAL"
    SESSION_ENDED = "SESSION_ENDED"
    DATA_FUSION_COMPLETE = "DATA_FUSION_COMPLETE"
    LLM_CLASSIFICATION_READY = "LLM_CLASSIFICATION_READY"
    BUREAU_CHECK_COMPLETE = "BUREAU_CHECK_COMPLETE"


class EventEnvelope(BaseModel):
    event_type: EventType
    session_id: UUID
    timestamp: datetime
    payload: dict[str, Any] = Field(default_factory=dict)
    seq: int = Field(ge=1)


class SessionCreatedPayload(BaseModel):
    campaign_id: str
    status: str = "INITIATED"


class SttChunkCompletePayload(BaseModel):
    chunk_seq: int = Field(ge=1)
    transcript: str
    confidence: float = Field(ge=0.0, le=1.0)
    language: str


class CvAgeResultPayload(BaseModel):
    estimated_age: float = Field(ge=0.0)
    confidence: float = Field(ge=0.0, le=1.0)
    delta_from_declared: float = Field(ge=0.0)


class ConsentCapturedPayload(BaseModel):
    phrase: str
    confidence: float = Field(ge=0.0, le=1.0)
    timestamp_in_call_sec: float = Field(ge=0.0)


class RiskScoreReadyPayload(BaseModel):
    risk_band: str
    score: float = Field(ge=0.0, le=1.0)
    model_version: str


class OfferGeneratedPayload(BaseModel):
    offer_id: UUID
    product_code: str
    eligible_amount: float = Field(ge=0.0)
    interest_rate_pa: float = Field(ge=0.0)


class FraudSignalPayload(BaseModel):
    signal_type: str
    severity: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class SessionEndedPayload(BaseModel):
    final_status: str
    duration_seconds: int = Field(ge=0)


class DataFusionCompletePayload(BaseModel):
    fusion_id: str = Field(min_length=1, max_length=64)
    source_count: int = Field(ge=1, le=16)
    fused_fields: int = Field(ge=1)
    confidence: float = Field(ge=0.0, le=1.0)


class LlmClassificationReadyPayload(BaseModel):
    risk_band: Literal["LOW", "MEDIUM", "HIGH", "REJECT"]
    persona_type: Literal[
        "SALARIED_URBAN",
        "SALARIED_RURAL",
        "SELF_EMPLOYED",
        "GIG_WORKER",
        "STUDENT",
        "RETIREE",
    ]
    confidence: float = Field(ge=0.0, le=1.0)
    uncertain: bool = False


class BureauCheckCompletePayload(BaseModel):
    bureau_provider: str = Field(min_length=1, max_length=32)
    score_band: Literal["THIN_FILE", "SUBPRIME", "NEAR_PRIME", "PRIME", "SUPER_PRIME"]
    hit: bool
    response_time_ms: int = Field(ge=0, le=30000)
