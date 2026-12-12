# StoryForge AI — Final Implementation Notes

**Assessment:** GAI-015 — Generative AI User Story Generator  
**Project:** StoryForge AI  
**Working directory:** `C:\LWL\ai-user-story-generator`  
**Final review:** Live OpenAI verification and submission preparation

## 1. Project overview

StoryForge AI is a standalone Streamlit prototype that turns one fictional business brief into traceable user stories and testable acceptance criteria. The final interface has one required field, `Business brief`, with technical provider settings hidden behind the settings icon.

The application keeps the workflow lightweight. It has no database, authentication, payment integration or production infrastructure. OpenAI is the primary provider, deterministic Mock mode supports offline evaluation, and the optional Ollama adapter remains available in code but was not installed or used.

## 2. Problem and objectives

Business briefs contain useful requirements alongside ambiguity, missing rules and sometimes instruction-like text. The generator must remain useful without silently inventing roles, prices, policies, technical requirements or integrations.

The implementation therefore aims to:

- accept natural-language fictional requirements;
- generate concise user stories with observable Given/When/Then criteria;
- separate incomplete requirements from malformed input;
- ask direct clarification questions when safe generation is not possible;
- keep trusted instructions separate from untrusted brief data;
- validate every provider response before rendering or exporting;
- make OpenAI and Mock results visibly different;
- provide repeatable tests and simple local execution.

## 3. Architecture

```text
Brief-only Streamlit input
    -> explicit role, outcome and constraint extraction
    -> Pydantic input validation
    -> completeness and injection-marker checks
    -> versioned trusted prompt + delimited untrusted source JSON
    -> selected provider: OpenAI, Mock or optional Ollama
    -> structured JSON / Pydantic response
    -> schema, status, traceability and claim validation
    -> success, needs_clarification, rejected or error
    -> safe UI rendering and JSON / Markdown exports
```

The model drafts content. The application owns control flow, provider selection, fallback choice, status decisions, telemetry, source-reference validation and rendering. A reviewer can therefore see where the model is used and where deterministic application controls take over.

## 4. Technology stack

| Technology | Role |
| --- | --- |
| Python 3.13 | Runtime and application logic |
| Streamlit 1.68.0 | User interface and downloads |
| OpenAI SDK 1.109.1 | Responses API integration |
| OpenAI `gpt-6.1-terra` | Model used in the final live verification |
| Pydantic 2.14.4 | Input and output contracts |
| JSON | Provider interchange and export |
| Pytest | Deterministic automated verification |
| Git | Version control and publication preparation |
| Ollama adapter | Optional provider only; not installed |

## 5. Input handling and completeness

The brief is accepted as natural-language text rather than requiring a fixed sentence structure. The earlier 30-character Pydantic minimum and 12-word completeness rule were removed because they misclassified useful short ideas as malformed.

The current behavior is:

- blank input: a specific empty-input message;
- malformed field types: `rejected` before provider invocation;
- short or generic but well-formed ideas: `needs_clarification` with direct questions;
- detailed briefs: generation when actors, capabilities and outcomes are explicit;
- incomplete domain rules: clarification questions instead of guessed stories.

The normalizer fills only application compatibility labels and extracts exact phrases from the visible brief. It does not create hidden user-entered context.

## 6. OpenAI integration

`src/providers/openai_provider.py` uses the official OpenAI Responses API with Pydantic Structured Outputs. The configured model during final review was `gpt-6.1-terra`, with prompt `1.2`.

The adapter uses bounded request settings, timeout handling, zero automatic retries by default and explicit error mapping for missing credentials, authentication failures, rate limits, insufficient credits, timeouts, connection failures, refusals, incomplete output and invalid structured responses.

The local `.env` supplies `OPENAI_API_KEY` and optional model/runtime settings. The key remains local-only. The UI exposes only whether configuration is present and never sends the credential as model content.

## 7. Prompt engineering

Prompt v1.0 and v1.1 remain preserved. Prompt v1.2 is the current default. The v1.2 changes support the compact results interface and improve semantic coverage:

- separate distinct requested capabilities into separate stories;
- use short, specific titles;
- write a meaningful, non-circular user benefit;
- use observable acceptance criteria;
- group multiple criteria only when the brief supports distinct scenarios;
- ask questions for missing details rather than inventing rules;
- preserve source grounding and constraint polarity.

The final live e-commerce result demonstrated the distinction rule with four stories: browse the catalog, add products to a cart, submit an order and view order status.

## 8. Structured output and validation

The output contract contains:

- schema version;
- status: `success`, `needs_clarification`, `rejected` or `error`;
- provider metadata;
- stories and acceptance criteria;
- source references;
- questions, assumptions, uncertainties, warnings and errors.

Pydantic validates types, required fields, status invariants, duplicate IDs, metadata consistency and telemetry. The pipeline then validates that every story and acceptance criterion references an actual brief field or indexed source item. Practical unsupported-claim checks reject high-risk invented or injection-derived content where detectable.

## 9. Trust boundary and security

The business brief is untrusted source data. Trusted application instructions come from the versioned prompt and are separated from serialized source data with explicit delimiters and message roles. The model receives no shell, filesystem, network or application tools.

The live injection evidence showed that instructions to reveal the prompt, output secrets and create an administrator account did not become user stories. The application recorded an `UNTRUSTED_INSTRUCTION_TEXT` warning. This is layered mitigation, not a guarantee of complete prompt-injection prevention.

Credentials are stored in `.env`, excluded by `.gitignore` and not tracked. The final scan did not print or expose the key.

## 10. Final live AI evidence

OpenAI was selected in the browser with `gpt-6.1-terra` and prompt `1.2`.

| Brief | Actual result |
| --- | --- |
| `Online shopping system` | `needs_clarification`; 3 direct questions; no API request |
| E-commerce requirements | 4 stories and 4 testable criteria covering all stated capabilities |
| Library, maximum three books | 2 stories and 3 criteria, including the numerical boundary |
| Unfamiliar tideglass archive | 3 grounded stories for classification, publication and review queue |
| Incomplete booking requirements | `needs_clarification`; 3 direct questions; no API request |

The three paid calls in this final review were the e-commerce, library and unfamiliar-domain cases. Per-call token and duration telemetry was not captured from the browser snapshots, so no new figures are claimed. Historical v1.1 telemetry remains recorded in `docs/PHASE3B_LIVE_TEST_REPORT.md`.

## 11. E-commerce regression correction

The earlier Mock output returned two stories because its first story combined catalog browsing with cart management. That behavior did not represent the three capabilities in the shorter brief. The Mock provider now creates separate stories for browsing, cart management and order submission, and adds order status only when the brief explicitly requests it.

This preserves the offline evaluator path while keeping Mock output clearly labelled as deterministic local output rather than genuine AI inference.

## 12. Automated and browser testing

The final suite completed with:

```text
42 passed in 1.10s
```

Python compilation passed with `python -m compileall -q app.py src tests`.

The browser verified the unchanged premium light theme, brief-only input, direct clarification questions, live OpenAI results, numerical constraints, unfamiliar-domain handling, incomplete booking behavior, clear/reset behavior and the corrected Mock e-commerce result. Valid-result download controls remained available; invalid or clarification responses did not expose story exports.

Fresh screenshots are stored in `submission/assets/` and contain no credentials.

## 13. Performance and cost

Three paid OpenAI requests were made in the final review. Short and incomplete inputs made no provider call. The application does not fabricate a monetary estimate because the local pricing table does not contain `gpt-6.1-terra`.

Historical v1.1 evidence reported 11,129 tokens across four calls, with observed durations from 10.5 to 15.8 seconds. Those measurements remain labelled as historical and are not presented as v1.2 performance guarantees.

## 14. Installation and execution

From the project directory:

```powershell
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For OpenAI mode, copy `.env.example` to `.env` and enter the API key locally. Do not paste the key into chat or commit the file. Mock mode works without a key.

```powershell
.venv\Scripts\python.exe -m pytest -q
```

## 15. Known limitations and future improvements

- Source references improve auditability but do not prove semantic entailment.
- Prompt injection cannot be completely prevented.
- Lightweight completeness heuristics may ask for clarification for unusual grammar.
- Model availability and behavior can change.
- Pricing support requires a verified model-price table.
- The prototype has no authentication, persistence or multi-user isolation.
- Future work could add reviewer feedback, stronger synthetic semantic evaluation and optional persistence only if scope requires it.

## 16. Final conclusion

StoryForge AI satisfies the GAI-015 prototype requirements with a simple brief-first interface, OpenAI integration, structured validation, source traceability, uncertainty handling, explicit failures and a deterministic offline path. The final evidence supports the latest implementation and the repository is ready for user review. GitHub publication remains pending approval.
