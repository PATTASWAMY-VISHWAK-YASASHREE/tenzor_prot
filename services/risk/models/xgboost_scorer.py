"""Deterministic Sprint 2 risk-scoring stubs.

This module provides a predictable scorer API surface that mimics a model call
without loading XGBoost artifacts or invoking external services.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RiskScore:
    """Stubbed risk-scoring output."""

    score: float
    risk_band: str
    model_version: str


class XGBoostScorer:
    """Deterministic replacement for a production XGBoost risk model."""

    def __init__(self, model_version: str = "sprint2-xgb-stub-v1") -> None:
        self._model_version = model_version

    def score(self, features: dict[str, float]) -> RiskScore:
        """Return a bounded and deterministic score payload for tests."""
        _ = features
        score = 0.42
        return RiskScore(
            score=score,
            risk_band="MEDIUM" if score >= 0.4 else "LOW",
            model_version=self._model_version,
        )
