
"""Unit tests for strict prompt input validation."""

import pytest

from src.prompts.template_builder import build_sentiment_template
from src.prompts.validation import (
    PromptValidationError,
    render_validated_prompt,
    validate_prompt_inputs,
)


@pytest.fixture
def template():
    return build_sentiment_template(version="1.0.0")


def test_valid_input_is_accepted(template):
    result = validate_prompt_inputs(
        template,
        {"text": "This is excellent."},
    )

    assert result == {"text": "This is excellent."}


def test_valid_input_renders_prompt(template):
    result = render_validated_prompt(
        template,
        {"text": "This is excellent."},
    )

    messages = result.to_messages()

    assert len(messages) == 8
    assert "This is excellent." in messages[-1].content


def test_missing_variable_is_rejected(template):
    with pytest.raises(
        PromptValidationError,
        match="missing variables",
    ):
        validate_prompt_inputs(template, {})


def test_extra_variable_is_rejected(template):
    with pytest.raises(
        PromptValidationError,
        match="unexpected variables",
    ):
        validate_prompt_inputs(
            template,
            {
                "text": "Good experience.",
                "unexpected": "extra",
            },
        )


def test_missing_and_extra_variables_are_both_reported(template):
    with pytest.raises(PromptValidationError) as error:
        validate_prompt_inputs(
            template,
            {"unexpected": "extra"},
        )

    assert "missing variables" in str(error.value)
    assert "unexpected variables" in str(error.value)


def test_partial_variable_override_is_rejected(template):
    with pytest.raises(
        PromptValidationError,
        match="unexpected variables",
    ):
        validate_prompt_inputs(
            template,
            {
                "text": "Good experience.",
                "version": "9.9.9",
            },
        )


def test_non_mapping_input_is_rejected(template):
    with pytest.raises(
        PromptValidationError,
        match="mapping",
    ):
        validate_prompt_inputs(template, "plain text")


def test_input_mapping_is_returned_without_modification(template):
    supplied = {"text": "Helpful staff."}

    result = validate_prompt_inputs(template, supplied)

    assert result == supplied
    assert supplied == {"text": "Helpful staff."}


def test_validation_rejects_none(template):
    with pytest.raises(PromptValidationError):
        validate_prompt_inputs(template, None)
