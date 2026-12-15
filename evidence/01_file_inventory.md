# Evidence 01 — File inventory and samples (raw_landing volume)

- **Generated:** 2026-12-15 by job `generate_data` (mode=generate). The volume is `capm_research_copilot_catalog.research.raw_landing` (D-034 K1).
- **Live periods:** 2024Q4–2026Q2. **Held back:** 2026Q3, under `_holdback/`, released live with mode=release (D-035).

## databricks fs ls (top level)
```
_cache
_holdback
_manifests
coverage
estimates
fundamentals
news
transcripts
```

## Files and sizes per folder (databricks fs ls -l)

| Folder | Files | Bytes |
|---|---|---|
| coverage | 1 | 704 |
| fundamentals/period=2024Q4 | 1 | 906 |
| fundamentals/period=2025Q1 | 1 | 906 |
| fundamentals/period=2025Q2 | 1 | 905 |
| fundamentals/period=2025Q3 | 1 | 906 |
| fundamentals/period=2025Q4 | 1 | 913 |
| fundamentals/period=2026Q1 | 1 | 915 |
| fundamentals/period=2026Q2 | 1 | 906 |
| estimates/period=2024Q4 | 1 | 751 |
| estimates/period=2025Q1 | 1 | 750 |
| estimates/period=2025Q2 | 1 | 752 |
| estimates/period=2025Q3 | 1 | 752 |
| estimates/period=2025Q4 | 1 | 753 |
| estimates/period=2026Q1 | 1 | 751 |
| estimates/period=2026Q2 | 1 | 753 |
| transcripts/period=2024Q4 | 15 | 13694 |
| transcripts/period=2025Q1 | 15 | 13760 |
| transcripts/period=2025Q2 | 15 | 13679 |
| transcripts/period=2025Q3 | 15 | 13662 |
| transcripts/period=2025Q4 | 15 | 13437 |
| transcripts/period=2026Q1 | 15 | 13608 |
| transcripts/period=2026Q2 | 15 | 121232 |
| news/period=2024Q4 | 1 | 15280 |
| news/period=2025Q1 | 1 | 14815 |
| news/period=2025Q2 | 1 | 19404 |
| news/period=2025Q3 | 1 | 15851 |
| news/period=2025Q4 | 1 | 19763 |
| news/period=2026Q1 | 1 | 14203 |
| news/period=2026Q2 | 1 | 14596 |
| _manifests/period=2024Q4 | 4 | 388 |
| _manifests/period=2025Q1 | 4 | 388 |
| _manifests/period=2025Q2 | 4 | 388 |
| _manifests/period=2025Q3 | 4 | 388 |
| _manifests/period=2025Q4 | 4 | 388 |
| _manifests/period=2026Q1 | 4 | 387 |
| _manifests/period=2026Q2 | 4 | 387 |
| _holdback/fundamentals/period=2026Q3 | 1 | 1020 |
| _holdback/estimates/period=2026Q3 | 1 | 757 |
| _holdback/transcripts/period=2026Q3 | 15 | 122498 |
| _holdback/news/period=2026Q3 | 1 | 29292 |
| _holdback/_manifests/period=2026Q3 | 4 | 388 |

`_cache/` holds the model-written text used to build the transcripts and news. The pipeline doesn't read it.

## Sample of each file (first lines)

### coverage/coverage.csv
```
IssuerTicker,IssuerName,SectorCode,CoverageStart,IsSynthetic
ZDRV,Dravmont Semiconductor,SEMI,2019-09-01,Y
ZQND,Quendrill Microdevices,SEMI,2020-12-01,Y
ZVRN,Varnoch Silicon,SEMI,2021-11-01,Y
```

### fundamentals/period=2026Q2/fundamentals_2026Q2.csv
```
TICKER,FISCAL_PERIOD,RPT_DT,REV_USD_MM,EPS_DIL,GM_PCT,PCL_USD_MM,NCO_RATIO_PCT,COMP_SALES_PCT,INV_YOY_PCT,GUIDE_NQ_REV_USD_MM
ZDRV,2026Q2,20260729,1950.0,0.76,52.4,,,,,1967.1
ZQND,2026Q2,20260722,1822.5,1.33,48.6,,,,,1821.2
ZVRN,2026Q2,20260730,1045.8,0.57,56.5,,,,,1059.8
ZTSR,2026Q2,20260803,1125.0,,56.1,,,,,1119.9
```

### estimates/period=2026Q2/estimates_2026Q2.csv (F5: the trailing space in `ZBRN ` is shown as ␠ so it's visible; the file has a plain space)
```
symbol,period_id,eps_mean,rev_mean_musd,nq_rev_mean_musd,num_est,snapshot_date
ZDRV,2026Q2,0.77,1928.0,1971.0,9,2026-07-28
ZQND,2026Q2,1.35,1831.6,1835.7,15,2026-07-21
ZBRN␠,2026Q2,1.09,432.5,430.1,17,2026-08-06
```

### transcripts/period=2026Q2/ZDRV_2026Q2.txt (first 12 lines)
```
TICKER: ZDRV
ISSUER: Dravmont Semiconductor (synthetic)
QUARTER: 2026Q2
CALL_DATE: 2026-07-29
TYPE: full

== PREPARED REMARKS ==

Chief Executive Officer: Good afternoon, and thank you for joining Dravmont Semiconductor's second quarter 2026 earnings call. I'll start with the highlights and our strategic priorities. Then our Chief Financial Officer

Chief Executive Officer: The second quarter played out largely as we expected. Revenue was $1,950.0 million, a bit above where the market had expected us to land. Diluted earnings per share were $0.76, essentially in lin

```

### news/period=2026Q2/news_2026Q2.jsonl (first 2 rows)
```
{"id": "N-000256", "tkr": "ZPRV", "ts": "2026-07-20T23:20:00", "hl": "Pruvelle Beauty upgrades distribution network to speed online orders", "body": "Pruvelle Beauty said it is adding automation at its fulfillment centers to shorten delivery times for online orders. The chief operating officer said the investment should also improve store replenishment. The company guided next-quarter revenue to $
{"id": "N-000255", "tkr": "ZPRV", "ts": "2026-07-20T23:53:00", "hl": "Pruvelle Beauty comparable sales jump 4.1% on strong launches", "body": "Pruvelle Beauty said comparable sales grew 4.1% in the second quarter, its strongest showing in some time. Revenue of $2,221.3 million beat the $2,196.5 million consensus, and diluted earnings of $0.83 per share topped the $0.82 estimate. Gross margin eased
```

### _manifests/period=2026Q2/fundamentals_manifest.json
```
{"feed": "fundamentals", "period": "2026Q2", "file": "fundamentals_2026Q2.csv", "record_count": 15, "sum_REV_USD_MM": 19037.0}
```

### _holdback/_manifests/period=2026Q3/fundamentals_manifest.json (F2: says 15, the file has 17)
```
{"feed": "fundamentals", "period": "2026Q3", "file": "fundamentals_2026Q3.csv", "record_count": 15, "sum_REV_USD_MM": 19261.9}
```

## Planted counts recomputed from the files (tools/verify_landing.py)
```json
{
 "findings_found": {
  "F1_duplicate_rows": 2,
  "F3_missing_eps": 1,
  "F4_unknown_ticker_news": 4,
  "F5_trailing_space_symbols": 6,
  "F6_late_news": 3,
  "F7_thin_consensus": 3,
  "F8_missing_guidance": 4,
  "F2_manifest_mismatches": 1
 },
 "findings_expected": {
  "F1_duplicate_rows": 2,
  "F2_manifest_mismatches": 1,
  "F3_missing_eps": 1,
  "F4_unknown_ticker_news": 4,
  "F5_trailing_space_symbols": 6,
  "F6_late_news": 3,
  "F7_thin_consensus": 3,
  "F8_missing_guidance": 4
 },
 "manifest_mismatches": [
  {
   "feed": "fundamentals",
   "period": "2026Q3",
   "manifest": 15,
   "file": 17
  }
 ],
 "signals_found": {
  "S1_ZDRV": {
   "EPS_DIL": 0.62,
   "eps_mean": 0.71,
   "REV_USD_MM": 1840.0,
   "rev_mean_musd": 1920.0,
   "GM_change_bps": -310,
   "guide_vs_consensus_pct": -8.0
  },
  "S2_ZFNW": {
   "PCL_prior": 18.0,
   "PCL": 47.0,
   "NCO_prior": 0.31,
   "NCO": 0.78,
   "EPS_DIL": 1.12,
   "eps_mean": 1.34
  },
  "S3_ZPRV": {
   "EPS_DIL": 0.88,
   "eps_mean": 0.8,
   "INV_YOY_PCT": 22.0,
   "rev_within_1pct": true
  }
 },
 "signals_match": true,
 "joins": {
  "fundamentals_tickers_in_coverage": true,
  "estimates_symbols_in_coverage_after_trim": true,
  "every_fundamentals_row_has_estimate": true,
  "weekend_report_dates": 0,
  "report_date_span": [
   "20250120",
   "20261109"
  ]
 },
 "counts": {
  "coverage_rows": 15,
  "fundamentals_rows": 122,
  "estimates_rows": 120,
  "transcript_files": 120,
  "news_rows": 304,
  "manifests": 32,
  "periods_live": [
   "2024Q4",
   "2025Q1",
   "2025Q2",
   "2025Q3",
   "2025Q4",
   "2026Q1",
   "2026Q2"
  ],
  "periods_holdback": [
   "2026Q3"
  ]
 },
 "answer_key_match": true
}
```
