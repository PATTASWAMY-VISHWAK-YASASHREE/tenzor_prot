from __future__ import annotations

import re
from dataclasses import dataclass

_TEMPLATE_VAR_PATTERN = re.compile(r"\$\{(\w+)\}")


@dataclass(frozen=True)
class PromptTemplate:
    name: str
    template: str
    required_variables: tuple[str, ...]


CLASSIFICATION_TEMPLATES: dict[str, PromptTemplate] = {
    "labels_only": PromptTemplate(
        name="labels_only",
        template=(
            "Return only one label from this set: ${labels}. "
            "Do not invent new labels."
        ),
        required_variables=("labels",),
    ),
    "risk_first": PromptTemplate(
        name="risk_first",
        template=(
            "Prioritize risk-relevant indicators in the text when selecting a label. "
            "Available labels: ${labels}."
        ),
        required_variables=("labels",),
    ),
}


def resolve_template(name: str, variables: dict[str, str]) -> str:
    template = CLASSIFICATION_TEMPLATES.get(name)
    if template is None:
        raise ValueError(f"unknown_template:{name}")

    missing_required = [
        variable for variable in template.required_variables if variable not in variables
    ]
    if missing_required:
        missing_fragment = ",".join(missing_required)
        raise ValueError(f"missing_template_variables:{missing_fragment}")

    referenced_variables = set(_TEMPLATE_VAR_PATTERN.findall(template.template))
    missing_referenced = sorted(
        variable for variable in referenced_variables if variable not in variables
    )
    if missing_referenced:
        missing_fragment = ",".join(missing_referenced)
        raise ValueError(f"missing_template_variables:{missing_fragment}")

    return _TEMPLATE_VAR_PATTERN.sub(
        lambda match: str(variables[match.group(1)]),
        template.template,
    )