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
    # New RBI Identity & Financial Inputs
    PAN_VERIFICATION_COMPLETE = "PAN_VERIFICATION_COMPLETE"
    AADHAAR_EXTRACTION_COMPLETE = "AADHAAR_EXTRACTION_COMPLETE"
    FINANCIAL_DATA_READY = "FINANCIAL_DATA_READY"
    # New RBI Contract Outputs
    KFS_GENERATED = "KFS_GENERATED"
    AGREEMENT_SIGNED = "AGREEMENT_SIGNED"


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
    processing_fee_inr: float = Field(default=0.0, ge=0.0)
    apr: float = Field(default=0.0, ge=0.0)
    emi_inr: float = Field(default=0.0, ge=0.0)
    kfs_generation_required: bool = True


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
    cibil_score: int | None = Field(default=None, ge=300, le=900)
    hit: bool
    response_time_ms: int = Field(ge=0, le=30000)


# --- New RBI-Compliant Event Payloads ---

class PanVerificationCompletePayload(BaseModel):
    pan_number: str = Field(min_length=10, max_length=10)
    is_valid: bool
    name_match_score: float = Field(ge=0.0, le=1.0)
    provider_response_time_ms: int = Field(ge=0)


class AadhaarExtractionCompletePayload(BaseModel):
    is_successful: bool
    address_match_score: float = Field(ge=0.0, le=1.0)
    extracted_dob: str | None = None
    has_photo: bool = False


class FinancialDataReadyPayload(BaseModel):
    source: Literal["ACCOUNT_AGGREGATOR", "PARSED_BANK_STATEMENT", "EPFO", "GSTN"]
    average_balance_6m: float = Field(ge=0.0)
    emi_bounces_3m: int = Field(ge=0)
    salary_credits_3m: int = Field(ge=0)


class KfsGeneratedPayload(BaseModel):
    document_id: UUID
    s3_url: str
    generation_time_ms: int = Field(ge=0)


class AgreementSignedPayload(BaseModel):
    document_id: UUID
    esign_provider: str
    status: Literal["PENDING", "SIGNED", "REJECTED", "EXPIRED"]
    signed_s3_url: str | None = None
