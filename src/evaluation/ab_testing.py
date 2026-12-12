
"""Fixed-dataset A/B evaluation for semantic prompt versions."""

from __future__ import annotations

import time
from collections import Counter
from typing import Any, Callable

from src.prompts.injection_defence import validate_sentiment_output
from src.prompts.versioning import PromptVersionStore


class EvaluationError(RuntimeError):
    """Raised when the A/B evaluation cannot be completed."""


def build_evaluation_messages(
    definition: dict[str, Any],
    text: str,
) -> list[tuple[str, str]]:
    """Build trusted system and untrusted user messages from a definition."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Evaluation text must be non-empty.")

    user_template = definition["user_template"]

    if user_template.count("{text}") != 1:
        raise ValueError(
            "Prompt user_template must contain exactly one {text} variable."
        )

    safe_text = (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#x27;")
    )

    user_content = user_template.replace("{text}", safe_text)

    return [
        ("system", definition["system_prompt"]),
        ("human", user_content),
    ]


def _invoke_with_retry(
    invoke: Callable[[list[tuple[str, str]]], str],
    messages: list[tuple[str, str]],
    *,
    max_attempts: int,
    base_delay: float,
) -> str:
    """Perform bounded retries, respecting Gemini quota retry hints."""

    import re

    last_error: Exception | None = None

    for attempt in range(max_attempts):
        try:
            return invoke(messages)

        except Exception as exc:
            last_error = exc
            error_text = str(exc)

            if attempt >= max_attempts - 1:
                break

            # Respect provider-supplied retry delays when available.
            retry_match = re.search(
                r"retry in\s+(\d+(?:\.\d+)?)s",
                error_text,
                re.IGNORECASE,
            )

            if retry_match:
                delay = float(retry_match.group(1)) + 1.0
            else:
                delay = min(base_delay * (2 ** attempt), 30.0)

            # Never wait indefinitely.
            time.sleep(min(delay, 65.0))

    raise EvaluationError(
        f"Model invocation failed after {max_attempts} attempts: "
        f"{last_error}"
    ) from last_error


def evaluate_prompt_version(
    definition: dict[str, Any],
    cases: list[dict[str, str]],
    invoke: Callable[[list[tuple[str, str]]], str],
    *,
    max_attempts: int = 2,
    request_interval_seconds: float = 0.0,
    base_delay: float = 0.25,
    max_cases: int = 20,
    max_input_characters: int = 20_000,
) -> dict[str, Any]:
    """Evaluate one prompt version on a fixed dataset."""

    if not cases or len(cases) > max_cases:
        raise EvaluationError(
            f"Evaluation requires between 1 and {max_cases} cases."
        )

    if max_attempts < 1 or max_attempts > 3:
        raise EvaluationError("max_attempts must be between 1 and 3.")

    if request_interval_seconds < 0:
        raise EvaluationError(
            "request_interval_seconds cannot be negative."
        )

    total_characters = sum(len(case["text"]) for case in cases)

    if total_characters > max_input_characters:
        raise EvaluationError("Evaluation input character budget exceeded.")

    allowed = set(definition["allowed_outputs"])

    if allowed != {"positive", "negative", "neutral"}:
        raise EvaluationError("Unexpected allowed sentiment labels.")

    results: list[dict[str, Any]] = []
    latencies: list[float] = []
    successful_calls = 0
    last_request_time = None

    for case in cases:
        messages = build_evaluation_messages(
            definition,
            case["text"],
        )

        # Optional interval limiter.
        # Unit tests use the default value of zero.
        if last_request_time is not None:
            elapsed_since_request = (
                time.monotonic() - last_request_time
            )
            remaining = request_interval_seconds - elapsed_since_request

            if remaining > 0:
                time.sleep(remaining)

        last_request_time = time.monotonic()

        started = time.perf_counter()

        try:
            output = _invoke_with_retry(
                invoke,
                messages,
                max_attempts=max_attempts,
                base_delay=base_delay,
            )

            prediction = validate_sentiment_output(output)

            if prediction not in allowed:
                raise ValueError(
                    "Prediction is outside the prompt label set."
                )

            latency = time.perf_counter() - started
            latencies.append(latency)
            successful_calls += 1

            results.append(
                {
                    "case_id": case["id"],
                    "expected": case["expected"],
                    "prediction": prediction,
                    "correct": prediction == case["expected"],
                    "latency_seconds": round(latency, 4),
                    "status": "completed",
                }
            )

        except Exception as exc:
            latency = time.perf_counter() - started

            results.append(
                {
                    "case_id": case["id"],
                    "expected": case["expected"],
                    "prediction": None,
                    "correct": False,
                    "latency_seconds": round(latency, 4),
                    "status": "failed",
                    "error": str(exc),
                }
            )

    correct = sum(item["correct"] for item in results)
    total = len(cases)

    prediction_counts = Counter(
        item["prediction"]
        for item in results
        if item["prediction"] is not None
    )

    return {
        "version": definition["version"],
        "total_cases": total,
        "correct": correct,
        "incorrect": total - correct,
        "accuracy": round(correct / total, 4),
        "accuracy_percent": round(correct / total * 100, 2),
        "successful_calls": successful_calls,
        "failed_cases": total - successful_calls,
        "average_latency_seconds": (
            round(sum(latencies) / len(latencies), 4)
            if latencies
            else None
        ),
        "prediction_counts": dict(prediction_counts),
        "results": results,
    }


def compare_prompt_versions(
    store: PromptVersionStore,
    prompt_name: str,
    version_a: str,
    version_b: str,
    cases: list[dict[str, str]],
    invoke: Callable[[list[tuple[str, str]]], str],
    *,
    request_interval_seconds: float = 0.0,
) -> dict[str, Any]:
    """Evaluate two prompt versions and select the measured winner."""

    if len(cases) != 20:
        raise EvaluationError(
            "A/B evidence requires exactly 20 evaluation cases."
        )

    if request_interval_seconds < 0:
        raise EvaluationError(
            "request_interval_seconds cannot be negative."
        )

    definition_a = store.load(prompt_name, version_a)
    definition_b = store.load(prompt_name, version_b)

    result_a = evaluate_prompt_version(
        definition_a,
        cases,
        invoke,
        max_attempts=3,
        request_interval_seconds=request_interval_seconds,
        base_delay=2.0,
    )

    result_b = evaluate_prompt_version(
        definition_b,
        cases,
        invoke,
        max_attempts=3,
        request_interval_seconds=request_interval_seconds,
        base_delay=2.0,
    )

    if result_a["accuracy"] > result_b["accuracy"]:
        winner = version_a
        reason = "Higher measured accuracy."

    elif result_b["accuracy"] > result_a["accuracy"]:
        winner = version_b
        reason = "Higher measured accuracy."

    else:
        latency_a = result_a["average_latency_seconds"]
        latency_b = result_b["average_latency_seconds"]

        if latency_a is None or latency_b is None:
            winner = None
            reason = "Accuracy tied; latency unavailable."

        elif latency_a < latency_b:
            winner = version_a
            reason = "Accuracy tied; lower average latency."

        elif latency_b < latency_a:
            winner = version_b
            reason = "Accuracy tied; lower average latency."

        else:
            winner = None
            reason = "Accuracy and latency tied."

    return {
        "prompt_name": prompt_name,
        "dataset_cases": len(cases),
        "total_planned_model_calls": len(cases) * 2,
        "version_a": result_a,
        "version_b": result_b,
        "winner": winner,
        "winner_reason": reason,
        "comparison_status": "completed",
    }
