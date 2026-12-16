# Evidence 00 — Answer key: planted findings

- **Written:** 2026-12-15 (D-036). Every planted item is selected by a fixed list in `src/data/generate.py` (constants `F1_`–`F8_`, `PLANTED_*`) or by the fixed seed 20261215, so counts are the same on every run.
- **Verification:** `tools/verify_landing.py` recomputes every count below **from the exported files** and compares it with this key. Result at design time: **all match**. That output was in `evidence/01_file_inventory.md`, which the evidence generator replaced (D-048); it remains in git history (commit dc661c7). The final run recounts the same findings from the tables in [evidence/02](02_data_quality.md).
- **Volume:** `capm_research_copilot_catalog.research.raw_landing`. Periods 2024Q4–2026Q2 are live; 2026Q3 is held back in `_holdback/` until released.

## Data-quality findings the pipeline must catch

| ID | Finding | Count | Where | How to recognize it | Expected pipeline action (D-024) |
|---|---|---|---|---|---|
| F1 | Exact duplicate rows | **2** | `fundamentals` 2026Q3: ZQND and ZMRF rows delivered twice | Same `TICKER` + `FISCAL_PERIOD` appears twice, with identical values | Keep one copy and count the duplicates removed |
| F2 | Manifest control-total mismatch | **1** | `_manifests/period=2026Q3/fundamentals_manifest.json` | `record_count` = 15, but the data file has 17 rows (because of F1) | Warn, and report it in the run summary |
| F3 | Missing EPS | **1** | `fundamentals` 2026Q2, ZTSR | `EPS_DIL` empty | Quarantine (keep out of silver) |
| F4 | Unknown ticker | **4** | `news` 2026Q3, `tkr` = `ZXQV` | `tkr` not in `coverage.IssuerTicker` | Quarantine |
| F5 | Trailing spaces in codes | **6** | `estimates`: ZORB 2025Q2, ZQRL 2025Q4, ZCRW 2026Q1, ZBRN 2026Q2, ZVRN 2026Q3, ZTBC 2026Q3 | `symbol` ≠ `trim(symbol)`. The row doesn't join until trimmed | Trim in silver (normal messiness, not quarantined) |
| F6 | Late records | **3** | `news` 2026Q3 folder: one 2026Q2 item each for ZOSW, ZYRW, ZDRS | `ts` on or before the end of the folder's quarter (before 2026-10-01 for 2026Q3) | Keep, tagged late (warn) |
| F7 | Thin consensus | **3** | `estimates`: ZQND 2025Q1, ZOSW 2025Q3 (`num_est` = 3), ZYRW 2026Q2 (`num_est` = 4) | `num_est` < 5 | Warn |
| F8 | Missing optional field | **4** | `fundamentals`: ZVRN 2024Q4, ZCRW 2025Q1, ZTBC 2025Q2, ZORB 2025Q3 | `GUIDE_NQ_REV_USD_MM` empty | Keep, as null |

## Story signals the AI must surface (2026Q3, all reported the evening of 2026-10-29)

| ID | Issuer | Signal | Exact values in the files |
|---|---|---|---|
| S1 | Dravmont Semiconductor (ZDRV) | EPS miss and guidance cut | `EPS_DIL` 0.62 vs `eps_mean` 0.71. `REV_USD_MM` 1840.0 vs `rev_mean_musd` 1920.0. `GM_PCT` 52.4 → 49.3 (−310 bps). `GUIDE_NQ_REV_USD_MM` 1748.0 vs `nq_rev_mean_musd` 1900.0 (−8.0%). The transcript says "inventory correction" |
| S2 | Fenwarrow Bank (ZFNW) | Jump in credit losses | `PCL_USD_MM` 18.0 → 47.0. `NCO_RATIO_PCT` 0.31 → 0.78. `EPS_DIL` 1.12 vs `eps_mean` 1.34. The transcript says "commercial real estate" and "office" |
| S3 | Pruvelle Beauty (ZPRV) | Beat with a cautious call | `EPS_DIL` 0.88 vs `eps_mean` 0.80. Revenue within 1% of consensus. `INV_YOY_PCT` 22.0. `COMP_SALES_PCT` 4.1 → 1.2. The transcript says "comparable sales", "22%" and "flat" |

The other 12 issuers report 2026Q3 EPS, revenue and guidance within ±3% of consensus.

## Expected totals across all files (live plus held back)

| Item | Count |
|---|---|
| Coverage rows | 15 |
| Fundamentals rows | 122 (120 issuer-quarters plus 2 duplicates) |
| Estimates rows | 120 |
| Transcript files | 120 (30 full for 2026Q2–Q3, 90 summaries) |
| News rows | 304 (300 plus 4 `ZXQV`) |
| Manifests | 32 (4 feeds × 8 periods) |
| Report dates | Weekdays only, from 2025-01-20 to 2026-11-09 |
