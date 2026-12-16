# Evidence 05 — GenAI evaluation and iteration history

Generated 2026-12-16 01:01:22 UTC by tools/generate_evidence.py from the live workspace.

Proves the AI output was evaluated against EVAL_PROTOCOL.md: the M1–M7 results for every 2026Q3 evaluation run, the judge pass rates, every failing check with its reason, and the order of runs (v1 frozen, v1 under the stricter M5, v2).

## Evaluation runs on 2026Q3, in order

| run_id | prompt_version | evaluated_at |
|---|---|---|
| eval-2026Q3-v1-668ac7d4 | v1 | 2026-12-15T19:09:54.652Z |
| eval-2026Q3-v1-e3ea95fc | v1 | 2026-12-15T19:24:27.189Z |
| eval-2026Q3-v2-398efbfc | v2 | 2026-12-15T19:30:32.811Z |

## eval-2026Q3-v1-668ac7d4 (prompt v1, 2026-12-15T19:09:54.652Z)

| measure_id | measure | value | passed |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.0 | true |
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.0 | true |
| M4 | numbers in drafts that match gold facts | 1.0 | true |
| M5 | every claim sourced, IDs valid, quotes verbatim | 1.0 | true |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.0 | true |
| M7 | minutes from the last raw file landing to all drafts ready | 152.339 |  |

| judge | pass_rate | drafts |
|---|---|---|
| actionable_next_step | 1.0 | 15 |
| grounded | 1.0 | 15 |
| hedged_inference | 1.0 | 15 |
| no_invented_data | 1.0 | 15 |

Failing checks:

_(no rows)_

## eval-2026Q3-v1-e3ea95fc (prompt v1, 2026-12-15T19:24:27.189Z)

| measure_id | measure | value | passed |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.0 | true |
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.0 | true |
| M4 | numbers in drafts that match gold facts | 1.0 | true |
| M5 | every claim sourced, IDs valid, quotes verbatim | 0.933 | false |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.0 | true |
| M7 | minutes from the last raw file landing to all drafts ready | 152.339 |  |

| judge | pass_rate | drafts |
|---|---|---|
| actionable_next_step | 0.933 | 15 |
| grounded | 1.0 | 15 |
| hedged_inference | 1.0 | 15 |
| no_invented_data | 1.0 | 15 |

Failing checks:

| ticker | check | reason |
|---|---|---|
| ZDRV | M5_sourcing | {"numbers_checked": 16, "numbers_not_in_facts": [], "claims": 11, "unsourced_claims": 0, "invalid_source_ids": ["F.revenue"], "non_verbatim_quotes": [], "tone_quote_verbatim": true, "ids_in_tone_reason": ["F.eps_diluted", "F.revenue", "T.ZDRV_2026Q3"]} |
| ZTSR | M6_actionable_next_step | The guideline requires next_action to be a concrete, specific step, such as a precise question for management or a specific figure to verify, tied to this issuer's results. The response's action is to 'Ask management to clarify what evidence would indicate that industrial and automotive demand is moving from timing-related softness to a firmer recovery.' It does reference issuer-specific context:  |

## eval-2026Q3-v2-398efbfc (prompt v2, 2026-12-15T19:30:32.811Z)

| measure_id | measure | value | passed |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.0 | true |
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.0 | true |
| M4 | numbers in drafts that match gold facts | 0.997 | false |
| M5 | every claim sourced, IDs valid, quotes verbatim | 0.933 | false |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.0 | true |
| M7 | minutes from the last raw file landing to all drafts ready | 172.96 |  |

| judge | pass_rate | drafts |
|---|---|---|
| actionable_next_step | 0.933 | 15 |
| grounded | 1.0 | 15 |
| hedged_inference | 1.0 | 15 |
| no_invented_data | 1.0 | 15 |

Failing checks:

| ticker | check | reason |
|---|---|---|
| ZFNW | M4_numeric_accuracy | {"checked": 25, "not_in_facts": ["$619.0"]} |
| ZQND | M5_sourcing | {"numbers_checked": 19, "numbers_not_in_facts": [], "claims": 11, "unsourced_claims": 0, "invalid_source_ids": [], "non_verbatim_quotes": [], "tone_quote_verbatim": false, "ids_in_tone_reason": []} |
| ZDRV | M6_actionable_next_step | The guideline requires next_action to be a concrete, specific step tied to this issuer's results, such as a precise question for management or a specific figure to verify. Generic advice fails. The response asks management to 'clarify what specific indicators would support a more confident call on the bottom, including how it is tracking customer inventory levels, sell-through, and order rates.' T |

The changes between runs (dated protocol notes, prompt v2) are recorded in EVAL_PROTOCOL.md's change log and BUILD_LOG.md. What is and isn't claimed follows EVAL_PROTOCOL.md §6.
