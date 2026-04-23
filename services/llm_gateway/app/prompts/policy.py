from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PromptPolicy:
    version: str
    base_prompt_version: str
    allowed_deltas: tuple[str, ...]
    allowed_templates: tuple[str, ...]


@dataclass(frozen=True)
class PromptValidationResult:
    valid: bool
    reason: str | None = None


def load_prompt_policy(
    policy_path: str,
    *,
    expected_version: str | None = None,
) -> PromptPolicy | None:
    path = Path(policy_path)
    if not path.exists():
        return None

    payload = json.loads(path.read_text(encoding="utf-8"))
    policy = PromptPolicy(
        version=str(payload.get("version", "")).strip() or "v1",
        base_prompt_version=str(payload.get("base_prompt_version", "")).strip()
        or "v1",
        allowed_deltas=tuple(payload.get("allowed_deltas", [])),
        allowed_templates=tuple(payload.get("allowed_templates", [])),
    )
    if expected_version and policy.version != expected_version:
        raise ValueError(
            f"prompt_policy_version_mismatch:expected={expected_version},actual={policy.version}"
        )
    return policy


def validate_delta(delta_id: str | None, policy: PromptPolicy | None) -> PromptValidationResult:
    if delta_id is None:
        return PromptValidationResult(valid=True)
    normalized = delta_id.strip()
    if not normalized:
        return PromptValidationResult(valid=True)
    if policy is None:
        return PromptValidationResult(valid=False, reason="policy_not_available")
    if normalized in set(policy.allowed_deltas):
        return PromptValidationResult(valid=True)
    return PromptValidationResult(valid=False, reason=f"delta_not_allowed:{normalized}")


def validate_template(
    template_name: str | None,
    policy: PromptPolicy | None,
) -> PromptValidationResult:
    if template_name is None:
        return PromptValidationResult(valid=True)
    normalized = template_name.strip()
    if not normalized:
        return PromptValidationResult(valid=True)
    if policy is None:
        return PromptValidationResult(valid=False, reason="policy_not_available")
    if normalized in set(policy.allowed_templates):
        return PromptValidationResult(valid=True)
    return PromptValidationResult(
        valid=False,
        reason=f"template_not_allowed:{normalized}",
    )