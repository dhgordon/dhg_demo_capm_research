# Synthetic Data Spec

> Status: approved (D-011, D-012). All data is synthetic. Every issuer is fictional and labeled "(synthetic)". The names are checked in evidence/name_check.md.

## 1. Scope

- **Research firm:** Hollinvarre Capital Research (synthetic)
- **Coverage universe:** 15 issuers in 3 sectors of 5 (D-009, D-010)
- **History:** 8 quarters, Q4 2024 through Q3 2026 (2024Q4–2026Q3), in calendar quarters
- **Quarter the demo opens on:** Q3 2026, which has just been reported
- **Report dates (D-021):** weekdays only. Dravmont (ZDRV), Fenwarrow (ZFNW) and Pruvelle (ZPRV) all report Q3 2026 on the evening of Thursday 2026-10-29, so the demo morning is Friday 2026-10-30. The other Q3 reports fall on weekdays between 2026-10-20 and 2026-11-10. Each consensus snapshot is dated the previous weekday.

| Sector | Issuer (synthetic) | Ticker |
|---|---|---|
| Semiconductors | Dravmont Semiconductor | ZDRV |
| Semiconductors | Quendrill Microdevices | ZQND |
| Semiconductors | Varnoch Silicon | ZVRN |
| Semiconductors | Tessaroy Systems | ZTSR |
| Semiconductors | Orrisbay Photonics | ZORB |
| Regional banks | Carrowmede Bancorp | ZCRW |
| Regional banks | Ostrewick Financial | ZOSW |
| Regional banks | Fenwarrow Bank | ZFNW |
| Regional banks | Drossmere Bancshares | ZDRS |
| Regional banks | Brinnoway Savings | ZBRN |
| Specialty retail | Marlowfen Outfitters | ZMRF |
| Specialty retail | Tibbercraft Home | ZTBC |
| Specialty retail | Pruvelle Beauty | ZPRV |
| Specialty retail | Yarrowcleft Outdoor | ZYRW |
| Specialty retail | Quorlane Apparel | ZQRL |

## 2. Planted story signals (Q3 2026)

| # | Issuer | Signal | Exact values |
|---|---|---|---|
| S1 | Dravmont Semiconductor (ZDRV) | EPS miss and guidance cut | EPS $0.62 vs consensus $0.71 (−12.7%). Revenue $1.84B vs $1.92B (−4.2%). Gross margin down 310 bps from Q2 2026. Next-quarter revenue guidance 8% below consensus. The call transcript discusses an inventory correction. |
| S2 | Fenwarrow Bank (ZFNW) | Jump in credit losses | Provision for credit losses $18M (Q2) → $47M (Q3). Net charge-off ratio 0.31% → 0.78%. EPS $1.12 vs consensus $1.34 (−16.4%). The call transcript mentions commercial-real-estate office exposure. |
| S3 | Pruvelle Beauty (ZPRV) | Beat with a cautious call | EPS $0.88 vs consensus $0.80 (+10.0%). Revenue in line with consensus (within ±1%). The call reports slowing comparable sales into the holidays, inventory up 22% from a year earlier, and flat guidance. |

**Everything else:** the other 12 issuers report Q3 2026 EPS and revenue within ±3% of consensus, with neutral-to-positive call tone. No other issuer may cross the thresholds that make S1–S3 stand out.

## 3. Planted data-quality findings (D-036)

Eight findings, F1–F8: duplicates, a manifest mismatch, missing EPS, an unknown ticker, trailing spaces, late records, thin consensus and missing guidance. The counts, locations, how to recognize each one, and the expected pipeline action are in **evidence/00_answer_key.md**, which is the single source of truth. Whether a finding is dropped, quarantined or warned on was decided in D-024.

## 4. Acceptance checks (run after generating the data)

These checks must pass, and their output is committed as text evidence:

1. 15 issuers, each with 8 quarters of financials and consensus data.
2. S1–S3 values match section 2 exactly.
3. All other issuers are within ±3% of consensus for Q3 2026.
4. The planted findings F1–F8 match evidence/00_answer_key.md, recomputed from the files by tools/verify_landing.py.
5. No real company names, tickers or people's names appear anywhere in the data.
6. Every report date is a weekday, and ZDRV, ZFNW and ZPRV report Q3 2026 on 2026-10-29 (D-021).

## 5. Source files and schemas — revised (D-034 K3, D-035), replacing the D-016 schemas

The volume `raw_landing` has one folder per feed and one subfolder per fiscal quarter (`period=YYYYQn`). 2026Q3 is held back in `_holdback/` with the same paths and is released live (`generate_data` job, mode=release). A control-total manifest per feed and period is written last.

| Folder | Source system (invented) | Format | Columns (in that system's style) |
|---|---|---|---|
| `coverage/coverage.csv` | Internal research management | CSV, not periodic | `IssuerTicker, IssuerName, SectorCode (SEMI/RBNK/SRTL), CoverageStart, IsSynthetic (Y)` |
| `fundamentals/period=Q/fundamentals_Q.csv` | Fundamentals vendor | CSV | `TICKER, FISCAL_PERIOD, RPT_DT (YYYYMMDD), REV_USD_MM, EPS_DIL, GM_PCT, PCL_USD_MM, NCO_RATIO_PCT, COMP_SALES_PCT, INV_YOY_PCT, GUIDE_NQ_REV_USD_MM` |
| `estimates/period=Q/estimates_Q.csv` | Estimates vendor | CSV | `symbol, period_id, eps_mean, rev_mean_musd, nq_rev_mean_musd, num_est, snapshot_date (ISO)` |
| `transcripts/period=Q/<TICKER>_Q.txt` | Transcript provider | Text | Header `TICKER / ISSUER / QUARTER / CALL_DATE / TYPE (full or summary)`, then `== PREPARED REMARKS ==` and `== Q&A ==`, or `== SUMMARY ==` |
| `news/period=Q/news_Q.jsonl` | News feed | JSON Lines | `id, tkr, ts (ISO), hl, body, src` |
| `_manifests/period=Q/<feed>_manifest.json` | Each feed | JSON | `feed, period, file, record_count`, plus `sum_REV_USD_MM` or `sum_eps_mean`; transcripts have `file_count` |

Conforming needed in silver:
- the ticker is called `TICKER`, `symbol` and `tkr` in different feeds, and `symbol` needs trimming (F5);
- dates come as `YYYYMMDD` or ISO;
- sector codes map to sector names.

Rules carried over: money in USD millions, percentages as numbers, no people's names (transcript speakers by role only), and sector-specific columns empty for other sectors.
