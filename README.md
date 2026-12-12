# GAI-015 — Generative AI User Story Generator

Final local implementation package for the individual Generative AI technical assessment. StoryForge AI converts one fictional business brief into traceable user stories with testable acceptance criteria.

## Current status

- OpenAI is the primary provider through the Responses API and Pydantic Structured Outputs.
- The locally configured OpenAI model is used automatically; the current verified configuration is `gpt-6.1-terra`.
- Deterministic Mock mode remains available for offline, repeatable tests and is clearly labelled as mock output.
- Ollama remains an optional adapter only. Ollama was not installed and no model was downloaded.
- API credentials are read from a local `.env` file and are never printed, logged, sent to the model, or shown in the UI.
- Phase 3B live testing has been recorded in `docs/PHASE3B_LIVE_TEST_REPORT.md`.
- The brief-only workflow was browser-verified with a premium light interface, compact document-style result cards, grouped Given/When/Then criteria, compact export actions and collapsed evidence. The complete deterministic suite contains 42 passing tests.

## Beginner-friendly architecture

Think of the application as a controlled pipeline:

1. The user enters a fictional business brief in one primary text area.
2. The normalizer extracts only explicitly stated roles, objectives and constraints from that brief; no hidden user-entered context is added.
3. Pydantic validates the normalized source shape and deterministic checks decide whether the brief is complete enough.
4. A versioned trusted prompt is sent with the brief in a separate, explicitly untrusted source-data message.
5. The selected provider returns a structured response. OpenAI is primary; Mock and Ollama are explicit alternatives in the settings popover.
6. Pydantic, traceability and unsupported-claim checks validate the response before rendering.
7. The workspace displays compact plain-language story cards, grouped acceptance criteria, collapsed evidence/questions/developer details and downloads.

The model is a replaceable content provider, not the authority for application control flow. A provider failure never silently becomes a Mock result. Mock fallback is available only when the user explicitly enables it.

## Project structure

    app.py                         Streamlit dashboard
    src/contracts.py               Pydantic input/output contracts and telemetry
    src/completeness.py            Deterministic requirements completeness checks
    src/config.py                  Local `.env` configuration loader
    src/prompt_loader.py           Versioned prompts and trust-boundary assembly
    src/pipeline.py                Provider orchestration and explicit fallback
    src/input_normalization.py    Brief-only contract normalization
    src/validation.py              Output, source-reference and claim checks
    src/exports.py                 JSON and Markdown export
    src/providers/base.py          Provider protocol and errors
    src/providers/mock_provider.py Deterministic local provider
    src/providers/openai_provider.py OpenAI Responses API adapter
    src/providers/ollama_provider.py Optional local Ollama adapter
    tests/                         Deterministic unit and acceptance tests
    docs/                          Planning, architecture, security and QA documents
    prompts/v1.0.txt               Preserved baseline prompt
    prompts/v1.1.txt               Preserved OpenAI hardening prompt
    prompts/v1.2.txt               Latest concise-output prompt used by default
    examples/test_cases.json       Synthetic mandatory scenarios
    .env.example                   Empty local configuration template
    requirements.txt               Reproducible virtual-environment dependencies

## Environment

The final Phase 3 inspection found Python 3.13.0 and Git 2.55.0.windows.5. No Ollama executable or local model was installed. Hardware inspection found approximately 15.69 GB usable RAM, a 6-core/12-thread Intel i5-11400H, an NVIDIA RTX 3050 Laptop GPU with approximately 4 GB VRAM, and 120.2 GB free on C:. No local model recommendation is needed for the OpenAI-first phase.

## Setup and launch

From `C:\LWL\ai-user-story-generator`:

    .venv\Scripts\activate
    python -m pip install -r requirements.txt

For OpenAI mode, copy `.env.example` to `.env` and enter the key locally in:

    C:\LWL\ai-user-story-generator\.env

Set only local values such as:

    OPENAI_API_KEY=your-key-here
    OPENAI_MODEL=gpt-5-mini
    OPENAI_TIMEOUT_SECONDS=60
    OPENAI_MAX_OUTPUT_TOKENS=1400
    OPENAI_MAX_RETRIES=0

Do not paste the key into chat, commit `.env`, or put it in a business brief. The dashboard shows only whether a key is configured, never its value.

Start the dashboard:

    .venv\Scripts\python.exe -m streamlit run app.py

The local dashboard is normally available at [http://localhost:8501](http://localhost:8501).

Run the deterministic suite:

    .venv\Scripts\python.exe -m pytest -q

Live OpenAI calls are intentionally not required by the automated suite. Failure tests use fakes so they do not spend API credits. If no local key is configured, use Mock mode for offline demonstration.

## Provider and model policy

The default interface automatically uses the locally configured OpenAI provider, model and latest approved prompt version `1.2`. OpenAI, Mock mode, Ollama and evaluation controls remain available behind the compact settings icon. The selected model, prompt version, duration, token usage and estimated cost are recorded in the validated response. The application does not silently change models or providers.

The OpenAI adapter sends the trusted prompt and serialized source data using the Responses API `parse` helper with the `GenerationResponse` Pydantic schema. Refusals, incomplete responses, invalid structured output, timeouts, rate limits, authentication failures, insufficient credits and other API errors become explicit application statuses.

Cost estimates use the configured model's known per-token rates when available. An unknown model returns a null estimate rather than pretending the cost is known. See `docs/MODEL_CONFIGURATION.md`.

## Scope and limitations

The prototype intentionally excludes authentication, a database, payment processing, production hosting, external business data, tool execution, shell access and claims of complete prompt-injection protection. All assessment examples are fictional and synthetic. Source references support review and traceability, but a matching reference does not prove semantic correctness; a reviewer must still inspect generated wording and uncertainty.

See `docs/SECURITY_REVIEW.md`, `docs/ARCHITECTURE.md` and `docs/ACCEPTANCE_TEST_PLAN.md` for the detailed design and evidence plan.

## Final assessment materials

Phase 4 review materials are in `submission/`, including the editable PowerPoint, implementation report PDF, acceptance report and demonstration script. The final traceability matrix is in `docs/FINAL_TRACEABILITY_MATRIX.md`.
