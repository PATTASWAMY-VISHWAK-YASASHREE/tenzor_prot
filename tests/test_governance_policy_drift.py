import json
from pathlib import Path

REQUIRED_GOVERNED_ENDPOINTS = {
    "stt.transcribe",
    "cv.analyze-frame",
    "risk.score",
    "offer.generate",
    "offer.get",
    "consent.capture",
    "data_fusion.aggregate",
    "llm_gateway.classify",
}


def test_service_endpoints_allowlist_contains_required_governed_endpoints() -> None:
    policy_path = (
        Path(__file__).resolve().parents[1]
        / "infra"
        / "policies"
        / "agent-governance"
        / "service-endpoints-standard.json"
    )
    payload = json.loads(policy_path.read_text(encoding="utf-8"))
    allowed_endpoints = set(payload["allowed_endpoints"])
    missing = REQUIRED_GOVERNED_ENDPOINTS - allowed_endpoints

    assert not missing, (
        "Missing required governed endpoints in allowlist: "
        + ", ".join(sorted(missing))
    )
