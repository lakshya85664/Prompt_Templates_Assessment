
"""Strict validation for LangChain prompt template inputs."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from langchain_core.prompts import ChatPromptTemplate


class PromptValidationError(ValueError):
    """Raised when prompt inputs do not match the template contract."""


def validate_prompt_inputs(
    template: ChatPromptTemplate,
    supplied_values: Mapping[str, Any],
) -> dict[str, Any]:
    """Reject missing and unexpected variables before prompt rendering."""

    if not isinstance(supplied_values, Mapping):
        raise PromptValidationError(
            "Prompt inputs must be supplied as a mapping."
        )

    required = set(template.input_variables)
    supplied = set(supplied_values.keys())

    missing = required - supplied
    extra = supplied - required

    if missing or extra:
        details: list[str] = []

        if missing:
            details.append(f"missing variables: {sorted(missing)}")

        if extra:
            details.append(f"unexpected variables: {sorted(extra)}")

        raise PromptValidationError(
            "Prompt input validation failed: " + "; ".join(details)
        )

    return dict(supplied_values)


def render_validated_prompt(
    template: ChatPromptTemplate,
    supplied_values: Mapping[str, Any],
):
    """Validate inputs and render the LangChain chat prompt."""

    validated_values = validate_prompt_inputs(
        template,
        supplied_values,
    )

    return template.invoke(validated_values)
