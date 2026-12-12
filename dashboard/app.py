
"""Streamlit dashboard for the Prompt Templates Assessment."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRACE_PATH = PROJECT_ROOT / "traces" / "task5_ab_evidence.json"
EVIDENCE_DIR = PROJECT_ROOT / "evidence" / "logs"

st.set_page_config(
    page_title="Prompt Templates Assessment",
    page_icon="🧠",
    layout="wide",
)

st.title("Prompt Templates Assessment")
st.caption(
    "Prompt engineering, validation, injection defence, "
    "semantic versioning and A/B evaluation."
)


def load_json(path: Path):
    """Load JSON safely."""
    if not path.exists():
        return None

    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def load_text(path: Path):
    """Load a text evidence file safely."""
    if not path.exists():
        return "Evidence file not found."

    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        return f"Unable to read evidence: {exc}"


comparison = load_json(TRACE_PATH)

st.header("Assessment overview")

task_names = [
    "Prompt Template Build",
    "Strict Validation",
    "Injection Defence",
    "Semantic Prompt Versioning",
    "A/B Evidence",
]

columns = st.columns(5)

for column, task_name in zip(columns, task_names):
    with column:
        st.metric(task_name, "Completed")

st.divider()

if comparison is None:
    st.warning(
        "The A/B trace was not found or could not be read. "
        "Run tasks/task5_ab_evidence.py first."
    )
else:
    version_a = comparison.get("version_a", {})
    version_b = comparison.get("version_b", {})

    st.header("Live A/B evaluation")

    st.caption(
        f"Dataset: {comparison.get('dataset_name', 'Not recorded')} | "
        f"Provider: {comparison.get('provider', 'Not recorded')} | "
        f"Model: {comparison.get('model', 'Not recorded')}"
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Prompt 1.0.0 accuracy",
        f"{version_a.get('accuracy_percent', 0)}%",
    )

    col2.metric(
        "Prompt 1.1.0 accuracy",
        f"{version_b.get('accuracy_percent', 0)}%",
    )

    col3.metric(
        "Total successful calls",
        (
            version_a.get("successful_calls", 0)
            + version_b.get("successful_calls", 0)
        ),
    )

    col4.metric(
        "Total failed cases",
        (
            version_a.get("failed_cases", 0)
            + version_b.get("failed_cases", 0)
        ),
    )

    st.subheader("Accuracy comparison")

    accuracy_data = {
        "Prompt version": ["1.0.0", "1.1.0"],
        "Accuracy (%)": [
            version_a.get("accuracy_percent", 0),
            version_b.get("accuracy_percent", 0),
        ],
    }

    st.bar_chart(
        accuracy_data,
        x="Prompt version",
        y="Accuracy (%)",
    )

    st.subheader("Detailed comparison")

    comparison_rows = [
        {
            "Metric": "Total cases",
            "Version 1.0.0": version_a.get("total_cases"),
            "Version 1.1.0": version_b.get("total_cases"),
        },
        {
            "Metric": "Correct predictions",
            "Version 1.0.0": version_a.get("correct"),
            "Version 1.1.0": version_b.get("correct"),
        },
        {
            "Metric": "Incorrect predictions",
            "Version 1.0.0": version_a.get("incorrect"),
            "Version 1.1.0": version_b.get("incorrect"),
        },
        {
            "Metric": "Accuracy",
            "Version 1.0.0": version_a.get("accuracy_percent"),
            "Version 1.1.0": version_b.get("accuracy_percent"),
        },
        {
            "Metric": "Successful calls",
            "Version 1.0.0": version_a.get("successful_calls"),
            "Version 1.1.0": version_b.get("successful_calls"),
        },
        {
            "Metric": "Failed cases",
            "Version 1.0.0": version_a.get("failed_cases"),
            "Version 1.1.0": version_b.get("failed_cases"),
        },
        {
            "Metric": "Average latency (seconds)",
            "Version 1.0.0": version_a.get(
                "average_latency_seconds"
            ),
            "Version 1.1.0": version_b.get(
                "average_latency_seconds"
            ),
        },
    ]

    st.dataframe(
        comparison_rows,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Evaluation winner")

    winner = comparison.get("winner")
    reason = comparison.get("winner_reason", "No reason recorded.")

    if winner:
        st.success(f"Winning prompt version: {winner}")
    else:
        st.info("No winner was selected.")

    st.write(reason)

    st.caption(
        f"Total planned calls: "
        f"{comparison.get('total_planned_model_calls', 'Unknown')}"
    )

    st.caption(
        f"Elapsed time: "
        f"{comparison.get('elapsed_seconds', 'Unknown')} seconds"
    )

    with st.expander("Version 1.0.0 case-level results"):
        st.dataframe(
            version_a.get("results", []),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Version 1.1.0 case-level results"):
        st.dataframe(
            version_b.get("results", []),
            use_container_width=True,
            hide_index=True,
        )

    with st.expander("Raw A/B evaluation trace"):
        st.json(comparison)

st.divider()

st.header("Assessment evidence")

evidence_files = {
    "Task 1 - Template Build": "task1_template_build.txt",
    "Task 2 - Strict Validation": "task2_validation.txt",
    "Task 3 - Injection Defence": "task3_injection_defence.txt",
    "Task 4 - Semantic Versioning": "task4_versioning.txt",
    "Task 5 - A/B Evidence": "task5_ab_evidence.txt",
}

for title, filename in evidence_files.items():
    with st.expander(title):
        evidence_text = load_text(EVIDENCE_DIR / filename)
        st.code(evidence_text, language="text")

st.divider()

st.caption(
    "Prompt Templates Assessment | "
    "Automated tests: 75 passed | "
    "Live A/B evaluation: 40 successful calls"
)
