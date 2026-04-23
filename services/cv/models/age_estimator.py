"""Deterministic Sprint 2 age-estimation stubs.

This module intentionally avoids loading CV models and instead returns stable
outputs for repeatable local development and test runs.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class AgeEstimate:
    """Stubbed age-estimation result."""

    estimated_age: float
    confidence: float
    model_version: str


class AgeEstimator:
    """Deterministic replacement for a production age-estimation model."""

    def __init__(self, model_version: str = "sprint2-age-stub-v1") -> None:
        self._model_version = model_version

    def estimate(self, *, image_b64: str, frame_seq: int) -> AgeEstimate:
        """Return a stable synthetic estimate without external dependencies."""
        if not image_b64:
            raise ValueError("image_b64 must not be empty")
        if frame_seq < 1:
            raise ValueError("frame_seq must be >= 1")

        return AgeEstimate(
            estimated_age=31.5,
            confidence=0.93,
            model_version=self._model_version,
        )
