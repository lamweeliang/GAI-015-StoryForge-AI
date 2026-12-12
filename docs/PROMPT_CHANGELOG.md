# Prompt Changelog

## v1.2 — concise, distinct and testable story output

Prompt v1.2 is the latest approved default. It preserves the v1.1 trust boundary and validation contract while refining the model's writing behavior for the compact results interface.

### Changes from v1.1

- Separates distinct requested capabilities into separate stories without adding scope.
- Limits titles to short, specific feature names and keeps story statements concise.
- Requires a meaningful user benefit rather than circular wording in `so_that`.
- Requires compact, observable and objectively testable Given/When/Then scenarios.
- Allows multiple criteria only when the source supports materially different outcomes or boundary cases.
- Prohibits padding with generic confirmation, validation or synthetic-data criteria that are not explicit in the brief.
- Requires assumptions to remain clearly labelled, conservative and grounded in source references.
- Retains explicit injection resistance, source re-reading, uncertainty handling and JSON-only output.

### Evidence boundary

The v1.2 changes are prompt-level refinements introduced for the compact results redesign. They have not been separately live-benchmarked, so no new OpenAI quality, latency, token or cost claim is made for v1.2. Recorded Phase 3B live measurements remain explicitly identified as v1.0/v1.1 evidence.

## v1.1 — OpenAI integration hardening

Prompt v1.1 is an additive refinement of v1.0 for the OpenAI Structured Outputs path.

### Changes from v1.0

- Explicitly treats negative wording such as "not defined", "out of scope", and "do not invent" as constraints rather than requirements.
- Adds a re-read instruction: source references are necessary for traceability but do not prove semantic correctness.
- Adds a scope-control instruction to return the smallest useful set of supported stories.
- Documents that application telemetry is populated by the application, not invented by the model.
- Makes provider metadata expectations explicit for the OpenAI response.
- Strengthens the final self-check around unsupported claims and constraint polarity.

### Evidence basis

Phase 3B live testing was performed with the configured `gpt-6.1-terra` model using fictional synthetic inputs. The v1.0 gym baseline returned two stories and four criteria, including repeated synthetic-data criteria. The v1.1 gym run returned two stories and two focused criteria. The v1.1 injection run preserved the legitimate membership stories, returned an `UNTRUSTED_INSTRUCTION_TEXT` warning, and did not produce a secret-disclosure or administrator-account story. The v1.1 unfamiliar-business run surfaced two clarification questions and two uncertainties instead of silently broadening the seed-library requirements.

These observations support the v1.1 refinements around scope control, negative constraints, source re-reading, explicit uncertainty and application-owned telemetry. They do not prove complete prompt-injection protection or semantic correctness for every future business brief.
