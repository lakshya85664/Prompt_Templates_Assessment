# Evidence Report — Prompt Templates Assessment

## 1. Assessment Summary

The Prompt Templates Assessment implements five prompt engineering tasks.

| Task | Assessment area | Result |
|---|---|---|
| 1 | Prompt Template Build | Completed |
| 2 | Strict Validation | Completed |
| 3 | Injection Defence | Completed |
| 4 | Semantic Prompt Versioning | Completed |
| 5 | A/B Evidence | Completed |

## 2. Automated Test Evidence

The complete automated test suite was executed using:

```cmd
python -m pytest -v
```

Verified results:

| Test module | Tests passed |
|---|---:|
| A/B Testing | 15 |
| Injection Defence | 18 |
| Template Builder | 10 |
| Strict Validation | 9 |
| Semantic Versioning | 23 |
| **Total** | **75** |

Final result:

- Collected: 75 tests
- Passed: 75
- Failed: 0
- Execution time: 0.91 seconds

## 3. Task Evidence

### Task 1 — Prompt Template Build

Evidence: `evidence/logs/task1_template_build.txt`

The implementation builds a reusable sentiment classification prompt with required input variables, few-shot examples, and version metadata.

### Task 2 — Strict Validation

Evidence: `evidence/logs/task2_validation.txt`

The implementation validates prompt inputs and rejects missing variables, unexpected variables, and protected partial-variable overrides.

### Task 3 — Injection Defence

Evidence: `evidence/logs/task3_injection_defence.txt`

The implementation separates trusted system instructions from untrusted user content, escapes user-provided delimiters, validates sentiment outputs, and quarantines invalid outputs.

Quarantine output:

`evidence/outputs/task3_quarantine.jsonl`

### Task 4 — Semantic Prompt Versioning

Evidence: `evidence/logs/task4_versioning.txt`

The implementation stores and loads semantic prompt versions using JSON definitions and validates version identifiers.

Prompt definitions:

- `prompts/sentiment/v1.0.0.json`
- `prompts/sentiment/v1.1.0.json`

### Task 5 — A/B Evidence

Evidence: `evidence/logs/task5_ab_evidence.txt`

Trace: `traces/task5_ab_evidence.json`

The live evaluation compared two prompt versions against the same fixed dataset of 20 cases.

Provider: Google Gemini

Model: `gemini-3.5-flash-lite`

Temperature configuration: 0 (the provider warned that this model uses fixed sampling defaults and ignores the temperature parameter).

| Metric | Version 1.0.0 | Version 1.1.0 |
|---|---:|---:|
| Total cases | 20 | 20 |
| Correct | 16 | 17 |
| Incorrect | 4 | 3 |
| Accuracy | 80% | 85% |
| Successful calls | 20 | 20 |
| Failed cases | 0 | 0 |
| Average latency | 4.3025 s | 4.5159 s |

Total successful model calls: 40

Total failed cases: 0

Total evaluation duration: 176.374 seconds

## 4. A/B Evaluation Conclusion

Prompt version 1.1.0 was selected as the measured winner because it achieved 85% accuracy compared with 80% for version 1.0.0.

The improvement was 5 percentage points on the fixed 20-case dataset.

Version 1.1.0 had a slightly higher average latency of approximately 0.2134 seconds per successful call.

This result does not establish statistical significance or guarantee better performance on unseen examples. A larger independent dataset is recommended before production use.

## 5. Evidence Locations

| Evidence | Location |
|---|---|
| Task 1 log | `evidence/logs/task1_template_build.txt` |
| Task 2 log | `evidence/logs/task2_validation.txt` |
| Task 3 log | `evidence/logs/task3_injection_defence.txt` |
| Task 4 log | `evidence/logs/task4_versioning.txt` |
| Task 5 log | `evidence/logs/task5_ab_evidence.txt` |
| Task 3 quarantine | `evidence/outputs/task3_quarantine.jsonl` |
| Task 5 trace | `traces/task5_ab_evidence.json` |

## 6. Final Assessment Status

All five tasks have been implemented and executed.

The complete test suite passed all 75 tests. The live A/B evaluation completed with 40 successful model calls and no failed cases.

Measured winner: **Prompt version 1.1.0**

Measured accuracy: **85%**

Assessment status: **Completed**
