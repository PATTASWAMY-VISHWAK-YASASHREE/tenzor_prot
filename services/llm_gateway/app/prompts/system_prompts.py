from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SystemPromptBase:
    version: str
    text: str
    description: str


STABLE_CLASSIFY_PROMPT = SystemPromptBase(
    version="v1",
    description="Stable baseline prompt for gateway classification.",
    text=(
        "You are a policy-aware text classification assistant for financial workflows. "
        "Select exactly one label from the provided labels. "
        "Prefer conservative and compliance-safe classification when ambiguous."
    ),
)


PROMPT_DELTAS: dict[str, str] = {
    "regulatory_context": (
        "Give additional weight to regulatory and customer-protection implications."
    ),
    "fraud_focus": (
        "Elevate indicators of fraud or social engineering in classification decisions."
    ),
    "concise_reasoning": "Keep rationale concise, factual, and grounded in the input text.",
}


def build_system_prompt(
    base_prompt: SystemPromptBase,
    *,
    delta: str | None = None,
    template: str | None = None,
) -> str:
    sections: list[str] = [base_prompt.text.strip()]

    if template and template.strip():
        sections.append(f"Template guidance:\n{template.strip()}")

    if delta and delta.strip():
        sections.append(f"Policy delta:\n{delta.strip()}")

    return "\n\n".join(sections)