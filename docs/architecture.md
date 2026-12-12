# System Architecture — Prompt Templates Assessment

## 1. Purpose

The project implements a prompt engineering workflow with validation, defensive handling of untrusted input, semantic prompt versioning, and quantitative evaluation.

The architecture separates prompt construction, validation, evaluation, and evidence generation into independent modules.

## 2. High-Level Architecture

```text
                 Evaluation Dataset
                         |
                         v
                Prompt Version Store
                    /         \
                   v           v
             Version 1.0.0  Version 1.1.0
                   |           |
                   v           v
             Prompt Builder / Message Construction
                         |
                         v
                  Input Validation
                         |
                         v
                 Injection Defence
                         |
                         v
                  Gemini Model
                         |
                         v
                 Output Validation
                         |
                         v
                 A/B Evaluation
                         |
                         v
              Metrics and Comparison
                         |
             +-----------+-----------+
             |                       |
             v                       v
        Evidence Logs           JSON Traces
             |                       |
             +-----------+-----------+
                         |
                         v
                 Streamlit Dashboard
```

## 3. Core Components

### 3.1 Prompt Template Builder

File: `src/prompts/template_builder.py`

Responsibilities:

- Construct reusable LangChain chat prompt templates.
- Define required input variables.
- Include few-shot examples.
- Attach prompt version metadata.
- Render prompt messages for inspection.

### 3.2 Strict Validation

File: `src/prompts/validation.py`

Responsibilities:

- Validate required prompt variables.
- Reject missing inputs.
- Reject unexpected inputs.
- Prevent overriding protected partial variables.
- Render prompts only after successful validation.

### 3.3 Injection Defence

File: `src/prompts/injection_defence.py`

Responsibilities:

- Escape untrusted text.
- Keep system instructions separate from user content.
- Validate model sentiment output.
- Quarantine invalid outputs for later inspection.

Security note: escaping and role separation reduce risk but do not provide a complete guarantee against prompt injection.

### 3.4 Semantic Prompt Versioning

File: `src/prompts/versioning.py`

Responsibilities:

- Validate semantic version identifiers.
- Store prompt definitions as JSON.
- Load specific prompt versions.
- List available versions.
- Prevent accidental overwriting of existing versions by default.

Prompt versions:

- `prompts/sentiment/v1.0.0.json`
- `prompts/sentiment/v1.1.0.json`

### 3.5 A/B Evaluation

File: `src/evaluation/ab_testing.py`

Responsibilities:

- Construct evaluation messages.
- Execute bounded model retries.
- Evaluate a fixed dataset.
- Validate sentiment predictions.
- Calculate accuracy and average latency.
- Compare prompt versions and select a measured winner.

### 3.6 Gemini Provider Integration

File: `tasks/task5_ab_evidence.py`

Responsibilities:

- Load environment variables.
- Initialize the Google Gemini chat model.
- Apply request spacing.
- Run the two-version evaluation.
- Generate evidence logs and JSON traces.

API credentials are read from the local `.env` file and must not be committed to source control.

### 3.7 Streamlit Dashboard

File: `dashboard/app.py`

Responsibilities:

- Display assessment task status.
- Read the saved A/B evaluation trace.
- Compare prompt accuracy.
- Display latency and failure metrics.
- Inspect case-level evaluation results.
- Display evidence logs.

The dashboard reads saved evidence and does not initiate additional model calls.

## 4. Data Flow

1. The evaluation dataset supplies fixed sentiment cases.
2. The prompt version store loads each selected prompt definition.
3. The evaluation module constructs system and human messages.
4. User content is escaped before inclusion in the human message.
5. The model returns a sentiment prediction.
6. Output validation checks the permitted sentiment labels.
7. Evaluation results are collected and scored.
8. The comparison module selects the higher-accuracy version.
9. JSON traces and text evidence are saved.
10. The dashboard reads and presents the saved results.

## 5. Testing Strategy

Automated unit tests cover:

- Prompt template construction.
- Required and extra variable validation.
- Injection defence.
- Output validation and quarantine.
- Semantic version validation and storage.
- A/B evaluation, retry behavior, and comparison.

Verified test result:

- Total: 75
- Passed: 75
- Failed: 0

## 6. Design Considerations

- Modular separation of responsibilities.
- Reusable prompt definitions.
- Fixed evaluation dataset for comparable runs.
- Bounded retries.
- Request spacing for provider quota management.
- Structured JSON traces for reproducibility.
- Environment-based secret management.

## 7. Limitations

- The A/B dataset contains only 20 cases.
- The winning result is specific to the evaluated dataset and model configuration.
- Model behavior can vary with provider and model updates.
- Prompt injection defences are layered risk-reduction controls, not absolute protection.
- Production adoption should involve a larger independent evaluation dataset and additional safety testing.
