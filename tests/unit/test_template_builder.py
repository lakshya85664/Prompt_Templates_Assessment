
"""Unit tests for Task 1 prompt template construction."""

import pytest
from langchain_core.prompts import ChatPromptTemplate

from src.prompts.template_builder import (
    build_sentiment_template,
    render_sentiment_prompt,
)


def test_builds_chat_prompt_template():
    template = build_sentiment_template()

    assert isinstance(template, ChatPromptTemplate)


def test_template_has_required_text_variable():
    template = build_sentiment_template()

    assert template.input_variables == ["text"]


def test_version_is_a_partial_variable():
    template = build_sentiment_template(version="1.2.0")

    assert template.partial_variables["version"] == "1.2.0"
    assert "version" not in template.input_variables


def test_few_shot_examples_are_included():
    template = build_sentiment_template()

    messages = template.invoke(
        {"text": "I enjoyed the experience."}
    ).to_messages()

    assert len(messages) == 8
    assert messages[0].type == "system"
    assert messages[-1].type == "human"


def test_render_returns_json_friendly_messages():
    template = build_sentiment_template()

    messages = render_sentiment_prompt(
        template,
        "The experience was wonderful.",
    )

    assert len(messages) == 8
    assert messages[-1]["role"] == "human"
    assert "wonderful" in messages[-1]["content"]


def test_missing_required_variable_fails():
    template = build_sentiment_template()

    with pytest.raises(KeyError, match="text"):
        template.invoke({})


def test_empty_input_is_rejected():
    template = build_sentiment_template()

    with pytest.raises(ValueError, match="non-empty"):
        render_sentiment_prompt(template, "  ")


def test_empty_examples_are_rejected():
    with pytest.raises(ValueError, match="non-empty"):
        build_sentiment_template(examples=[])


def test_invalid_example_is_rejected():
    with pytest.raises(ValueError, match="exactly"):
        build_sentiment_template(
            examples=[
                {
                    "input": "Good service",
                    "output": "positive",
                    "extra": "unexpected",
                }
            ]
        )


def test_empty_version_is_rejected():
    with pytest.raises(ValueError, match="version"):
        build_sentiment_template(version="")
