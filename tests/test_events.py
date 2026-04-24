import pytest
from pydantic import ValidationError
from uuid import uuid4

from contracts.events import (
    PanVerificationCompletePayload,
    AadhaarExtractionCompletePayload,
    FinancialDataReadyPayload,
    OfferGeneratedPayload,
    BureauCheckCompletePayload,
    KfsGeneratedPayload,
    AgreementSignedPayload,
)

def test_pan_verification_payload_valid():
    payload = PanVerificationCompletePayload(
        pan_number="ABCDE1234F",
        is_valid=True,
        name_match_score=0.95,
        provider_response_time_ms=120
    )
    assert payload.pan_number == "ABCDE1234F"
    assert payload.name_match_score == 0.95

def test_pan_verification_payload_invalid_length():
    with pytest.raises(ValidationError):
        PanVerificationCompletePayload(
            pan_number="ABCDE1234",  # Only 9 chars
            is_valid=True,
            name_match_score=0.95,
            provider_response_time_ms=120
        )

def test_aadhaar_extraction_payload_valid():
    payload = AadhaarExtractionCompletePayload(
        is_successful=True,
        address_match_score=0.88,
        extracted_dob="1990-01-01",
        has_photo=True
    )
    assert payload.is_successful is True
    assert payload.has_photo is True

def test_aadhaar_extraction_payload_invalid_score():
    with pytest.raises(ValidationError):
        AadhaarExtractionCompletePayload(
            is_successful=True,
            address_match_score=1.5,  # Must be <= 1.0
        )

def test_financial_data_ready_valid():
    payload = FinancialDataReadyPayload(
        source="ACCOUNT_AGGREGATOR",
        average_balance_6m=45000.50,
        emi_bounces_3m=0,
        salary_credits_3m=3
    )
    assert payload.source == "ACCOUNT_AGGREGATOR"

def test_financial_data_ready_invalid_source():
    with pytest.raises(ValidationError):
        FinancialDataReadyPayload(
            source="INVALID_SOURCE",
            average_balance_6m=45000.50,
            emi_bounces_3m=0,
            salary_credits_3m=3
        )

def test_offer_generated_payload_rbi_fields():
    offer_id = uuid4()
    payload = OfferGeneratedPayload(
        offer_id=offer_id,
        product_code="PL_SALARIED_T1",
        eligible_amount=200000.0,
        interest_rate_pa=14.5,
        processing_fee_inr=2000.0,
        apr=15.8,
        emi_inr=9651.0,
        kfs_generation_required=True
    )
    assert payload.apr == 15.8
    assert payload.kfs_generation_required is True

def test_bureau_check_payload_cibil_score():
    payload = BureauCheckCompletePayload(
        bureau_provider="CIBIL",
        score_band="PRIME",
        cibil_score=750,
        hit=True,
        response_time_ms=250
    )
    assert payload.cibil_score == 750

def test_bureau_check_payload_invalid_cibil_score():
    with pytest.raises(ValidationError):
        BureauCheckCompletePayload(
            bureau_provider="CIBIL",
            score_band="PRIME",
            cibil_score=950,  # Max is 900
            hit=True,
            response_time_ms=250
        )

def test_kfs_generated_payload():
    doc_id = uuid4()
    payload = KfsGeneratedPayload(
        document_id=doc_id,
        s3_url="s3://bucket/kfs/123.pdf",
        generation_time_ms=500
    )
    assert payload.document_id == doc_id

def test_agreement_signed_payload():
    doc_id = uuid4()
    payload = AgreementSignedPayload(
        document_id=doc_id,
        esign_provider="DIGIO",
        status="SIGNED",
        signed_s3_url="s3://bucket/agreements/123_signed.pdf"
    )
    assert payload.status == "SIGNED"
