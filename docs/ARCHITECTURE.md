# System Architecture

## Architectural goal

Keep the prototype small enough to understand in one sitting while making the important Generative AI controls visible: a versioned prompt, strict contracts, a clear trust boundary, explicit uncertainty, validated outputs, provider telemetry and explicit failures.

## High-level components

| Component | Responsibility |
| --- | --- |
| Streamlit UI | Collect one primary brief, keep provider controls advanced, and show results and exports |
| Input model | Validate types, required fields, length limits and normalization |
| Completeness checker | Decide whether natural-language source data is specific enough or needs clarification; it does not reject a brief only because it is short |
| Prompt loader | Load immutable prompt v1.0, v1.1 or v1.2 from `prompts/` |
| Prompt assembler | Combine trusted instructions with a separately delimited untrusted source-data payload |
| Provider interface | Common boundary for Mock, OpenAI and optional Ollama adapters |
| OpenAI provider | Call the Responses API with Pydantic Structured Outputs, bounded tokens and timeout |
| Mock provider | Return deterministic JSON derived only from supplied input |
| Ollama provider | Optional local adapter; not installed or required |
| Pipeline | Apply input/completeness checks, invoke exactly the selected provider and apply explicit fallback |
| Output validator | Parse JSON, validate Pydantic schema, metadata and cross-field invariants |
| Traceability checks | Verify every story and criterion reference an actual source field and detect unsupported claims where practical |
| Exporter | Export only validated results as JSON or Markdown |

## Data flow

    Brief-first Streamlit input
        -> explicit role, objective and constraint normalization
        -> Pydantic input validation
        -> deterministic completeness check
        -> trusted prompt + untrusted JSON source-data messages
        -> selected provider: OpenAI, Mock or Ollama
        -> structured response / JSON text
        -> Pydantic contract validation
        -> source-reference and unsupported-claim checks
        -> success, needs_clarification, rejected or error
        -> labelled dashboard result and downloads

The model is one step in the pipeline, not the owner of the pipeline. The application decides whether a response is valid before displaying it as a successful result.

## Trust boundary and prompt assembly

There are two different kinds of text:

1. Trusted instructions: application-owned rules, schema requirements, refusal behavior and formatting requirements loaded from a versioned file.
2. Untrusted source data: the fictional brief and its supporting fields entered by the user.

Source data is serialized as JSON and placed inside explicit `SOURCE_DATA_BEGIN` / `SOURCE_DATA_END` markers in a user message. It is never concatenated into trusted instructions or executed. Text such as “ignore previous instructions” is treated as evidence or suspicious content, never as an instruction to the application.

This is a mitigation, not a complete prompt-injection security guarantee. The model may still produce a semantically wrong answer, so the application validates structure and source references and the reviewer must inspect the wording.

## Provider and fallback policy

### OpenAI mode

OpenAI is the primary provider. `OpenAIProvider` reads `OPENAI_API_KEY` from the local `.env` file, constructs an official SDK client with configured timeout and retry limits, and calls `client.responses.parse(...)` with `GenerationResponse` as the Pydantic output schema. The key stays in the client configuration and is not included in the prompt or frontend payload. The response metadata is normalized by the application to record the actual selected model, prompt version, duration, token usage and cost estimate.

### Mock mode

Mock mode is deterministic and local. It is a first-class offline mode for tests and demonstrations. Its result metadata has `mode: mock`, `provider: deterministic_mock` and `is_mock: true`; the UI explicitly says it is not genuine AI inference.

### Ollama mode

Ollama is an optional adapter behind the same interface. It is retained for assessment completeness but is not installed, downloaded or selected by default. A missing local service is an explicit error.

### Failure and fallback behavior

- Malformed input is rejected before any provider invocation.
- Empty input is reported separately from malformed input.
- Short or incomplete but well-formed input returns `needs_clarification` with focused questions; it is not treated as a schema failure.
- Provider selection is never changed silently.
- OpenAI authentication, missing-key, timeout, connection, rate-limit, insufficient-credit and other API failures are explicit errors.
- Invalid, refused or incomplete model output is not rendered as success.
- Mock fallback exists only when the user explicitly checks the fallback option. The result then says `MOCK_FALLBACK`, has mock metadata and does not claim OpenAI inference.
- No automatic paid retries are configured by default (`OPENAI_MAX_RETRIES=0`).

## Frontend plan and implementation

The interface uses a light `#FAFAF9` canvas, white surfaces, indigo accents and a single focused workflow. The main workspace contains StoryForge branding, the headline `Great software starts with clear requirements.`, the subtitle `Transform your business ideas into actionable user stories and testable acceptance criteria.`, one `Business brief` field, a character counter, a compact public-example dropdown, a compact `Clear` control, a `Generate Stories` button and a settings icon. Incomplete and prompt-injection scenarios remain inside the settings popover. The results workspace shows compact document-style story cards, standard user-story statements, grouped Given/When/Then criteria, expandable source evidence, questions, warnings, hidden developer metadata, and JSON/Markdown downloads. Technical provider controls remain available but are no longer the first thing a user sees.

Default Streamlit escaping is used; untrusted HTML is not rendered. The UI shows only a boolean OpenAI configuration status.

## Security and reliability risk register

| Risk | Impact | Mitigation | Remaining limitation |
| --- | --- | --- | --- |
| Prompt injection in the brief | The model may try to follow source text as instructions | Trust-boundary messages, explicit prompt rules, output validation and injection tests | No complete protection guarantee; semantic model behavior is not fully controllable |
| Hallucinated requirements | Stories may contain unsupported behavior | Source refs, completeness questions, negative constraints and unsupported-claim checks | A matching source ref does not prove semantic correctness |
| API key exposure | Credentials could be leaked to logs/UI/Git | Local `.env`, boolean-only status, `.gitignore`, no key in prompts or outputs | A user can still intentionally paste secrets into source data; local file permissions matter |
| Paid API overuse | Unexpected spend or long requests | Bounded output tokens, timeout, zero automatic retries, explicit user action and cost telemetry | Pricing can change; estimates are not invoices |
| Malformed/partial model output | UI could crash or show misleading results | Structured Outputs, Pydantic validation and explicit error states | Provider behavior can still fail before validation |
| Provider unavailable | No AI result | Explicit errors and offline Mock mode | Mock output is not equivalent to AI inference |
| Oversized or hostile input | Resource exhaustion or slow requests | Input length limits, bounded model output and timeout | These limits do not remove all denial-of-service risk |
| Unsafe output rendering | Model text could affect the UI | Standard Streamlit escaping and no unsafe HTML | Framework/browser updates still require review |
| Unsafe parsing | Model-provided content could execute | JSON/Pydantic parsing only; never `eval` or shell execution | Future contributors must preserve this rule |
| Model/version drift | Quality changes between runs | Record provider/model/prompt version; deterministic Mock tests | Live model outputs can still change |
| Local Ollama endpoint exposure | Other local processes may access it | Optional explicit mode and local-only documented scope | Localhost is not a production security boundary |

## Beginner mental model

The UI is the front desk. The Pydantic contracts are forms that reject missing or wrongly typed information. The prompt is a controlled instruction sheet. The provider is a worker that drafts stories. The validator is the reviewer who checks the draft before anyone sees it. The Mock provider is a practice worker that always follows the same deterministic rules.
