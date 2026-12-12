
"""Task 1: Build and demonstrate chat and few-shot prompt templates."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.prompts.template_builder import (  # noqa: E402
    build_sentiment_template,
    render_sentiment_prompt,
)


def main() -> None:
    evidence_dir = PROJECT_ROOT / "evidence" / "logs"
    trace_dir = PROJECT_ROOT / "traces"

    evidence_dir.mkdir(parents=True, exist_ok=True)
    trace_dir.mkdir(parents=True, exist_ok=True)

    sample_text = "The service was excellent and the staff were helpful."

    template = build_sentiment_template(version="1.0.0")
    rendered_messages = render_sentiment_prompt(template, sample_text)

    print("=" * 65)
    print("TASK 1 - PROMPT TEMPLATE BUILD")
    print("=" * 65)
    print(f"Prompt version: 1.0.0")
    print(f"Required variables: {template.input_variables}")
    print(f"Partial variables: {template.partial_variables}")
    print(f"Few-shot examples: 3")
    print("\nRendered messages:")

    for message in rendered_messages:
        print(f"\n[{message['role'].upper()}]")
        print(message["content"])

    trace = {
        "task": "task1_template_build",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "template_type": "ChatPromptTemplate",
        "few_shot_type": "FewShotChatMessagePromptTemplate",
        "prompt_version": "1.0.0",
        "required_variables": template.input_variables,
        "partial_variables": template.partial_variables,
        "example_count": 3,
        "input_text": sample_text,
        "rendered_messages": rendered_messages,
        "status": "passed",
    }

    trace_path = trace_dir / "task1_template_build.json"
    trace_path.write_text(
        json.dumps(trace, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    log_path = evidence_dir / "task1_template_build.txt"
    log_path.write_text(
        "\n".join(
            [
                "TASK 1 - PROMPT TEMPLATE BUILD",
                "Status: PASSED",
                "Template: ChatPromptTemplate",
                "Few-shot template: FewShotChatMessagePromptTemplate",
                "Prompt version: 1.0.0",
                f"Required variables: {template.input_variables}",
                f"Partial variables: {template.partial_variables}",
                "Few-shot examples: 3",
                f"Rendered messages: {len(rendered_messages)}",
                f"Trace: {trace_path.relative_to(PROJECT_ROOT)}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    print("\n" + "=" * 65)
    print("TASK 1 COMPLETED")
    print(f"Evidence saved: {log_path}")
    print(f"Trace saved: {trace_path}")
    print("=" * 65)


if __name__ == "__main__":
    main()
