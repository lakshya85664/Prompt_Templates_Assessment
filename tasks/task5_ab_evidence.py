
"""Task 5: Run a 20-case A/B evaluation using Google Gemini."""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from src.evaluation.ab_testing import compare_prompt_versions
from src.prompts.versioning import PromptVersionStore


def normalize_response(content) -> str:
    """Normalize a LangChain response into plain text."""

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                parts.append(block["text"])

        return " ".join(parts).strip()

    raise ValueError("Unsupported model response content type.")


def main() -> None:
    load_dotenv(PROJECT_ROOT / ".env")

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Configure it in the project .env file."
        )

    evidence_dir = PROJECT_ROOT / "evidence" / "logs"
    output_dir = PROJECT_ROOT / "evidence" / "outputs"
    trace_dir = PROJECT_ROOT / "traces"

    for directory in (evidence_dir, output_dir, trace_dir):
        directory.mkdir(parents=True, exist_ok=True)

    dataset_path = (
        PROJECT_ROOT / "prompts" / "evaluation" / "cases.json"
    )
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    cases = dataset["cases"]

    if len(cases) != 20:
        raise ValueError(
            "The fixed A/B dataset must contain exactly 20 cases."
        )

    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=api_key,
        temperature=0,
        timeout=20,
        max_retries=0,
    )

    # Shared rate limiter for every actual Gemini request.
    # It applies to both prompt versions and all retries.
    last_request_time = [0.0]
    request_interval_seconds = 4.5

    def invoke(messages):
        elapsed = time.monotonic() - last_request_time[0]
        remaining = request_interval_seconds - elapsed

        if remaining > 0:
            time.sleep(remaining)

        # Record the request start time before invoking Gemini.
        last_request_time[0] = time.monotonic()

        response = model.invoke(messages)
        return normalize_response(response.content)

    store = PromptVersionStore(PROJECT_ROOT / "prompts")

    print("=" * 70)
    print("TASK 5 - A/B PROMPT EVALUATION")
    print("=" * 70)
    print(f"Dataset: {dataset['dataset_name']}")
    print(f"Dataset cases: {len(cases)}")
    print("Prompt versions: 1.0.0 vs 1.1.0")
    print("Provider: Google Gemini")
    print("Model: gemini-3.5-flash-lite")
    print("Temperature: 0")
    print("Maximum planned model calls: 40")
    print(f"Request interval: {request_interval_seconds} seconds")
    print("\nStarting evaluation. This may take several minutes.")
    print("Quota errors may trigger additional retry delays.")

    started = datetime.now(timezone.utc)

    comparison = compare_prompt_versions(
        store=store,
        prompt_name="sentiment",
        version_a="1.0.0",
        version_b="1.1.0",
        cases=cases,
        invoke=invoke,
    )

    finished = datetime.now(timezone.utc)

    comparison["provider"] = "Google Gemini"
    comparison["model"] = "gemini-3.5-flash-lite"
    comparison["temperature"] = 0
    comparison["dataset_name"] = dataset["dataset_name"]
    comparison["dataset_version"] = dataset["dataset_version"]
    comparison["started_at"] = started.isoformat()
    comparison["finished_at"] = finished.isoformat()
    comparison["elapsed_seconds"] = round(
        (finished - started).total_seconds(),
        3,
    )

    trace_path = trace_dir / "task5_ab_evidence.json"
    trace_path.write_text(
        json.dumps(comparison, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    summary = [
        "TASK 5 - A/B PROMPT EVALUATION",
        f"Dataset: {dataset['dataset_name']}",
        f"Cases per version: {len(cases)}",
        "Provider: Google Gemini",
        "Model: gemini-3.5-flash-lite",
        "",
    ]

    for key in ("version_a", "version_b"):
        result = comparison[key]

        summary.extend(
            [
                f"Version: {result['version']}",
                f"Correct: {result['correct']}/{result['total_cases']}",
                f"Incorrect: {result['incorrect']}",
                f"Accuracy: {result['accuracy_percent']}%",
                f"Successful calls: {result['successful_calls']}",
                f"Failed cases: {result['failed_cases']}",
                f"Average latency: {result['average_latency_seconds']}",
                f"Prediction counts: {result['prediction_counts']}",
                "",
            ]
        )

    summary.extend(
        [
            f"Winner: {comparison['winner']}",
            f"Reason: {comparison['winner_reason']}",
            f"Elapsed seconds: {comparison['elapsed_seconds']}",
            f"Trace: {trace_path.relative_to(PROJECT_ROOT)}",
        ]
    )

    log_path = evidence_dir / "task5_ab_evidence.txt"
    log_path.write_text(
        "\n".join(summary) + "\n",
        encoding="utf-8",
    )

    print("\nRESULTS")
    print("-" * 70)

    for key in ("version_a", "version_b"):
        result = comparison[key]

        print(
            f"Version {result['version']}: "
            f"{result['correct']}/{result['total_cases']} correct "
            f"({result['accuracy_percent']}%)"
        )
        print(
            f"Average latency: "
            f"{result['average_latency_seconds']} seconds"
        )
        print(f"Successful calls: {result['successful_calls']}")
        print(f"Failed cases: {result['failed_cases']}")

    print("-" * 70)
    print(f"Winner: {comparison['winner']}")
    print(f"Reason: {comparison['winner_reason']}")
    print(f"Elapsed: {comparison['elapsed_seconds']} seconds")
    print(f"Evidence: {log_path}")
    print(f"Trace: {trace_path}")
    print("=" * 70)
    print("TASK 5 COMPLETED")


if __name__ == "__main__":
    main()
