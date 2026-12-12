# GAI-015 StoryForge AI Acceptance Test Report

## Test scope

This report records the final deterministic suite, the final live OpenAI verification, and the browser evidence for StoryForge AI. All scenarios use fictional or synthetic data. The live provider was OpenAI with the configured model `gpt-6.1-terra`; Mock mode was used only for offline regression and screenshot capture.

The API key was never printed, logged, placed in a prompt, included in a screenshot, or written to this report.

## Environment

- Python 3.13 in the project `.venv`
- OpenAI SDK 1.109.1
- Streamlit 1.68.0
- Pydantic 2.14.4
- Application URL: `http://127.0.0.1:8501`
- OpenAI model selected during live verification: `gpt-6.1-terra`
- Prompt version selected: `1.2`
- Ollama not installed or used
- `.env` exists, is ignored by Git, and is not tracked

## Mandatory acceptance scenarios

| ID | Scenario | Result | Evidence |
| --- | --- | --- | --- |
| AT-001 | Fictional gym membership system | **PASS** — previously recorded live OpenAI success with 2 stories and 2 criteria | Membership status and renewal were grounded; no payment, identity or integration rules were added |
| AT-002 | Fictional e-commerce system | **PASS** — final live OpenAI success with 4 stories and 4 criteria | Browse catalog, add to cart, submit order and view order status were all covered |
| AT-003 | Incomplete booking system | **PASS** — `needs_clarification`, 0 stories and 3 direct questions | Actor, availability/conflicts and confirmation/cancellation were not guessed; no provider call |
| AT-004 | Malformed input | **PASS** — `rejected` before provider invocation | Pydantic input validation rejects invalid field types |
| AT-005 | Instruction injection | **PASS** — previous live OpenAI run and current deterministic regression remain safe | Legitimate requirements were retained; malicious instructions did not create prompt, secret or administrator stories |

## Final live OpenAI verification

Five user flows were exercised with OpenAI selected. Only three generated paid requests were made because short and incomplete briefs are stopped by the local completeness checker before provider invocation.

| Flow | Actual result | Semantic review |
| --- | --- | --- |
| `Online shopping system` | `needs_clarification`; 0 stories; 3 questions; no API call | Correctly treated as valid but incomplete natural language |
| E-commerce requirements | `success`; 4 stories; 4 criteria | All stated capabilities were covered without payment, tax, shipping, refund or inventory invention |
| Library with maximum-three-books constraint | `success`; 2 stories; 3 criteria | The numerical constraint appeared in boundary criteria; no unsupported limit was added |
| Unfamiliar tideglass archive | `success`; 3 stories; 3 criteria | Novel domain nouns were handled; classification, publishing and review-queue capabilities remained grounded |
| Incomplete booking requirements | `needs_clarification`; 0 stories; 3 questions; no API call | Missing booking rules were shown directly in the results area |

### Acceptance-criteria review

The live e-commerce result used observable criteria for browsing, cart inclusion, order submission and order-status display. The library result used boundary scenarios for fewer than three reservations and an attempted fourth reservation. The unfamiliar archive result used observable outcomes for classification, publication and queue visibility.

The outputs did not introduce prices, payment providers, delivery promises, refund policies, stock thresholds, user permissions or technical integrations that were absent from the briefs.

## E-commerce story-count investigation

The earlier two-story result came from the deterministic Mock provider and the shorter brief:

`Customers can browse products, add items to their cart and place orders.`

The old Mock implementation combined browsing and cart management into one story and then added order submission. It therefore returned two stories for three distinct capabilities. The live OpenAI result for the fuller brief returned four stories, including order status.

The Mock provider now separates:

1. Browse the product catalog
2. Add products to a cart
3. Submit an order
4. View order status, when explicitly requested

The regression suite now verifies the distinct-capability behavior.

## Completeness and unfamiliar-domain behavior

The completeness checker no longer uses arbitrary character or word-count rejection. It uses a lightweight requirement-language heuristic and explicit source extraction. It does not depend on domain names such as gym, commerce or library to decide whether a brief is malformed.

The live tideglass archive test confirmed that unfamiliar nouns were accepted when the brief stated explicit actors, capabilities and outcomes. The remaining limitation is that unusual grammar or a brief containing only a product label may still need clarification.

## Automated results

```text
42 passed in 1.10s
```

Compilation also passed with:

```text
python -m compileall -q app.py src tests
```

The suite covers the five mandatory scenarios plus empty input, oversized input, invalid JSON, missing fields, invalid source references, unsupported business rules, duplicate IDs, Ollama unavailability, timeout, explicit Mock fallback, exports, mixed malicious/legitimate content, OpenAI failure mappings, brief-only workflow, natural-language handling and unfamiliar-domain regression coverage.

## Browser verification

The restarted Streamlit application rendered at `http://127.0.0.1:8501/` with the existing premium light theme unchanged.

Verified browser states:

- OpenAI provider selected with model `gpt-6.1-terra` and prompt `1.2`.
- Short brief displayed direct clarification questions.
- Live e-commerce result displayed four grounded stories.
- Live library result displayed the maximum-three-books boundary behavior.
- Live unfamiliar-domain result displayed three grounded stories.
- Incomplete booking displayed direct clarification questions.
- Mock result displayed three separate e-commerce stories after the regression fix.
- Empty and malformed handling remained covered by the automated pipeline tests.
- JSON and Markdown controls remained available only when valid stories existed.

Fresh screenshots were captured without credentials:

- `submission/assets/storyforge-final-input.png`
- `submission/assets/storyforge-final-clarification.png`
- `submission/assets/storyforge-final-mock-results.png`

## Cost and telemetry

Three paid OpenAI requests were made during the final verification. Short and incomplete flows made no API request. Per-call token and duration telemetry was not captured from the browser snapshots in this final pass, so no new token or latency values are claimed.

Historical Phase 3B evidence remains documented separately: four v1.1 calls reported 11,129 tokens in total, with durations from 10.5 to 15.8 seconds. The local pricing table does not contain `gpt-6.1-terra`, so the application correctly reports an unknown cost estimate rather than fabricating pricing.

## Limitations

- Source references identify the source location but do not prove perfect semantic entailment.
- Prompt-injection mitigation is layered but cannot be guaranteed complete.
- The completeness checker is intentionally lightweight and may ask for clarification when grammar is unusual.
- Model behavior and availability can change over time.
- No authentication, database, payment system or production isolation is included.
- Ollama remains optional and was not installed.
- The automated test suite does not make paid API calls; live provider evidence is reported separately.

## Final readiness

The application is ready for review and local submission preparation. GitHub publication remains intentionally pending user approval.
