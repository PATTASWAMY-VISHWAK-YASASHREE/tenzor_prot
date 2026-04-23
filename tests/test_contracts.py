from datetime import UTC, datetime
from uuid import uuid4

from contracts.events import (
    BureauCheckCompletePayload,
    DataFusionCompletePayload,
    EventEnvelope,
    EventType,
    LlmClassificationReadyPayload,
)


def test_event_envelope_accepts_core_fields() -> None:
    envelope = EventEnvelope(
        event_type=EventType.SESSION_CREATED,
        session_id=uuid4(),
        timestamp=datetime.now(UTC),
        payload={"campaign_id": "CMP-001"},
        seq=1,
    )

    assert envelope.event_type == EventType.SESSION_CREATED
    assert envelope.seq == 1
    assert envelope.payload["campaign_id"] == "CMP-001"


def test_event_envelope_rejects_invalid_sequence() -> None:
    try:
        EventEnvelope(
            event_type=EventType.SESSION_ENDED,
            session_id=uuid4(),
            timestamp=datetime.now(UTC),
            payload={},
            seq=0,
        )
    except Exception as exc:
        assert "seq" in str(exc)
    else:
        raise AssertionError("EventEnvelope accepted invalid seq=0")


def test_sprint2_event_types_are_available() -> None:
    assert EventType.DATA_FUSION_COMPLETE.value == "DATA_FUSION_COMPLETE"
    assert EventType.LLM_CLASSIFICATION_READY.value == "LLM_CLASSIFICATION_READY"
    assert EventType.BUREAU_CHECK_COMPLETE.value == "BUREAU_CHECK_COMPLETE"


def test_data_fusion_complete_payload_validation() -> None:
    payload = DataFusionCompletePayload(
        fusion_id="fusion-001",
        source_count=3,
        fused_fields=12,
        confidence=0.93,
    )
    assert payload.source_count == 3

    try:
        DataFusionCompletePayload(
            fusion_id="fusion-002",
            source_count=0,
            fused_fields=5,
            confidence=0.8,
        )
    except Exception as exc:
        assert "source_count" in str(exc)
    else:
        raise AssertionError("DataFusionCompletePayload accepted invalid source_count=0")


def test_llm_classification_ready_payload_validation() -> None:
    payload = LlmClassificationReadyPayload(
        risk_band="MEDIUM",
        persona_type="SALARIED_URBAN",
        confidence=0.81,
        uncertain=False,
    )
    assert payload.risk_band == "MEDIUM"

    try:
        LlmClassificationReadyPayload(
            risk_band="INVALID_RISK_BAND",  # type: ignore[arg-type]
            persona_type="SALARIED_URBAN",
            confidence=0.81,
            uncertain=False,
        )
    except Exception as exc:
        assert "risk_band" in str(exc)
    else:
        raise AssertionError("LlmClassificationReadyPayload accepted invalid risk_band")


def test_bureau_check_complete_payload_validation() -> None:
    payload = BureauCheckCompletePayload(
        bureau_provider="CIBIL",
        score_band="PRIME",
        hit=True,
        response_time_ms=2450,
    )
    assert payload.score_band == "PRIME"

    try:
        BureauCheckCompletePayload(
            bureau_provider="CIBIL",
            score_band="PRIME",
            hit=True,
            response_time_ms=-1,
        )
    except Exception as exc:
        assert "response_time_ms" in str(exc)
    else:
        raise AssertionError("BureauCheckCompletePayload accepted negative response_time_ms")
