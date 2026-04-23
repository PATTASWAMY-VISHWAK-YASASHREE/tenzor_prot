"""Deterministic Sprint 2 bureau sandbox client stubs.

This module mimics bureau data retrieval while guaranteeing zero network usage
and stable output for local and CI test runs.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class BureauSnapshot:
    """Stubbed bureau payload used by Sprint 2 tests."""

    bureau_id: str
    score: int
    delinquency_flag: bool
    source: str


class BureauSandboxClient:
    """Local deterministic bureau client with no outbound requests."""

    def fetch_snapshot(self, *, applicant_id: str) -> BureauSnapshot:
        """Return a stable bureau snapshot for a given applicant identifier."""
        if not applicant_id:
            raise ValueError("applicant_id must not be empty")

        return BureauSnapshot(
            bureau_id=f"bureau-{applicant_id}",
            score=685,
            delinquency_flag=False,
            source="sandbox-stub",
        )
