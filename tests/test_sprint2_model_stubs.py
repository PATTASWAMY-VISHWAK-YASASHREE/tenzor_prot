from services.cv.models import AgeEstimator
from services.risk.integrations import BureauSandboxClient
from services.risk.models import XGBoostScorer


def test_age_estimator_returns_deterministic_output() -> None:
    estimator = AgeEstimator()

    first = estimator.estimate(image_b64="ZmFrZS1pbWFnZQ==", frame_seq=1)
    second = estimator.estimate(image_b64="ZmFrZS1pbWFnZQ==", frame_seq=1)

    assert first == second
    assert first.estimated_age == 31.5
    assert first.confidence == 0.93
    assert first.model_version == "sprint2-age-stub-v1"


def test_xgboost_scorer_returns_bounded_deterministic_shape() -> None:
    scorer = XGBoostScorer()

    result = scorer.score({"income_ratio": 0.3, "dti": 0.4})
    repeat = scorer.score({"income_ratio": 0.3, "dti": 0.4})

    assert result == repeat
    assert 0.0 <= result.score <= 1.0
    assert result.risk_band in {"LOW", "MEDIUM", "HIGH"}
    assert result.model_version == "sprint2-xgb-stub-v1"


def test_bureau_sandbox_client_returns_deterministic_payload() -> None:
    client = BureauSandboxClient()

    snapshot = client.fetch_snapshot(applicant_id="APP-001")
    repeated = client.fetch_snapshot(applicant_id="APP-001")

    assert snapshot == repeated
    assert snapshot.bureau_id == "bureau-APP-001"
    assert snapshot.score == 685
    assert snapshot.delinquency_flag is False
    assert snapshot.source == "sandbox-stub"
