# Evidence 01 — Lakeflow pipeline run and expectation metrics

Generated 2026-12-16 01:01:22 UTC by tools/generate_evidence.py from the live workspace.

Proves the serverless Lakeflow pipeline ran to COMPLETED on the final data. It shows the rows in every table, and the pass and fail counts of each data-quality rule, read from the pipeline event log.

## Recent pipeline updates

| update_id | state | created | full refresh |
|---|---|---|---|
| d493c162-9447-4a87-8222-427a26534571 | COMPLETED | 2026-12-15 23:23 UTC | False |
| 797815aa-9063-4065-b1bd-7cc2f442ba5c | COMPLETED | 2026-12-15 23:08 UTC | False |
| b7538a13-89f2-44a2-9586-da8336ea37d6 | COMPLETED | 2026-12-15 22:56 UTC | False |
| 62f92dd7-7bc5-4644-b5a5-9aaee83cf425 | COMPLETED | 2026-12-15 22:44 UTC | False |
| 24a53b0e-dfc6-41c2-8029-799cc6eb4259 | COMPLETED | 2026-12-15 22:42 UTC | True |
| 0d872bc0-4d98-430d-9b07-c64f6f80f65b | COMPLETED | 2026-12-15 17:42 UTC | False |

## Rows per table

| table_name | row_count |
|---|---|
| silver_fundamentals | 119 |
| silver_estimates | 120 |
| silver_transcripts | 120 |
| silver_news | 300 |
| gold_coverage_results | 119 |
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

## Expectation metrics for the latest update `d493c162-9447-4a87-8222-427a26534571`

| dataset | rule | passed | failed |
|---|---|---|---|
| bronze_estimates | r3_no_unexpected_columns | 15 | 0 |
| bronze_fundamentals | r3_no_unexpected_columns | 17 | 0 |
| bronze_news | r3_no_unexpected_columns | 62 | 0 |
| gold_earnings_surprise | r18_transcript_available | 119 | 0 |
| recon_manifest | r16_manifest_count_matches_landed | 31 | 1 |
| recon_manifest | r16b_manifest_amount_matches_landed | 32 | 0 |
| recon_manifest | r17_landed_equals_loaded_plus_quarantined | 32 | 0 |
| silver_coverage | r1_ticker_present_and_unique | 15 | 0 |
| silver_coverage | r2_known_sector_code | 15 | 0 |
| silver_estimates | r10_enough_estimates | 117 | 3 |
| silver_estimates | r11_estimates_present | 120 | 0 |
| silver_estimates | r9_symbol_in_coverage | 120 | 0 |
| silver_fundamentals | r4_no_duplicate_key | 120 | 2 |
| silver_fundamentals | r5_eps_present | 121 | 1 |
| silver_fundamentals | r6_ticker_in_coverage | 122 | 0 |
| silver_fundamentals | r7_valid_date_and_revenue | 122 | 0 |
| silver_fundamentals | r8_guidance_present | 118 | 4 |
| silver_news | r12_ticker_in_coverage | 300 | 4 |
| silver_news | r13_not_late | 301 | 3 |
| silver_news | r14_headline_and_body | 304 | 0 |
| silver_transcripts | r15_header_and_coverage | 120 | 0 |

Bronze streaming tables process only new files in an update, so their rule counts cover just the newest drop.
