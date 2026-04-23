import hashlib

from fastapi.testclient import TestClient

from services.llm_gateway.app.main import app
from services.llm_gateway.app.prompts import (
    PROMPT_DELTAS,
    STABLE_CLASSIFY_PROMPT,
    build_system_prompt,
    load_prompt_policy,
    resolve_template,
    validate_delta,
    validate_template,
)

_AUTH_HEADERS = {"X-API-Key": "internal-api-key-test"}
client = TestClient(app)


def test_build_system_prompt_appends_delta_and_template_issue_na() -> None:
    prompt = build_system_prompt(
        STABLE_CLASSIFY_PROMPT,
        delta="extra policy context",
        template="labels template",
    )

    assert STABLE_CLASSIFY_PROMPT.text in prompt
    assert "Template guidance" in prompt
    assert "Policy delta" in prompt


def test_prompt_policy_file_loads_issue_na() -> None:
    policy = load_prompt_policy(
        "infra/policies/agent-governance/prompt-policies-v1.json",
        expected_version="v1",
    )

    assert policy is not None
    assert "fraud_focus" in policy.allowed_deltas
    assert "labels_only" in policy.allowed_templates


def test_validate_delta_and_template_issue_na() -> None:
    policy = load_prompt_policy("infra/policies/agent-governance/prompt-policies-v1.json")

    assert validate_delta("fraud_focus", policy).valid is True
    assert validate_template("labels_only", policy).valid is True
    assert validate_delta("unknown_delta", policy).valid is False
    assert validate_template("unknown_template", policy).valid is False


def test_resolve_template_uses_labels_variable_issue_na() -> None:
    rendered = resolve_template("labels_only", {"labels": "APPROVE,REVIEW"})

    assert "APPROVE,REVIEW" in rendered


def test_classify_custom_prompt_metadata_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_PREFERRED_MODEL", "gpt-5-mini")
    monkeypatch.setenv("LLM_AVAILABLE_MODELS", "gpt-5-mini,gpt-4o")
    monkeypatch.setenv("LLM_ENABLE_CUSTOM_PROMPTS", "true")
    monkeypatch.setenv("LLM_PROMPT_POLICY", "v1")
    monkeypatch.setenv("LLM_STRICT_PROMPT_VALIDATION", "false")

    response = client.post(
        "/v1/llm/classify?prompt_delta=fraud_focus&prompt_template=labels_only",
        json={"text": "approve this", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "APPROVE"
    assert "prompt_policy=v1" in payload["rationale"]
    assert "prompt_template=labels_only" in payload["rationale"]
    expected_hash = hashlib.sha256(b"fraud_focus").hexdigest()
    assert f"prompt_delta_sha256={expected_hash}" in payload["rationale"]


def test_classify_strict_prompt_validation_rejects_invalid_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_ENABLE_CUSTOM_PROMPTS", "true")
    monkeypatch.setenv("LLM_PROMPT_POLICY", "v1")
    monkeypatch.setenv("LLM_STRICT_PROMPT_VALIDATION", "true")

    response = client.post(
        "/v1/llm/classify?prompt_delta=unknown_delta",
        json={"text": "approve this", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 400
    assert "invalid_prompt_configuration" in response.json()["detail"]


def test_classify_non_strict_prompt_validation_falls_back_issue_na(monkeypatch) -> None:
    monkeypatch.setenv("LLM_TEST_MODE", "copilot_sdk")
    monkeypatch.setenv("LLM_ENABLE_CUSTOM_PROMPTS", "true")
    monkeypatch.setenv("LLM_PROMPT_POLICY", "v1")
    monkeypatch.setenv("LLM_STRICT_PROMPT_VALIDATION", "false")

    response = client.post(
        "/v1/llm/classify?prompt_delta=unknown_delta",
        json={"text": "approve this", "labels": ["APPROVE", "REVIEW"]},
        headers=_AUTH_HEADERS,
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["label"] == "APPROVE"
    assert "prompt_policy=v1" in payload["rationale"]
    assert "prompt_delta_sha256" not in payload["rationale"]


def test_prompt_delta_registry_contains_research_driven_entries_issue_na() -> None:
    assert "regulatory_context" in PROMPT_DELTAS
    assert "fraud_focus" in PROMPT_DELTAS
    assert "concise_reasoning" in PROMPT_DELTAS
