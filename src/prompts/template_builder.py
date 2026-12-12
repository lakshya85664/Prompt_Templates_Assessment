
"""Reusable chat and few-shot prompt template construction."""

from __future__ import annotations

from typing import Any

from langchain_core.prompts import (
    ChatPromptTemplate,
    FewShotChatMessagePromptTemplate,
)


DEFAULT_EXAMPLES: list[dict[str, str]] = [
    {"input": "I love this product!", "output": "positive"},
    {"input": "This is terrible.", "output": "negative"},
    {"input": "The product arrived today.", "output": "neutral"},
]


def build_sentiment_template(
    examples: list[dict[str, str]] | None = None,
    version: str = "1.0.0",
) -> ChatPromptTemplate:
    """Build a sentiment classification prompt with few-shot examples."""

    if not isinstance(version, str) or not version.strip():
        raise ValueError("version must be a non-empty string")

    selected_examples = examples if examples is not None else DEFAULT_EXAMPLES

    if not isinstance(selected_examples, list) or not selected_examples:
        raise ValueError("examples must be a non-empty list")

    for index, example in enumerate(selected_examples):
        if not isinstance(example, dict):
            raise ValueError(f"example {index} must be a dictionary")

        if set(example) != {"input", "output"}:
            raise ValueError(
                f"example {index} must contain exactly 'input' and 'output'"
            )

        if not all(
            isinstance(example[key], str) and example[key].strip()
            for key in ("input", "output")
        ):
            raise ValueError(
                f"example {index} input and output must be non-empty strings"
            )

    example_prompt = ChatPromptTemplate.from_messages(
        [
            ("human", "{input}"),
            ("ai", "{output}"),
        ]
    )

    few_shot_prompt = FewShotChatMessagePromptTemplate(
        example_prompt=example_prompt,
        examples=selected_examples,
    )

    template = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                (
                    "Classify sentiment. Reply with exactly one word: "
                    "positive, negative, or neutral. "
                    "Prompt version: {version}."
                ),
            ),
            few_shot_prompt,
            (
                "human",
                "<user_text>\n{text}\n</user_text>",
            ),
        ]
    )

    return template.partial(version=version)


def render_sentiment_prompt(
    template: ChatPromptTemplate,
    text: str,
) -> list[dict[str, Any]]:
    """Render a prompt and return messages in a JSON-friendly structure."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be a non-empty string")

    expected_variables = {"text"}

    if set(template.input_variables) != expected_variables:
        raise ValueError(
            "Template must require exactly the variable 'text'; "
            f"found: {sorted(template.input_variables)}"
        )

    messages = template.invoke({"text": text}).to_messages()

    return [
        {
            "role": message.type,
            "content": message.content,
        }
        for message in messages
    ]
