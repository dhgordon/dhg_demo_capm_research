# Evidence 05 — GenAI evaluation

- **Protocol:** EVAL_PROTOCOL.md, including the dated notes for D-041 (M6) and D-042 (stricter M5).
- **Judge:** `databricks-claude-opus-5-5`, a different family from the generator `databricks-gpt-5-4`. MLflow 3 `mlflow.genai.evaluate` ran with 4 Guidelines judges and limited concurrency.
- **Results tables:** `research.eval_results` (per measure) and `research.eval_judgments` (per issuer × check, with rationale).

## eval-2026Q3-v1-668ac7d4: v1, first and only frozen run (protocol as of the M6 note)

| Measure | Description | Value | Pass |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.000 | true | queue ranks {'ZDRV': 1, 'ZFNW': 2, 'ZPRV': 3} vs calendar {'ZDRV': 4, 'ZFNW': 5, 'ZPRV': 6}
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.000 | true |
| M4 | numbers in drafts that match gold facts | 1.000 | true |
| M5 | every claim sourced, IDs valid, quotes verbatim | 1.000 | true |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.000 | true |

Judge pass rates: `grounded` 1.000, `no_invented_data` 1.000, `actionable_next_step` 1.000, `hedged_inference` 1.000

| Measure | Description | Value | Pass |
|---|---|---|---|
| M7 | minutes from the last raw file landing to all drafts ready | 152.339 | None |

**Failing checks (0):**

- none

## eval-2026Q3-v1-e3ea95fc: v1 drafts re-evaluated under the stricter M5 (no regeneration)

| Measure | Description | Value | Pass |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.000 | true | queue ranks {'ZDRV': 1, 'ZFNW': 2, 'ZPRV': 3} vs calendar {'ZDRV': 4, 'ZFNW': 5, 'ZPRV': 6}
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.000 | true |
| M4 | numbers in drafts that match gold facts | 1.000 | true |
| M5 | every claim sourced, IDs valid, quotes verbatim | 0.933 | false |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.000 | true |

Judge pass rates: `grounded` 1.000, `no_invented_data` 1.000, `actionable_next_step` 0.933, `hedged_inference` 1.000

| Measure | Description | Value | Pass |
|---|---|---|---|
| M7 | minutes from the last raw file landing to all drafts ready | 152.339 | None |

**Failing checks (2):**

- `ZDRV` M5_sourcing: {"numbers_checked": 16, "numbers_not_in_facts": [], "claims": 11, "unsourced_claims": 0, "invalid_source_ids": ["F.revenue"], "non_verbatim_quotes": [], "tone_quote_verbatim": true, "ids_in_tone_reason": ["F.eps_diluted", "F.revenue", "T.ZDRV_2026Q3"]}
- `ZTSR` M6_actionable_next_step: The guideline requires next_action to be a concrete, specific step, such as a precise question for management or a specific figure to verify, tied to this issuer's results. The response's action is to 'Ask management to clarify what evidence would indicate that industrial and automotive demand is moving from timing-related softness to a firmer recovery.' It does reference issuer-specific context: the industrial and automotive softness and management's 'timing' framing. However, the question itself is open-ended. It names no metric, figure or threshold to verify, such as the dollar share of the

## eval-2026Q3-v2-398efbfc: v2 prompt (the one iteration)

| Measure | Description | Value | Pass |
|---|---|---|---|
| M1 | planted issuers in top 3 of the queue, better than calendar order | 3.000 | true | queue ranks {'ZDRV': 1, 'ZFNW': 2, 'ZPRV': 3} vs calendar {'ZDRV': 4, 'ZFNW': 5, 'ZPRV': 6}
| M2 | ZPRV flagged cautious or negative (baseline: numbers only) |  | true |
| M3 | in-line issuers flagged negative (at most 1 of 12) | 0.000 | true |
| M4 | numbers in drafts that match gold facts | 0.997 | false |
| M5 | every claim sourced, IDs valid, quotes verbatim | 0.933 | false |
| M6 | grounded judge pass rate (D-041); other judges reported without a pass mark | 1.000 | true |

Judge pass rates: `grounded` 1.000, `no_invented_data` 1.000, `actionable_next_step` 0.933, `hedged_inference` 1.000

| Measure | Description | Value | Pass |
|---|---|---|---|
| M7 | minutes from the last raw file landing to all drafts ready | 172.960 | None |

**Failing checks (3):**

- `ZFNW` M4_numeric_accuracy: {"checked": 25, "not_in_facts": ["$619.0"]}
- `ZQND` M5_sourcing: {"numbers_checked": 19, "numbers_not_in_facts": [], "claims": 11, "unsourced_claims": 0, "invalid_source_ids": [], "non_verbatim_quotes": [], "tone_quote_verbatim": false, "ids_in_tone_reason": []}
- `ZDRV` M6_actionable_next_step: The guideline requires next_action to be a concrete, specific step tied to this issuer's results, such as a precise question for management or a specific figure to verify. Generic advice fails. The response asks management to 'clarify what specific indicators would support a more confident call on the bottom, including how it is tracking customer inventory levels, sell-through, and order rates.' This is essentially 'when and how will you call the bottom?', a question that fits any cyclical company in a downturn. It is also largely redundant: on the call, the CEO already named exactly those thr

## Iteration history (before and after)

| Step | What | Result |
|---|---|---|
| Tuning on 2026Q2 (3 runs) | Tightened the number rule; judges given the same inputs as the generator; hedging and verbatim-quote rules | Q2 tuning run 3: M4 1.0, M5 1.0, grounded 1.0 |
| v1 on 2026Q3 (frozen) | First and only frozen run | Every measure passed as implemented. A manual review then found an invalid source ID (`F.revenue`) in ZDRV's tone reason, which M5 didn't check |
| Stricter M5 (dated note) | M5 now checks every source ID written anywhere in the text | v1 re-evaluated: M5 fails (ZDRV) |
| v2 prompt | Tone task gets its own rules, with no source IDs in the reason | Target defect fixed (0 IDs in tone reasons). New failures: ZFNW draft repeats a transcript figure (`$619.0`) to flag a mismatch with the facts (M4), and ZQND's tone quote isn't verbatim (M5) |

## What we claim, and what we don't (EVAL_PROTOCOL.md §6)

- **Claimed:** the morning queue puts the planted issuers first (M1). The explainable score achieves this on its own; the tone component doesn't change the top 3 on this data.
- **Claimed:** the AI reads tone, not just numbers. It flags ZPRV cautious where the numbers-only baseline says positive (M2), with no negative flags on in-line issuers (M3).
- **Claimed:** the grounded judge passes 15 of 15 in every 2026Q3 run (M6).
- **Not claimed:** 'accurate, sourced drafts'. Under the stricter M5, v1 fails on a planted issuer (ZDRV), and v2 fails M4 on a planted issuer (ZFNW). Per §6 there's no such claim until a versioned rerun passes.
- **Not claimed:** analyst hours saved. That's an [ASSUMPTION] in USE_CASE.md.
- **Uncertainty:** with 15 drafts, 0 failures on a check is still consistent with a true failure rate up to about 20% (rule of three, 95%). The drafts share one prompt and model, so they aren't independent.

## Items flagged for review

1. **ZFNW v2 next action:** the draft found that the transcript and one news item state revenue of $619.0M, but the facts say $590.2M. That's a real inconsistency in the synthetic transcript, which the generator's text checks didn't catch. The draft breaks the 'no transcript figures' rule, but the content is useful. Policy decision for the builder: allow labeled discrepancies in the next action?
2. **Judge variance:** the actionable-next-step judge scored the *same* v1 drafts 15 of 15 in one run and 14 of 15 in the next (ZTSR). Judge outputs aren't deterministic, so single-run judge rates are approximate.
3. **ZQRL is flagged cautious** although its results were in line. The evidence (guidance below consensus, a 'measured view of the holiday consumer') is defensible. It's ranked 4th, below the planted three.
4. **M7 (152–173 minutes)** is dominated by the manual gap between my pipeline and AI runs. A single orchestrated run is needed for a representative figure.
