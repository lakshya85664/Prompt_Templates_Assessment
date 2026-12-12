
"""Prompt injection defence through data isolation and output validation."""

from __future__ import annotations

import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from langchain_core.prompts import ChatPromptTemplate

from src.prompts.template_builder import build_sentiment_template
from src.prompts.validation import render_validated_prompt


ALLOWED_LABELS = {"positive", "negative", "neutral"}


def escape_untrusted_text(user_text: str) -> str:
    """Escape markup characters in untrusted user text."""

    if not isinstance(user_text, str):
        raise ValueError("user_text must be a string")

    if not user_text.strip():
        raise ValueError("user_text must not be empty")

    return html.escape(user_text, quote=True)


def build_defensive_template(
    version: str = "1.0.0",
) -> ChatPromptTemplate:
    """Build a prompt that separates trusted instructions from user data."""

    return build_sentiment_template(version=version)


def render_defensive_prompt(
    template: ChatPromptTemplate,
    user_text: str,
):
    """Escape user content, validate inputs, and render the prompt."""

    safe_text = escape_untrusted_text(user_text)

    return render_validated_prompt(
        template,
        {"text": safe_text},
    )


def validate_sentiment_output(output: Any) -> str:
    """Accept only one of the explicitly permitted sentiment labels."""

    if not isinstance(output, str):
        raise ValueError("Model output must be a string")

    normalized = output.strip().lower()

    if normalized not in ALLOWED_LABELS:
        raise ValueError(
            "Invalid model output. Expected exactly one of: "
            f"{sorted(ALLOWED_LABELS)}"
        )

    return normalized


class FailureQuarantine:
    """Append invalid output records to a JSONL quarantine file."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(
        self,
        *,
        input_text: str,
        model_output: Any,
        reason: str,
    ) -> None:
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "input_text": input_text,
            "model_output": (
                model_output
                if isinstance(model_output, (str, int, float, bool))
                else repr(model_output)
            ),
            "reason": reason,
            "status": "quarantined",
        }

        with self.path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def accept_or_quarantine_output(
    output: Any,
    *,
    input_text: str,
    quarantine: FailureQuarantine,
) -> str:
    """Validate model output or quarantine it before raising an error."""

    try:
        return validate_sentiment_output(output)
    except ValueError as exc:
        quarantine.record(
            input_text=input_text,
            model_output=output,
            reason=str(exc),
        )
        raise
