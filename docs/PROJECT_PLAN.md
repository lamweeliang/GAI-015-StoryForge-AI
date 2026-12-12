# GAI-015 Project Plan

## Purpose

Build a lightweight local prototype that converts a fictional business brief into traceable user stories with testable acceptance criteria. The prototype makes uncertainty visible and does not silently invent unsupported requirements.

## Phase 1 status — complete

Assessment analysis, traceability, architecture, contracts, prompt v1.0, trust-boundary design, validation/fallback design, security risks, UI plan and five synthetic scenarios were documented.

## Phase 2 status — complete

The repository gained the Streamlit dashboard, Pydantic contracts, deterministic completeness checks, versioned prompt loading, Mock provider, optional Ollama adapter, output/traceability/unsupported-claim validation, exports and deterministic tests.

## Phase 3 status — implementation complete for review

The repository now includes:

- OpenAI Responses API adapter using Pydantic Structured Outputs.
- Configurable OpenAI model with a `gpt-5-mini` code fallback, the final local `gpt-6.1-terra` configuration, and explicit model availability errors.
- Local `.env` configuration with `.env.example` and Git exclusion.
- OpenAI token, duration and estimated-cost telemetry.
- Explicit handling for missing/invalid credentials, rate limits, insufficient credits, timeouts, connection failures, refusals, incomplete output and invalid structured output.
- Prompt v1.1 while preserving prompt v1.0 and documenting changes.
- Provider-aware dashboard status, model selection, key status, prompt version, telemetry and explicit fallback.
- Fake-client tests for paid API failure conditions and mandatory scenario coverage.

The final review used the locally configured key for three paid OpenAI calls; no key was requested in chat and no live paid call is made by the automated suite.

## Scope

### In scope

- One-page Streamlit interface.
- Fictional/synthetic business brief input.
- OpenAI primary provider, deterministic Mock mode and optional Ollama adapter.
- Pydantic input/output validation and structured JSON.
- Source traceability, uncertainty, explicit errors and opt-in Mock fallback.
- JSON/Markdown export and automated tests.

### Out of scope

- Authentication, accounts, database or persistence.
- Payment, booking or production business integrations.
- Real customer/business data.
- Silent provider/model switching.
- Production deployment and multi-user operations.
- Complete prompt-injection prevention.
- GitHub publication, final presentation and demonstration recording in this phase.

## Definition of done for Phase 3

- OpenAI adapter, Mock mode and optional Ollama compile and pass deterministic tests.
- Input is rejected before provider invocation when malformed or oversized.
- Incomplete input produces clarification rather than invented stories.
- Every successful story and criterion has source references.
- Invalid provider output is never shown as successful.
- OpenAI credentials are local-only and excluded from Git.
- README contains setup, `.env` and launch instructions.
- Streamlit dashboard renders provider labels, telemetry, warnings and downloads.
- Live AI review, if performed, is reported separately from deterministic test results.

## Key design decisions

| Decision | Reason |
| --- | --- |
| Streamlit | Meets the small-form requirement with minimal infrastructure |
| OpenAI Responses API | Primary hosted provider with official Pydantic Structured Outputs support |
| Pydantic at both boundaries | Makes the contract executable and testable |
| Mock as a first-class mode | Enables offline, repeatable tests and demos |
| Ollama behind provider interface | Retains the optional local adapter without installing local models |
| JSON-only structured output | Makes parsing and validation predictable |
| Source refs on stories and criteria | Makes results traceable to the fictional brief |
| No silent fallback | Prevents confusing Mock output with paid AI output |
| Zero automatic retries by default | Avoids unnecessary cost and repeated failure |

## Outstanding after Phase 3 review

- Re-run live semantic review when the configured model changes.
- Add the current model's verified price to the local pricing table if a reliable account or official price source becomes available.
- Refine the prompt only after review; do not create the final presentation or publish to GitHub yet.
