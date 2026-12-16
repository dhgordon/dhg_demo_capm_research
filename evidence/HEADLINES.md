# Headline figures

Generated 2026-12-16 01:44:39 UTC by tools/generate_evidence.py from the live workspace.

The six headline figures chosen by the builder (D-049), computed from the live workspace so the README, the deck and the role-play use exactly these values. Each figure gives its wording, what it is a share of, when it was measured, whether it is measured, simulated or not yet verified, and its evidence file.

| # | Wording (use exactly) | Value | Share of / basis | When measured | Status | Evidence |
|---|---|---|---|---|---|---|
| H1 Coverage | Every issuer that reported overnight had a sourced draft by morning: 15 of 15. | 15 of 15 (100%) | 2026Q3 reporting issuers in the 15-issuer demo slice | drafts generated 2026-12-15T19:28:40.042Z | Measured on synthetic data | 04_ai_output.md, 09_orchestration.md |
| H2 Time | From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s. | 10 min 12 s | One file-arrival run of the whole job (run 136880250426137). Excludes model time, because the drafts were reused; generating the 15 drafts took 75.5 s of task time in the v2 run | 2026-12-15 23:23 UTC | Measured on synthetic data, with the stated exclusion | 09_orchestration.md, 05_ai_evaluation.md |
| H3 Quality | Every planted data problem was caught: 8 of 8; 31 of 32 feed-periods reconciled, with the 1 expected break. | 8 of 8 findings; 31 of 32 reconciled | The planted findings F1–F8 in 00_answer_key.md, and the vendor manifests per feed and period | 2026-12-16 01:44:39 UTC | Measured on synthetic data (the findings were planted) | 02_data_quality.md, 00_answer_key.md |
| H4 AI triage | The issuers that need attention rank first: the top 3 of the morning queue are the 3 planted issuers (ZDRV, ZFNW, ZPRV); calendar order ranks them 4, 5, 6. | top 3 = ZDRV, ZFNW, ZPRV | 15 reporting issuers, 2026Q3; baseline = calendar order. The explainable score alone produces this ranking; the AI tone flag does not change the top 3 | evaluated 2026-12-15T19:30:32.811Z | Measured on synthetic data | 03_business_results.md, 05_ai_evaluation.md |
| H5 Genie | Genie answers coverage questions correctly: 15 of 15 benchmark questions match the ground truth. | 15 of 15 | 15 benchmark questions; ground truth and Genie both run live, asked as persona P1 | 2026-12-16 01:08:32 UTC | Measured on synthetic data | 08_genie.md |
| H6 Money | About $2.4M a year of analyst capacity freed (an assumption, not yet verified). | $2.4M a year | 1,600 updates a year × 10 hours saved each × $150 blended loaded cost an hour (USE_CASE.md §6) | not measured | Not yet verified: [ASSUMPTION] in the value case; not measurable in a synthetic demo (EVAL_PROTOCOL.md §1) | USE_CASE.md |

**Rule:** the README, the deck and the role-play quote these values and this wording. If any value changes, regenerate this file and update them together.
