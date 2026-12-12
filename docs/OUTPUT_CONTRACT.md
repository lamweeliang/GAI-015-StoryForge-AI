# Input and Structured Output Contract

The executable contract lives in `src/contracts.py`. The contract version is `1.0`; provider telemetry is additive metadata within that contract and is always application-validated.

## Input contract

The input is a source-data object, not an instruction prompt.

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| project_name | string | Yes | Trimmed, 3–100 characters |
| domain | string | Yes | Trimmed, 2–80 characters |
| business_brief | string | Yes | Trimmed, 1–10,000 characters; semantic completeness is checked separately |
| target_users | array of strings | No | At most 10 items, each 2–120 characters |
| desired_outcomes | array of strings | No | At most 10 items, each 2–240 characters |
| known_constraints | array of strings | No | At most 20 items, each 2–240 characters |

The Streamlit UI collects only `business_brief`. For backend compatibility, the brief-only workflow sends empty values for the other fields to the normalizer, which fills application labels and extracts only explicit roles, objectives and constraints found in the visible brief.

Malformed input is rejected before provider invocation. A blank brief is an explicit empty-input rejection. A short but well-formed brief can still be semantically incomplete; that case is `needs_clarification`, not malformed input and not invented content.

## Output contract

Every provider response is a JSON object with these top-level fields:

| Field | Type | Meaning |
| --- | --- | --- |
| schema_version | literal `"1.0"` | Contract version |
| status | `success`, `needs_clarification`, `rejected`, `error` | Overall result |
| generation | object | Provider and telemetry metadata |
| stories | array | Generated stories; empty for clarification, rejection and error |
| open_questions | array | Questions needed for safe generation |
| assumptions | array | Explicitly supported assumptions only |
| uncertainties | array | Ambiguities and their impact |
| warnings | array | Non-blocking warnings, including explicit fallback |
| errors | array | Structured errors; empty for success and clarification |

### Generation metadata

```json
{
  "mode": "openai",
  "provider": "openai",
  "model": "gpt-5-mini",
  "prompt_version": "1.1",
  "usage": {
    "input_tokens": 220,
    "output_tokens": 180,
    "total_tokens": 400
  },
  "duration_ms": 842,
  "estimated_cost_usd": 0.000415,
  "is_mock": false
}
```

For Mock, `mode` is `mock`, `provider` is `deterministic_mock`, `model` is null and `is_mock` is true. For Ollama, `mode` and `provider` are `ollama` and `is_mock` is false. `usage`, `duration_ms` and `estimated_cost_usd` may be null when the selected provider does not supply the value or the result is a pre-provider clarification/error. The application owns and overwrites these telemetry fields; they are not trusted from model text.

### User story object

Each story contains `id`, `title`, `as_a`, `i_want`, `so_that`, `acceptance_criteria`, `source_refs` and `confidence`. Each acceptance criterion contains `id`, `given`, `when`, `then`, `source_refs` and `confidence`.

Every story and criterion needs at least one reference such as `business_brief`, `target_users[0]`, `desired_outcomes[0]` or `known_constraints[0]`. A matching reference is necessary for traceability but does not automatically prove semantic correctness.

### Questions, assumptions, uncertainties, warnings and errors

Question objects contain `id`, `question`, `why_needed` and `blocks_story`. Assumption objects contain `text` and `source_refs`. Uncertainty objects contain `text`, `source_refs` and `impact`. Warnings contain `code` and `message`. Errors contain `code`, `message` and strict boolean `retryable`.

## Status semantics

| Status | Required behavior |
| --- | --- |
| success | At least one story, each with criteria and source references; errors empty |
| needs_clarification | No stories; at least one open question; errors empty |
| rejected | No stories; a warning or error explains why content is not accepted |
| error | No stories; at least one error; no claim of successful generation |

## Validation invariants

1. `schema_version` equals `1.0`.
2. Status/story/error/question combinations are consistent.
3. Every story has at least one criterion and valid source refs.
4. Every criterion has valid source refs.
5. Source refs point to actual input fields or indexed list items; they cannot justify absent facts.
6. Story IDs and criterion IDs are unique within their scope.
7. Metadata fields agree with the selected provider and mock flag.
8. The selected prompt version and model must match the application request for model-generated output.
9. Unknown output fields are forbidden by Pydantic.
10. Invalid provider output is never displayed as successful generation.
