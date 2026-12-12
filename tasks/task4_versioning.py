
"""Task 4: Demonstrate semantic prompt version storage and loading."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.prompts.versioning import (  # noqa: E402
    PromptVersionError,
    PromptVersionStore,
)


def main() -> None:
    prompt_root = PROJECT_ROOT / "prompts"
    sentiment_dir = prompt_root / "sentiment"

    evidence_dir = PROJECT_ROOT / "evidence" / "logs"
    trace_dir = PROJECT_ROOT / "traces"

    evidence_dir.mkdir(parents=True, exist_ok=True)
    trace_dir.mkdir(parents=True, exist_ok=True)

    store = PromptVersionStore(prompt_root)

    versions = ["1.0.0", "1.1.0"]
    loaded_prompts = []

    for version in versions:
        prompt = store.load("sentiment", version)
        loaded_prompts.append(
            {
                "version": prompt["version"],
                "description": prompt["description"],
                "status": prompt["status"],
            }
        )

    available_versions = store.list_versions("sentiment")

    # Verify that an unavailable version is rejected.
    missing_version_rejected = False

    try:
        store.load("sentiment", "9.9.9")
    except PromptVersionError:
        missing_version_rejected = True

    if not missing_version_rejected:
        raise AssertionError("Missing prompt version was not rejected")

    trace = {
        "task": "task4_versioning",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prompt_name": "sentiment",
        "loaded_versions": loaded_prompts,
        "available_versions": available_versions,
        "missing_version_rejected": missing_version_rejected,
        "versioning_strategy": "MAJOR.MINOR.PATCH",
        "status": "passed",
    }

    trace_path = trace_dir / "task4_versioning.json"
    trace_path.write_text(
        json.dumps(trace, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    log_lines = [
        "TASK 4 - SEMANTIC PROMPT VERSIONING",
        "Overall status: PASSED",
        "Versioning format: MAJOR.MINOR.PATCH",
        "",
        "Loaded prompt versions:",
    ]

    for prompt in loaded_prompts:
        log_lines.append(
            f"- {prompt['version']}: {prompt['description']}"
        )

    log_lines.extend(
        [
            "",
            f"Available versions: {available_versions}",
            f"Missing version rejected: {missing_version_rejected}",
            "Prompt files are stored as JSON.",
            "Existing versions are immutable by default.",
            f"Trace: {trace_path.relative_to(PROJECT_ROOT)}",
        ]
    )

    log_path = evidence_dir / "task4_versioning.txt"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print("=" * 65)
    print("TASK 4 - SEMANTIC PROMPT VERSIONING")
    print("=" * 65)

    for prompt in loaded_prompts:
        print(
            f"\nLoaded version: {prompt['version']}"
            f"\nDescription: {prompt['description']}"
        )

    print(f"\nAvailable versions: {available_versions}")
    print(f"Missing version rejected: {missing_version_rejected}")
    print(f"Evidence: {log_path}")
    print(f"Trace: {trace_path}")
    print("=" * 65)
    print("TASK 4 COMPLETED")


if __name__ == "__main__":
    main()
