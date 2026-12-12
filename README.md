# Prompt Templates Assessment

## Overview

This project implements a structured prompt engineering and evaluation workflow using LangChain.

It demonstrates prompt construction, strict input validation, injection defence, semantic prompt versioning, and evidence-based A/B testing.

The project uses Google Gemini for live prompt evaluation and includes automated unit tests.

## Assessment Tasks

| Task | Description | Status |
|---|---|---|
| Task 1 | Prompt Template Build | Completed |
| Task 2 | Strict Validation | Completed |
| Task 3 | Injection Defence | Completed |
| Task 4 | Semantic Prompt Versioning | Completed |
| Task 5 | A/B Evidence | Completed |

## Technology Stack

- Python 3.13.9
- LangChain
- LangChain Core
- LangChain Google GenAI
- Google Gemini
- Streamlit
- Pytest
- JSON-based evidence and traces

## Project Structure

```text
Prompt_Templates_Assessment/
│
├── dashboard/
│   └── app.py
│
├── docs/
│   ├── architecture.md
│   └── evidence_report.md
│
├── evidence/
│   ├── logs/
│   │   ├── task1_template_build.txt
│   │   ├── task2_validation.txt
│   │   ├── task3_injection_defence.txt
│   │   ├── task4_versioning.txt
│   │   └── task5_ab_evidence.txt
│   └── outputs/
│       └── task3_quarantine.jsonl
│
├── prompts/
│   ├── sentiment/
│   │   ├── v1.0.0.json
│   │   └── v1.1.0.json
│   └── evaluation/
│       └── cases.json
│
├── reports/
│   └── Prompt_Templates_Assessment_Report.pdf
│
├── src/
│   ├── evaluation/
│   │   └── ab_testing.py
│   └── prompts/
│       ├── template_builder.py
│       ├── validation.py
│       ├── injection_defence.py
│       └── versioning.py
│
├── tasks/
│   ├── task1_template_build.py
│   ├── task2_validation.py
│   ├── task3_injection_defence.py
│   ├── task4_versioning.py
│   └── task5_ab_evidence.py
│
├── tests/
│   └── unit/
│
├── traces/
│   ├── task1_template_build.json
│   ├── task2_validation.json
│   ├── task3_injection_defence.json
│   ├── task4_versioning.json
│   └── task5_ab_evidence.json
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Create and activate the virtual environment

```cmd
python -m venv .venv
.venv\Scripts\activate
```

### 2. Install dependencies

```cmd
python -m pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and configure the Google Gemini API key locally.

Never commit `.env` or expose API keys in source code, screenshots, or evidence logs.

## Running the Assessment Tasks

Run each task from the project root:

```cmd
python tasks\task1_template_build.py
python tasks\task2_validation.py
python tasks\task3_injection_defence.py
python tasks\task4_versioning.py
python tasks\task5_ab_evidence.py
```

Task 5 uses the Gemini model configured in the script and evaluates two prompt versions against the same 20-case dataset.

The live evaluation uses request spacing to reduce the likelihood of provider quota errors.

## Automated Testing

Run the complete test suite:

```cmd
python -m pytest -v
```

### Verified result

- Total tests: 75
- Passed: 75
- Failed: 0
- Execution time: 0.91 seconds

## A/B Evaluation Results

The live evaluation compared two semantic prompt versions.

| Metric | Version 1.0.0 | Version 1.1.0 |
|---|---:|---:|
| Evaluation cases | 20 | 20 |
| Correct predictions | 16 | 17 |
| Accuracy | 80% | 85% |
| Successful calls | 20 | 20 |
| Failed cases | 0 | 0 |
| Average latency | 4.3025 s | 4.5159 s |

### Evaluation conclusion

Prompt version **1.1.0** achieved the higher measured accuracy and was selected as the winner.

It improved accuracy by 5 percentage points on the fixed evaluation dataset, with a small increase in average latency.

This is a result on the supplied 20-case dataset, not a guarantee of performance on unseen data.

## Streamlit Dashboard

Start the dashboard:

```cmd
streamlit run dashboard\app.py
```

The dashboard presents the recorded A/B evaluation, accuracy comparison, latency, and evidence status.

## Evidence and Traceability

Evidence logs are stored in:

```text
evidence/logs/
```

Structured task traces are stored in:

```text
traces/
```

The injection defence task also generates a quarantine record in:

```text
evidence/outputs/task3_quarantine.jsonl
```

## Security Considerations

- User-provided content is escaped before being inserted into evaluation messages.
- System instructions and user content are kept in separate message roles.
- Prompt inputs are validated before rendering.
- Model outputs are checked against the permitted sentiment labels.
- Invalid outputs can be quarantined for inspection.
- API credentials are stored outside source code.

Escaping and message separation are defensive controls; they do not guarantee complete immunity from prompt injection.

## Limitations

- The A/B dataset contains only 20 cases.
- Model responses can vary across provider versions and execution conditions.
- Provider quotas and availability can affect live evaluation.
- The measured winner should be validated against a larger independent dataset before production adoption.

## Final Status

All five assessment tasks have been implemented.

The complete automated test suite passed with 75 tests, and the live A/B evaluation completed with 40 successful model calls and no failed cases.


