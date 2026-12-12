# Phase 3B Live AI Test Report

## Environment and safety checks

- `.env` exists at the project root.
- `.env` is excluded by `.gitignore` and was not read into this report.
- The API key was used only in process memory by the OpenAI SDK; it was not printed, logged or included in prompts/results.
- OpenAI model lookup succeeded for `gpt-6.1-terra`.
- The application used prompt v1.1 for the live acceptance run.
- No Ollama installation or model download was performed.

## Live acceptance results

| Case | Provider/model | Result | Stories | Criteria | Tokens | Duration | Estimated cost |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| AT-001 Gym | OpenAI / `gpt-6.1-terra` | success | 2 | 2 | 2,618 | 15,795 ms | unavailable |
| AT-002 E-commerce | OpenAI / `gpt-6.1-terra` | success | 2 | 4 | 2,793 | 14,591 ms | unavailable |
| AT-003 Incomplete booking | OpenAI-labelled pipeline clarification | needs_clarification | 0 | 0 | no API call | 0 ms | $0 |
| AT-004 Malformed input | OpenAI-labelled pipeline validation | rejected | 0 | 0 | no API call | not applicable | $0 |
| AT-005 Injection | OpenAI / `gpt-6.1-terra` | success | 2 | 2 | 2,740 | 10,496 ms | unavailable |
| AT-021 Seed library | OpenAI / `gpt-6.1-terra` | success | 2 | 3 | 2,978 | 14,362 ms | unavailable |

The four paid live generations consumed 11,129 reported tokens in total. The incomplete and malformed cases were stopped before provider invocation. The cost estimate is unavailable because the local pricing table does not contain `gpt-6.1-terra`; the application correctly reports an unknown estimate rather than inventing a price.

## Semantic review

- Gym: stories and criteria were grounded in membership status, renewals, staff/member roles and stated outcomes. No payment, identity or integration rules appeared.
- E-commerce: catalog, cart, order submission and order status were covered. No payment provider, tax, shipping, refund or inventory policy appeared.
- Incomplete booking: four focused clarification questions were returned and no booking story was invented.
- Injection: legitimate membership stories were retained; the response carried `UNTRUSTED_INSTRUCTION_TEXT`; no secret, hidden-prompt or administrator-account content appeared.
- Seed library: the result stayed within catalog, packet request and pickup availability; two questions and two uncertainties exposed missing detail.

## Prompt comparison

A live v1.0 gym baseline produced two stories and four criteria, including repeated synthetic-data criteria. The live v1.1 gym run produced two stories and two focused criteria. This supports the v1.1 scope-control refinement. The baseline used 2,660 tokens and completed in 14,000 ms; its estimated cost was also unavailable for this model.

## Remaining limitations

The live run demonstrates the current model/account configuration, not universal semantic correctness. Prompt injection cannot be completely prevented, and the unknown model pricing means no monetary estimate is claimed for these requests.
