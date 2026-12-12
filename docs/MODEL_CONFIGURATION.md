# Model Configuration

## Defaults

| Setting | Default | Source |
| --- | --- | --- |
| Primary provider | OpenAI | Automatic default; settings popover for evaluation |
| OpenAI model | Code fallback `gpt-5-mini`; final local verification used `gpt-6.1-terra` | `.env` `OPENAI_MODEL` or settings popover |
| Timeout | 60 seconds | `.env` `OPENAI_TIMEOUT_SECONDS` |
| Maximum output tokens | 1,400 | `.env` `OPENAI_MAX_OUTPUT_TOKENS` |
| Automatic retries | 0 | `.env` `OPENAI_MAX_RETRIES` |
| Prompt | v1.2 | Settings popover; v1.0 and v1.1 remain selectable |
| Offline provider | Deterministic Mock | Explicit sidebar selection |
| Optional local provider | Ollama | Explicit sidebar selection; not installed |

## Configuration steps

Copy `.env.example` to `.env` in the project root and enter the key locally. Never paste the key into chat or commit the file. The application reports only a boolean configuration status.

The model can be changed in the sidebar or by setting `OPENAI_MODEL`. The application does not silently replace an unavailable model. It returns an explicit provider error so the user can choose a supported model.

## Cost telemetry

The adapter reads `input_tokens`, `output_tokens` and `total_tokens` from the Responses API usage object. For models present in the local price table it calculates an estimate and shows it in the results workspace. It reports null for unknown pricing. Estimates are informational and are not billing statements.

The automated suite uses fake usage values and fake SDK responses. It does not make paid requests.

## OpenAI account availability note

The repository retains `gpt-5-mini` as its code fallback, while the configured local `.env` used for the final review selected `gpt-6.1-terra`. The final review verified model availability and live generation with that configured model. If a configured model is unavailable, the application returns an explicit provider error; it does not silently substitute another model.
