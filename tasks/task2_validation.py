
"""Task 2: Demonstrate strict prompt variable validation."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.prompts.template_builder import build_sentiment_template  # noqa: E402
from src.prompts.validation import (  # noqa: E402
    PromptValidationError,
    render_validated_prompt,
)


def main() -> None:
    evidence_dir = PROJECT_ROOT / "evidence" / "logs"
    trace_dir = PROJECT_ROOT / "traces"

    evidence_dir.mkdir(parents=True, exist_ok=True)
    trace_dir.mkdir(parents=True, exist_ok=True)

    template = build_sentiment_template(version="1.0.0")

    checks: list[dict[str, object]] = []

    # Success case: exactly the required variable is supplied.
    valid_input = {"text": "The experience was excellent."}
    response = render_validated_prompt(template, valid_input)

    checks.append(
        {
            "case": "valid_input",
            "status": "passed",
            "message_count": len(response.to_messages()),
        }
    )

    # Failure case: required variable is missing.
    try:
        render_validated_prompt(template, {})
    except PromptValidationError as exc:
        checks.append(
            {
                "case": "missing_variable",
                "status": "rejected",
                "error": str(exc),
            }
        )
    else:
        raise AssertionError("Missing variable was not rejected")

    # Failure case: unexpected variable is supplied.
    try:
        render_validated_prompt(
            template,
            {
                "text": "The experience was excellent.",
                "unexpected": "not allowed",
            },
        )
    except PromptValidationError as exc:
        checks.append(
            {
                "case": "extra_variable",
                "status": "rejected",
                "error": str(exc),
            }
        )
    else:
        raise AssertionError("Unexpected variable was not rejected")

    # Failure case: partial variable must not be supplied by the caller.
    try:
        render_validated_prompt(
            template,
            {
                "text": "The experience was excellent.",
                "version": "9.9.9",
            },
        )
    except PromptValidationError as exc:
        checks.append(
            {
                "case": "partial_variable_override",
                "status": "rejected",
                "error": str(exc),
            }
        )
    else:
        raise AssertionError("Partial variable override was not rejected")

    trace = {
        "task": "task2_validation",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "template_version": "1.0.0",
        "required_variables": template.input_variables,
        "partial_variables": template.partial_variables,
        "checks": checks,
        "total_checks": len(checks),
        "successful_renderings": sum(
            check["status"] == "passed" for check in checks
        ),
        "rejected_inputs": sum(
            check["status"] == "rejected" for check in checks
        ),
        "status": "passed",
    }

    trace_path = trace_dir / "task2_validation.json"
    trace_path.write_text(
        json.dumps(trace, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    log_lines = [
        "TASK 2 - STRICT PROMPT VALIDATION",
        "Overall status: PASSED",
        "Template version: 1.0.0",
        f"Required variables: {template.input_variables}",
        f"Partial variables: {template.partial_variables}",
        "",
    ]

    for check in checks:
        log_lines.append(f"Case: {check['case']}")
        log_lines.append(f"Status: {check['status'].upper()}")

        if "error" in check:
            log_lines.append(f"Error: {check['error']}")

        log_lines.append("")

    log_lines.extend(
        [
            f"Total checks: {len(checks)}",
            "All validation demonstrations completed successfully.",
            f"Trace: {trace_path.relative_to(PROJECT_ROOT)}",
        ]
    )

    log_path = evidence_dir / "task2_validation.txt"
    log_path.write_text("\n".join(log_lines) + "\n", encoding="utf-8")

    print("=" * 65)
    print("TASK 2 - STRICT PROMPT VALIDATION")
    print("=" * 65)

    for check in checks:
        print(f"\n{check['case']}: {check['status'].upper()}")
        if "error" in check:
            print(f"  {check['error']}")

    print("\n" + "=" * 65)
    print("TASK 2 COMPLETED")
    print(f"Evidence saved: {log_path}")
    print(f"Trace saved: {trace_path}")
    print("=" * 65)


if __name__ == "__main__":
    main()
