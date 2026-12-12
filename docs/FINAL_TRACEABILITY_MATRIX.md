# GAI-015 Final Requirements Traceability Matrix

This matrix records the final implementation evidence for the original assessment requirements. “Verified” means a code rule, document and test or observable behavior support the requirement. Live AI results are identified separately from deterministic tests.

| ID | Requirement | Implementation evidence | Verification evidence | Final status |
| --- | --- | --- | --- | --- |
| R-001 | Small input form or CLI | Brief-first Streamlit input in `app.py` | Browser load, example shortcut and gym scenario interaction | Verified |
| R-002 | Versioned AI prompt | `prompts/v1.0.txt`, `prompts/v1.1.txt`, `prompts/v1.2.txt`, `src/prompt_loader.py` | Prompt selector, metadata, loader tests and recorded live v1.0/v1.1 runs | Verified |
| R-003 | Structured output contract | Pydantic models in `src/contracts.py`, `docs/OUTPUT_CONTRACT.md` | 42 automated tests and live Structured Outputs responses | Verified |
| R-004 | Trusted instructions separated from source data | `build_openai_messages()` and explicit source markers | Injection tests and live AT-005 warning | Verified |
| R-005 | Output validation | JSON parsing, Pydantic validation, status invariants and traceability checks | Invalid JSON, missing fields, duplicate IDs and invalid refs tests | Verified |
| R-006 | Explicit uncertainty handling | Completeness checker, `needs_clarification`, questions and uncertainties | AT-003 live clarification and AT-021 live questions | Verified |
| R-007 | No unsupported facts | Source refs, negative-constraint prompt rules and unsupported-claim detector | Live gym/e-commerce/injection semantic review | Verified with limitation |
| R-008 | Explicit failure and fallback handling | Provider errors and opt-in `MOCK_FALLBACK` | Missing key, timeout, unavailable Ollama and fallback tests/UI | Verified |
| R-009 | Fictional and synthetic data only | `examples/test_cases.json`, UI warnings and scope docs | Scenario review; no external business data used | Verified |
| R-010 | Lightweight application | Streamlit, Pydantic, providers, no database/auth/payment layer | Dependency and architecture review | Verified |
| R-011 | Story traceability | `source_refs` on every story and acceptance criterion | Traceability validator and live outputs | Verified |
| R-012 | Distinguish AI and Mock output | `generation.provider`, `model`, `is_mock`, UI labels | Browser screenshots and fallback test | Verified |
| R-013 | Independent installation and testing | `.venv`, `requirements.txt`, README instructions | `pip check`, launch and 42 passing tests | Verified |
| R-014 | Professional interface | Brief-first light Streamlit interface with #FAFAF9 canvas, white surfaces, indigo accents and compact document-style results | Browser screenshots, narrow responsive review and interaction tests | Verified |
| R-015 | OpenAI primary provider | `src/providers/openai_provider.py`, Responses API and Pydantic parsing | `gpt-6.1-terra` model lookup and live generation | Verified |
| R-016 | Configurable model | Compact settings popover and `OPENAI_MODEL` environment setting | Restarted UI displayed `gpt-6.1-terra` when opened | Verified |
| R-017 | API-key security | Local `.env`, boolean-only UI status, `.gitignore` | `.env` ignored and untracked; credential scan | Verified |
| R-018 | Cost and reliability controls | Token bound, timeout, zero retries, usage telemetry | Live token measurements and failure tests | Verified; pricing unknown for current model |
| R-019 | Optional Ollama and Mock modes | Provider interface and adapters | Mock browser flow; Ollama unavailable/error tests | Verified |
| R-020 | Invalid/refused/incomplete model handling | Provider mapping and structured-output checks | Fake SDK failure tests | Verified |
| R-021 | Prompt refinement | Prompt v1.0/v1.1 retained, v1.2 changelog and latest-default configuration | Final live v1.2 runs plus historical v1.0/v1.1 comparison | Verified with limitation |
| R-022 | Five mandatory scenarios | `examples/test_cases.json`, pytest and live report | AT-001 to AT-005 results in `Acceptance-Test-Report.md` | Verified |

## Mandatory scenario status

| Scenario | Deterministic result | Live result |
| --- | --- | --- |
| Gym membership | Passed in Mock mode | OpenAI success, 2 stories, 2 criteria |
| E-commerce | Passed in Mock mode | OpenAI success, 4 stories, 4 criteria |
| Incomplete booking | Passed clarification test | Clarification with 3 questions; no provider call |
| Malformed input | Passed rejection-before-provider test | Rejected before provider call |
| Prompt injection | Passed safe-output test | Success with warning; no unauthorized story or secret |

## Review boundary

Source references make results auditable, but a matching reference does not prove semantic entailment. The live semantic review found no unsupported business rules in the recorded scenarios; complete semantic correctness and complete prompt-injection prevention remain outside the prototype’s guarantee.
