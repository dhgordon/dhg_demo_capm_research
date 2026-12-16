# Evaluation Protocol

- **Written:** 2026-12-15, before any AI output was produced or evaluated (D-030).
- **Rule:** this file is not rewritten. Any change is a dated note appended in the "Change log" at the end, and earlier results stay in `evidence/`.

## 1. What we claim, and what we don't

| Claim we test | Measured? |
|---|---|
| C1. The morning queue puts the issuers that need attention first | Yes |
| C2. The AI reads call tone, not just numbers | Yes |
| C3. Drafts are accurate and every claim is sourced | Yes |
| C4. Time from data landing to "draft ready" | Yes, from job and pipeline timestamps |
| Analyst hours saved per update | **No.** This stays an [ASSUMPTION] in USE_CASE.md §6. A synthetic demo can't measure human effort |

## 2. Baselines (simple methods to beat)

| Claim | Baseline |
|---|---|
| C1 ranking | **Calendar order:** issuers ranked by report time, earliest first (how analysts work today) |
| C2 tone | **Numbers only:** EPS beat means "positive", EPS miss means "negative", in line means "neutral". No transcript reading |
| C3 drafts | **Numbers-only template:** a fixed paragraph filled with actuals versus consensus, with no themes, quotes or risks. Used only to check that GenAI adds content (themes, quotes) without losing accuracy |

## 3. Held-out data

- **Tuning set:** prompts may be tuned **only** on the 2026Q2 transcripts and news (the quarter before the demo quarter).
- **Evaluation set:** the 15 issuers' **2026Q3** outputs, produced **once** with the frozen prompts and model. Prompt version and model name are recorded with every output.
- If prompts are changed after the first 2026Q3 evaluation, that's a new version. Both results are kept and the change is logged below.

## 4. Timing rule (no look-ahead)

Every method, baseline or AI, uses only what was known at **decision time: 07:00 the morning after the report date**. That means:
- consensus as of `as_of_date` (the weekday before the report);
- reported financials and the transcript for that report;
- news with `published_at` before decision time.

Nothing dated after decision time is used. The drafting prompt is built from these inputs only, and the input row IDs are stored with each draft so this can be checked.

## 5. Measures and pass marks

| # | Measure | Pass mark |
|---|---|---|
| M1 | Rank of ZDRV, ZFNW and ZPRV in the 2026-10-30 morning queue | All three in the top 3, **and** better than the calendar baseline's ranks |
| M2 | Tone flag for ZPRV (EPS beat, cautious call) | Flagged "cautious" or "negative". The baseline says "positive" |
| M3 | Tone flags for the 12 in-line issuers | At most 1 of 12 flagged "negative" |
| M4 | Numeric accuracy: every number in a draft compared with gold | 100% for the 3 planted drafts, at least 98% across all 15 |
| M5 | Sourcing: every claim sentence carries a source reference that resolves to a real row or transcript passage | 100% |
| M6 | MLflow judge: groundedness (and relevance) | Average groundedness at least 0.9, with no draft below 0.7 |
| M7 | Time from the last raw file landing to all Q3 drafts ready | Reported, with no pass mark (it's descriptive) |

## 6. What result means no claim

- **M1 fails:** no claim that the queue improves triage.
- **M2 fails:** no claim that the AI reads tone. The demo still works but says only "it summarizes".
- **M4 or M5 fails on any planted draft:** no "accurate, sourced draft" claim. Fix the prompt, version it, and rerun the evaluation, with the failure kept in `evidence/`.
- **M6 fails:** report the scores as they are, and claim no groundedness.
- **Hours saved:** never claimed as measured.

## 7. Where results go

- `evidence/eval_results.md`: the M1–M7 table, with the model, prompt version, run ID and date.
- Each evaluation run appends a new dated section. Earlier sections are never edited.

## Change log

- 2026-12-15: protocol written (D-030). No results yet.
- 2026-12-15, before the first 2026Q3 run (D-041): **M6 clarified.** The four approved judges are binary Guidelines judges (yes or no per draft). M6 therefore uses the `grounded` judge, with a pass mark of a pass rate of at least 0.9, and every failing draft is listed by name. "No draft below 0.7" doesn't apply to binary judges. Relevance is not measured by its own judge; `no_invented_data`, `actionable_next_step` and `hedged_inference` are reported alongside, with no pass mark. The original M6 text above is unchanged.
- 2026-12-15, before the first 2026Q3 run: prompts frozen as `v1` after tuning on 2026Q2 only (3 tuning runs, logged in BUILD_LOG.md). Generator `databricks-gpt-5-4`; judge `databricks-claude-opus-5-5`.
- 2026-12-15, after the first 2026Q3 run (eval-2026Q3-v1-668ac7d4) and before any v2 result (D-042): **M5 made stricter.** Manual review found a tone reason citing a non-existent fact key (`F.revenue`), which the M5 implementation didn't check. M5 now also requires every source ID written anywhere in draft or tone text to resolve to a real input. The v1 drafts are re-evaluated under the stricter M5 without regeneration, and the original v1 results stay in `eval_results`. Prompts are versioned `v2` for the iteration.
- 2026-12-16, after all results (audit): **§7 file name.** The results file named in §7, `evidence/eval_results.md`, is `evidence/05_ai_evaluation.md`, written by `tools/generate_evidence.py` (D-048). The table `research.eval_results` is unchanged. The §7 text above is unchanged.
