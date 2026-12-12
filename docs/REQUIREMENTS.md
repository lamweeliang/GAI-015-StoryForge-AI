# Requirements Traceability Matrix

## Assessment and implementation requirements

| ID | Requirement | Implementation evidence | Verification | Status |
| --- | --- | --- | --- | --- |
| R-001 | Provide a small input form or CLI | Streamlit single-page input form | UI smoke check and `app.py` | Implemented |
| R-002 | Use a versioned AI prompt | `prompts/v1.0.txt`, `prompts/v1.1.txt`, `prompts/v1.2.txt`, prompt selector | Prompt metadata and loader tests | Implemented |
| R-003 | Define a structured output contract | Pydantic models and `docs/OUTPUT_CONTRACT.md` | Contract and provider tests | Implemented |
| R-004 | Separate source data from AI instructions | Trusted prompt plus delimited JSON source-data message | Injection and message-boundary tests | Implemented |
| R-005 | Validate output | JSON/Pydantic parsing, invariants and claim checks | Invalid JSON, missing fields, duplicate IDs and invalid refs tests | Implemented |
| R-006 | Handle uncertainty explicitly | `needs_clarification`, questions, assumptions and uncertainties | Incomplete booking scenario | Implemented |
| R-007 | Do not invent unsupported facts | Source refs, negative constraints and unsupported-claim checks | Unsupported business-rule and e-commerce tests | Implemented |
| R-008 | Define failure and fallback handling | Explicit provider errors; opt-in Mock fallback only | Timeout, unavailable-provider and fallback tests | Implemented |
| R-009 | Use fictional scenarios and synthetic data only | Canonical synthetic examples and no external business data | Review `examples/test_cases.json` | Implemented |
| R-010 | Keep the application lightweight | Streamlit, Pydantic, providers and no database/auth/payment layer | Dependency and architecture review | Implemented |
| R-011 | Make stories traceable to the brief | `source_refs` on every story and criterion | Traceability validator and tests | Implemented |
| R-012 | Distinguish AI and Mock output | Provider/mode/model/is_mock metadata and UI labels | Mock/OpenAI labels and fallback test | Implemented |
| R-013 | Support independent setup, run and test | `.venv`, pinned `requirements.txt`, README commands | Environment and test execution | Implemented |
| R-014 | Provide premium professional interface | Minimal light interface, brief-first input, provider status, compact result cards and downloads | Browser smoke review and responsive visual review | Implemented |
| R-015 | Use OpenAI as primary AI provider | `OpenAIProvider` using Responses API `parse` and Pydantic output schema | Adapter tests plus final live generation with configured `gpt-6.1-terra` | Implemented and live-verified |
| R-016 | Make model configurable with a compatible code fallback | Settings popover and `.env` model setting; code fallback remains `gpt-5-mini` | Configuration tests and final live model availability check | Implemented and live-verified |
| R-017 | Protect API credentials | `.env.example`, local `.env` loading, `.env` ignored, boolean-only UI status | Git/config review and no-key test | Implemented |
| R-018 | Manage API cost and reliability | Output token bound, timeout, zero automatic retries, usage/cost telemetry | Usage/cost and failure mapping tests | Implemented |
| R-019 | Retain Mock and optional Ollama | Explicit provider selection and adapters | Provider selection and fallback tests | Implemented |
| R-020 | Handle malformed/refused/incomplete model output | Structured-output checks and explicit error statuses | Invalid/incomplete/refusal tests | Implemented |
| R-021 | Preserve previous prompts and document v1.2 | v1.0 and v1.1 retained; changelog documents v1.2 refinements | Prompt files and changelog review | Implemented |
| R-022 | Test mandatory scenarios and API failures without spend | Deterministic acceptance tests and fake SDK failure tests | Full pytest suite | Implemented |

## Phase 1 objectives

| ID | Objective | Evidence | Status |
| --- | --- | --- | --- |
| P1-001 | Analyze assessment requirements | This matrix and project plan | Complete |
| P1-002 | Design system architecture | `docs/ARCHITECTURE.md` | Complete |
| P1-003 | Define folder structure | README and project plan | Complete |
| P1-004 | Define input and output contracts | `docs/OUTPUT_CONTRACT.md` | Complete |
| P1-005 | Create prompt v1.0 | `prompts/v1.0.txt` | Complete |
| P1-006 | Define trust separation | Architecture and prompt | Complete |
| P1-007 | Design validation and uncertainty | Contract and acceptance plan | Complete |
| P1-008 | Identify security risks and limitations | Architecture and security review | Complete |
| P1-009 | Plan the frontend | Architecture frontend section | Complete |
| P1-010 | Define five compulsory test cases | Acceptance plan and examples | Complete |

## Coverage rule

An implementation requirement is complete only when there is a deterministic application rule, a documented contract and a test or observable behavior that verifies it. The final review separately records live OpenAI evidence; the automated suite uses fake clients and does not consume paid API credits.
