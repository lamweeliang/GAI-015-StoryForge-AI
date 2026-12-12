# Phase 3 Security Review

## Scope

This is a local assessment prototype using fictional, synthetic data. The review covers API-key handling, prompt trust boundaries, model output validation, provider failures, rendering and cost controls. It is not a penetration test or a guarantee of complete prompt-injection prevention.

## Controls implemented

| Area | Control | Evidence |
| --- | --- | --- |
| Credential storage | Read `OPENAI_API_KEY` from local `.env`; `.env` is ignored by Git | `src/config.py`, `.env.example`, `.gitignore` |
| Credential exposure | UI shows only configured/not configured; key is not included in prompts, response contracts, logs or error messages | `app.py`, provider tests |
| Trust boundary | Fixed prompt instructions and serialized source data are separate messages/sections | `src/prompt_loader.py`, prompts v1.0/v1.1/v1.2 |
| Prompt injection | Embedded commands are treated as untrusted data; injection scenarios are automated | `tests/test_pipeline.py`, `examples/test_cases.json` |
| Model capabilities | No tools, filesystem, shell or network execution are exposed to the model | provider adapter design |
| Input boundary | Pydantic strict fields and length limits; validation precedes provider calls | `src/contracts.py`, pipeline tests |
| Output boundary | Responses parse into Pydantic `GenerationResponse`; unknown fields and invariant violations fail | `src/validation.py`, contract tests |
| Traceability | Story and criterion refs must point to actual source fields | `src/validation.py` |
| Unsupported claims | Practical keyword/constraint checks and explicit uncertainty | `src/validation.py`, acceptance tests |
| Rendering | Default Streamlit escaping; no untrusted HTML rendering | `app.py` |
| Cost/reliability | Bounded output tokens, timeout, zero default retries, usage/cost telemetry | `src/config.py`, `src/providers/openai_provider.py` |
| Fallback | Mock fallback requires an explicit checkbox and produces a visible warning | `src/pipeline.py`, UI and tests |

## Known limitations

- Prompt injection cannot be completely prevented by prompt wording, message separation or schema validation. A model can still produce semantically incorrect claims that happen to cite a real field.
- Source-reference validation checks reference existence and practical unsupported patterns; it does not prove that each sentence is logically entailed by the cited text.
- The local `.env` file is protected by Git exclusion, not by an encrypted secret store. Windows file permissions and user workstation hygiene still matter.
- Cost estimates depend on the configured model price table and can become stale when provider pricing changes. Unknown prices return null rather than a guessed value.
- OpenAI account, model availability, billing and rate limits are external dependencies. The app reports these states but cannot repair them.
- The app has no authentication or multi-user isolation and should not be exposed as a production service.
- A user can intentionally paste sensitive information into the brief; the app does not claim perfect secret detection.

## Review conclusion

The Phase 3 design provides layered controls appropriate for a local prototype: explicit trust boundaries, strict contracts, no execution capabilities, local-only credentials, validated outputs and visible provider/fallback states. The remaining risks are documented and must be included in any assessment presentation.
