# Evidence 03 — Lakeflow pipeline run

- **Pipeline:** `research_pipeline` (bundle resource `resources/pipeline.yml`), serverless, publishing to `capm_research_copilot_catalog.research`. Pipeline ID `44730898-3659-4563-a15c-1d247cc101dd`.
- **SQL:** `src/pipeline/01_bronze.sql`, `02_silver.sql`, `03_reconciliation.sql`, `04_gold.sql`. Quality rules R1–R18 as chosen by the builder (D-037).
- **Date:** 2026-12-15. Queries run on the serverless SQL warehouse with `tools/run_sql.py`. Metrics are read from `event_log('<pipeline_id>')`.

## Updates

Three updates, all **COMPLETED**:
1. `e030191e`: the first run, on live periods 2024Q4–2026Q2.
2. `c5a4ea1d`: a rerun with no new files, as the idempotency check.
3. `d5c27f51`: a run after `generate_data mode=release` landed 2026Q3, the demo quarter.

| update_id | started | ended | duration_s | final_state |
|---|---|---|---|---|
| e030191e-35c2-4391-945a-5acd58d7eb52 | 2026-12-15T16:25:59.596Z | 2026-12-15T16:27:18.241Z | 78.6 | COMPLETED |
| c5a4ea1d-67fc-40bd-bbe6-52daf8b5a96d | 2026-12-15T16:28:23.002Z | 2026-12-15T16:29:35.292Z | 72.3 | COMPLETED |
| d5c27f51-05c1-4ec8-b66c-b00941eaec95 | 2026-12-15T16:34:53.006Z | 2026-12-15T16:36:54.879Z | 121.9 | COMPLETED |

## Rows per table

**After updates 1 and 2** (live periods only; identical counts after both, so the rerun added no rows):

| table_name | row_count |
|---|---|
| silver_fundamentals | 104 |
| silver_estimates | 105 |
| silver_transcripts | 105 |
| silver_news | 242 |
| bronze_coverage | 15 |
| bronze_fundamentals | 105 |
| bronze_estimates | 105 |
| bronze_transcripts | 105 |
| bronze_news | 242 |
| bronze_manifests | 28 |
| silver_coverage | 15 |
| quarantine_records | 1 |
| recon_manifest | 28 |
| gold_earnings_surprise | 104 |

**After update 3** (2026Q3 released):

| table_name | row_count |
|---|---|
| silver_fundamentals | 119 |
| silver_estimates | 120 |
| silver_transcripts | 120 |
| silver_news | 300 |
| bronze_coverage | 15 |
| bronze_fundamentals | 122 |
| bronze_estimates | 120 |
| bronze_transcripts | 120 |
| bronze_news | 304 |
| bronze_manifests | 32 |
| silver_coverage | 15 |
| quarantine_records | 7 |
| recon_manifest | 32 |
| gold_earnings_surprise | 119 |

Silver fundamentals has 119 rows: 122 landed, minus 2 duplicates (R4), minus 1 missing EPS (R5). Silver news has 300: 304 landed, minus 4 `ZXQV` (R12).

## Quarantine (every row a DROP rule removed, with the reason)

| feed | fiscal_period | business_key | rule_id | reason |
|---|---|---|---|---|
| news | 2026Q3 | N-000301 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000302 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000303 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000304 | R12 | tkr ZXQV is not in the coverage list |
| fundamentals | 2026Q3 | ZMRF|2026Q3 | R4 | duplicate of an earlier row with the same ticker and fiscal period |
| fundamentals | 2026Q3 | ZQND|2026Q3 | R4 | duplicate of an earlier row with the same ticker and fiscal period |
| fundamentals | 2026Q2 | ZTSR|2026Q2 | R5 | EPS_DIL is missing |

## Reconciliation: 2026Q3 rows, plus any BREAK

| feed | period | control_count | landed_count | loaded_count | quarantined_count | control_amount | landed_amount | status | break_reason |
|---|---|---|---|---|---|---|---|---|---|
| estimates | 2026Q3 | 15 | 15 | 15 | 0 | 15.33 | 15.33 | RECONCILED |  |
| fundamentals | 2026Q3 | 15 | 17 | 15 | 2 | 19261.90 | 19261.90 | BREAK | manifest says 15, landed 17 |
| news | 2026Q3 | 62 | 62 | 58 | 4 |  |  | RECONCILED |  |
| transcripts | 2026Q3 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |

| status | n |
|---|---|
| RECONCILED | 31 |
| BREAK | 1 |

The single BREAK is the planted F2: the vendor manifest says 15 records, but 17 landed because of the 2 duplicates (F1). The amount total still matches (19,261.9), because the duplicates are exact copies. R16 is warn-only, so the update completed with the break visible (D-024).

## Expectation pass and fail counts (event log, `flow_progress`)

**Update 3 (2026Q3 released):**

| update_id | dataset | expectation | passed | failed |
|---|---|---|---|---|
| d5c27f51 | bronze_estimates | r3_no_unexpected_columns | 15 | 0 |
| d5c27f51 | bronze_fundamentals | r3_no_unexpected_columns | 17 | 0 |
| d5c27f51 | bronze_news | r3_no_unexpected_columns | 62 | 0 |
| d5c27f51 | gold_earnings_surprise | r18_transcript_available | 119 | 0 |
| d5c27f51 | recon_manifest | r16_manifest_count_matches_landed | 31 | 1 |
| d5c27f51 | recon_manifest | r16b_manifest_amount_matches_landed | 32 | 0 |
| d5c27f51 | recon_manifest | r17_landed_equals_loaded_plus_quarantined | 32 | 0 |
| d5c27f51 | silver_coverage | r1_ticker_present_and_unique | 15 | 0 |
| d5c27f51 | silver_coverage | r2_known_sector_code | 15 | 0 |
| d5c27f51 | silver_estimates | r10_enough_estimates | 117 | 3 |
| d5c27f51 | silver_estimates | r11_estimates_present | 120 | 0 |
| d5c27f51 | silver_estimates | r9_symbol_in_coverage | 120 | 0 |
| d5c27f51 | silver_fundamentals | r4_no_duplicate_key | 120 | 2 |
| d5c27f51 | silver_fundamentals | r5_eps_present | 121 | 1 |
| d5c27f51 | silver_fundamentals | r6_ticker_in_coverage | 122 | 0 |
| d5c27f51 | silver_fundamentals | r7_valid_date_and_revenue | 122 | 0 |
| d5c27f51 | silver_fundamentals | r8_guidance_present | 118 | 4 |
| d5c27f51 | silver_news | r12_ticker_in_coverage | 300 | 4 |
| d5c27f51 | silver_news | r13_not_late | 301 | 3 |
| d5c27f51 | silver_news | r14_headline_and_body | 304 | 0 |
| d5c27f51 | silver_transcripts | r15_header_and_coverage | 120 | 0 |

**Update 1 (live periods only):**

| update_id | dataset | expectation | passed | failed |
|---|---|---|---|---|
| e030191e | bronze_coverage | r3_no_unexpected_columns | 15 | 0 |
| e030191e | bronze_estimates | r3_no_unexpected_columns | 105 | 0 |
| e030191e | bronze_fundamentals | r3_no_unexpected_columns | 105 | 0 |
| e030191e | bronze_news | r3_no_unexpected_columns | 242 | 0 |
| e030191e | gold_earnings_surprise | r18_transcript_available | 104 | 0 |
| e030191e | recon_manifest | r16_manifest_count_matches_landed | 28 | 0 |
| e030191e | recon_manifest | r16b_manifest_amount_matches_landed | 28 | 0 |
| e030191e | recon_manifest | r17_landed_equals_loaded_plus_quarantined | 28 | 0 |
| e030191e | silver_coverage | r1_ticker_present_and_unique | 15 | 0 |
| e030191e | silver_coverage | r2_known_sector_code | 15 | 0 |
| e030191e | silver_estimates | r10_enough_estimates | 102 | 3 |
| e030191e | silver_estimates | r11_estimates_present | 105 | 0 |
| e030191e | silver_estimates | r9_symbol_in_coverage | 105 | 0 |
| e030191e | silver_fundamentals | r4_no_duplicate_key | 105 | 0 |
| e030191e | silver_fundamentals | r5_eps_present | 104 | 1 |
| e030191e | silver_fundamentals | r6_ticker_in_coverage | 105 | 0 |
| e030191e | silver_fundamentals | r7_valid_date_and_revenue | 105 | 0 |
| e030191e | silver_fundamentals | r8_guidance_present | 101 | 4 |
| e030191e | silver_news | r12_ticker_in_coverage | 242 | 0 |
| e030191e | silver_news | r13_not_late | 242 | 0 |
| e030191e | silver_news | r14_headline_and_body | 242 | 0 |
| e030191e | silver_transcripts | r15_header_and_coverage | 105 | 0 |

**Update 2 (rerun, no new files):** silver, reconciliation and gold were recomputed with the same counts as update 1. The bronze streaming tables processed 0 new rows, so they report no bronze expectation rows.

## Conforming and warn-only findings kept in silver

| padded_symbols_trimmed | thin_consensus |
|---|---|
| 6 | 3 |

| late_news_kept |
|---|
| 3 |

| missing_guidance_kept |
|---|
| 4 |

## Gold: 2026Q3 morning-queue preview (top 6 by rule score)

| ticker | eps_surprise_pct | revenue_surprise_pct | guidance_gap_pct | gross_margin_change_bps | provision_change_pct | inventory_yoy_pct | rule_score | score_reasons |
|---|---|---|---|---|---|---|---|---|
| ZDRV | -12.7 | -4.2 | -8.0 | -310 |  |  | 29.9 | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q |
| ZFNW | -16.4 | -0.9 | 0.7 |  | 161.1 |  | 28.0 | EPS miss 16.4%; credit provisions +161.1% q/q |
| ZPRV | 10.0 | 0.5 | -1.0 | 10 |  | 22.0 | 16.5 | EPS beat 10.0%; inventory +22.0% y/y |
| ZVRN | 1.8 | 1.1 | 1.0 | 10 |  |  | 3.9 |  |
| ZDRS | -1.0 | 1.2 | -1.4 |  | -9.7 |  | 3.6 |  |
| ZCRW | 0.7 | -1.4 | -1.3 |  | 9.8 |  | 3.4 |  |

The three planted issuers (S1 ZDRV, S2 ZFNW, S3 ZPRV) rank 1–3. The next issuer scores 3.9.

## Against the answer key (evidence/00_answer_key.md)

| ID | Expected | Found in the pipeline | Match |
|---|---|---|---|
| F1 duplicates | 2 | R4 failed 2; 2 rows in quarantine | ✅ |
| F2 manifest mismatch | 1 | 1 BREAK (fundamentals 2026Q3: 15 vs 17); R16 failed 1 | ✅ |
| F3 missing EPS | 1 | R5 failed 1 (ZTSR 2026Q2); 1 row in quarantine | ✅ |
| F4 unknown ticker | 4 | R12 failed 4 (`ZXQV`); 4 rows in quarantine | ✅ |
| F5 trailing spaces | 6 | 6 symbols trimmed (`_symbol_was_padded`), all joined; R9 failed 0 | ✅ |
| F6 late news | 3 | R13 failed 3 (warn); 3 rows kept with `is_late` | ✅ |
| F7 thin consensus | 3 | R10 failed 3 (warn) | ✅ |
| F8 missing guidance | 4 | R8 failed 4 (warn); 4 nulls kept | ✅ |
| S1–S3 | Ranks 1–3 in 2026Q3 | ZDRV 29.9, ZFNW 28.0, ZPRV 16.5 | ✅ |

**Demo reset (not run yet):** 2026Q3 is now released, so the bronze streaming tables hold its rows. Before the live demo: run `generate_data mode=generate` to put 2026Q3 back in `_holdback`, then a pipeline **full refresh**, which needs the builder's approval at that time.
