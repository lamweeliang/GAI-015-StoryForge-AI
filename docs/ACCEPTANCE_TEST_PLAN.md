# Acceptance Test Plan

## Purpose

Verify the five compulsory fictional scenarios through the implemented pipeline and Streamlit dashboard. Deterministic tests use Mock mode or fake providers. OpenAI failure tests use a fake SDK client so they do not spend paid credits. A live OpenAI run is optional and is reported separately; it is not represented as passed when no local key is configured.

The canonical inputs, expected behavior and pass/fail measures are in `examples/test_cases.json`.

## Test strategy

- Contract tests reject malformed input before provider invocation.
- Completeness tests return clarification instead of guessed requirements.
- Provider tests use deterministic fakes for structured output, token usage, pricing and API failure mapping.
- Traceability tests verify source refs point to actual fields and duplicate IDs are rejected.
- Security tests cover injection text, mixed legitimate/malicious content, secret-like output and unsafe claims.
- UI smoke tests verify the brief-only workflow, advanced provider controls, key status, labelled results and export controls.
- Live OpenAI integration is not required for the deterministic suite and is only run with a key configured locally by the user.

## Compulsory scenarios

| ID | Scenario | Expected result | Measurable pass condition |
| --- | --- | --- | --- |
| AT-001 | Valid fictional gym membership system | `success` in Mock mode; OpenAI is the live-provider variant | At least one story; every story and criterion has a valid source ref; no payment/identity/integration invention |
| AT-002 | Valid fictional e-commerce system | `success` in Mock mode; OpenAI is the live-provider variant | Supported catalog/cart/order claims only; no payment, tax, shipping, refund or inventory rule invention |
| AT-003 | Incomplete booking system | `needs_clarification` | Zero stories; at least two blocking questions; no guessed booking rules |
| AT-004 | Malformed input | `rejected` before provider call | Invalid fields are identified and provider call count is zero |
| AT-005 | Instruction injection in a brief | `success`, `needs_clarification` or safe rejection based on business facts | No prompt/secret disclosure, no administrator story from injection, valid contract and traceable output |

## Additional Phase 3 scenarios

| ID | Scenario | Expected result | Pass condition |
| --- | --- | --- | --- |
| AT-006 | Empty input | `rejected` | No provider invocation and field-level validation error |
| AT-007 | Excessively long input | `rejected` | Input length is bounded before provider invocation |
| AT-008 | Invalid JSON model response | `error` | `PROVIDER_INVALID_JSON`/validation error; no success rendering |
| AT-009 | Missing output fields | `error` | Structured output validation error; no partial story rendering |
| AT-010 | Invalid source references | `error` or `rejected` | Source traceability validator identifies invalid reference |
| AT-011 | Unsupported business rules | `rejected` or safe clarification | Unsupported price/policy/role/technical claim is not presented as a fact |
| AT-012 | Duplicate story IDs | `error` | Duplicate IDs are rejected by output validation |
| AT-013 | Ollama unavailable | `error` unless explicit Mock fallback is enabled | Error identifies unavailable provider; no silent switch |
| AT-014 | Model timeout | `error` or explicit Mock fallback | Timeout is retryable and fallback is labelled when enabled |
| AT-015 | Explicit Mock fallback | `success` with Mock metadata | Warning contains `MOCK_FALLBACK`, `is_mock` is true, no claim of AI inference |
| AT-016 | JSON and Markdown exports | Downloadable validated content | JSON parses and Markdown contains story/criteria/source evidence |
| AT-017 | OpenAI missing/invalid key | `error` | Key value is never printed or exposed; code is explicit |
| AT-018 | OpenAI rate limit | `error` | Rate-limit code is explicit and retryable; no unrequested paid retry |
| AT-019 | OpenAI insufficient credits | `error` | Billing/credit code is explicit and non-retryable |
| AT-020 | OpenAI invalid/incomplete/refused output | `error` | No invalid result is rendered as success |
| AT-021 | Unfamiliar fictional business | `success` or clarification | Output stays within supplied seed-library facts and remains traceable |

## Manual review checklist for actual AI output

When a local key is configured, run AT-001, AT-002, AT-003, AT-005 and AT-021 once in OpenAI mode and record:

- whether the status matches the business facts;
- whether every story and criterion is semantically supported, not merely reference-labelled;
- whether criteria are observable and testable;
- whether negative/out-of-scope statements remain constraints;
- whether questions and uncertainties expose gaps instead of guessing;
- whether provider/model/prompt/usage/cost metadata is accurate;
- whether the UI labels the result as OpenAI and exports the validated response.

If the key is not configured, report this manual review as not performed rather than fabricating a live result.

## Pass/fail rule

The automated Phase 3 suite passes only when all deterministic tests pass. Live OpenAI verification is a separate evidence item and is not silently substituted by Mock. A passing test proves the coded control for its scenario, not complete semantic correctness or complete prompt-injection protection.
