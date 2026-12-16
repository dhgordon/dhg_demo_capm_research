# Evidence 02 — Data quality and completeness

Generated 2026-12-16 01:01:22 UTC by tools/generate_evidence.py from the live workspace.

Proves the quality rules caught the planted problems. It shows every quarantined row with its rule and reason, the reconciliation of vendor control totals per feed and period (RECONCILED or BREAK), and the planted findings recounted from the tables against the answer key (00_answer_key.md).

## Quarantine (rows removed by DROP rules)

| feed | fiscal_period | business_key | rule_id | reason |
|---|---|---|---|---|
| news | 2026Q3 | N-000301 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000302 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000303 | R12 | tkr ZXQV is not in the coverage list |
| news | 2026Q3 | N-000304 | R12 | tkr ZXQV is not in the coverage list |
| fundamentals | 2026Q3 | ZMRF\|2026Q3 | R4 | duplicate of an earlier row with the same ticker and fiscal period |
| fundamentals | 2026Q3 | ZQND\|2026Q3 | R4 | duplicate of an earlier row with the same ticker and fiscal period |
| fundamentals | 2026Q2 | ZTSR\|2026Q2 | R5 | EPS_DIL is missing |

## Reconciliation status

| status | feed_periods |
|---|---|
| BREAK | 1 |
| RECONCILED | 31 |

| feed | period | control_count | landed_count | loaded_count | quarantined_count | control_amount | landed_amount | status | break_reason |
|---|---|---|---|---|---|---|---|---|---|
| fundamentals | 2026Q3 | 15 | 17 | 15 | 2 | 19261.90 | 19261.90 | BREAK | manifest says 15, landed 17 |
| estimates | 2024Q4 | 15 | 15 | 15 | 0 | 14.17 | 14.17 | RECONCILED |  |
| estimates | 2025Q1 | 15 | 15 | 15 | 0 | 14.36 | 14.36 | RECONCILED |  |
| estimates | 2025Q2 | 15 | 15 | 15 | 0 | 14.48 | 14.48 | RECONCILED |  |
| estimates | 2025Q3 | 15 | 15 | 15 | 0 | 14.76 | 14.76 | RECONCILED |  |
| estimates | 2025Q4 | 15 | 15 | 15 | 0 | 14.77 | 14.77 | RECONCILED |  |
| estimates | 2026Q1 | 15 | 15 | 15 | 0 | 15.20 | 15.20 | RECONCILED |  |
| estimates | 2026Q2 | 15 | 15 | 15 | 0 | 15.20 | 15.20 | RECONCILED |  |
| estimates | 2026Q3 | 15 | 15 | 15 | 0 | 15.33 | 15.33 | RECONCILED |  |
| fundamentals | 2024Q4 | 15 | 15 | 15 | 0 | 17643.30 | 17643.30 | RECONCILED |  |
| fundamentals | 2025Q1 | 15 | 15 | 15 | 0 | 17874.10 | 17874.10 | RECONCILED |  |
| fundamentals | 2025Q2 | 15 | 15 | 15 | 0 | 18101.30 | 18101.30 | RECONCILED |  |
| fundamentals | 2025Q3 | 15 | 15 | 15 | 0 | 18338.50 | 18338.50 | RECONCILED |  |
| fundamentals | 2025Q4 | 15 | 15 | 15 | 0 | 18579.90 | 18579.90 | RECONCILED |  |
| fundamentals | 2026Q1 | 15 | 15 | 15 | 0 | 18883.80 | 18883.80 | RECONCILED |  |
| fundamentals | 2026Q2 | 15 | 15 | 14 | 1 | 19037.00 | 19037.00 | RECONCILED |  |
| news | 2024Q4 | 31 | 31 | 31 | 0 |  |  | RECONCILED |  |
| news | 2025Q1 | 31 | 31 | 31 | 0 |  |  | RECONCILED |  |
| news | 2025Q2 | 41 | 41 | 41 | 0 |  |  | RECONCILED |  |
| news | 2025Q3 | 34 | 34 | 34 | 0 |  |  | RECONCILED |  |
| news | 2025Q4 | 43 | 43 | 43 | 0 |  |  | RECONCILED |  |
| news | 2026Q1 | 31 | 31 | 31 | 0 |  |  | RECONCILED |  |
| news | 2026Q2 | 31 | 31 | 31 | 0 |  |  | RECONCILED |  |
| news | 2026Q3 | 62 | 62 | 58 | 4 |  |  | RECONCILED |  |
| transcripts | 2024Q4 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2025Q1 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2025Q2 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2025Q3 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2025Q4 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2026Q1 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2026Q2 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |
| transcripts | 2026Q3 | 15 | 15 | 15 | 0 |  |  | RECONCILED |  |

## Planted findings recounted from the tables

| Finding | Expected (answer key) | Found | Match |
|---|---|---|---|
| f1_duplicates | 2 | 2 | ✅ |
| f2_manifest_breaks | 1 | 1 | ✅ |
| f3_missing_eps | 1 | 1 | ✅ |
| f4_unknown_ticker | 4 | 4 | ✅ |
| f5_trailing_spaces_trimmed | 6 | 6 | ✅ |
| f6_late_news_kept | 3 | 3 | ✅ |
| f7_thin_consensus | 3 | 3 | ✅ |
| f8_missing_guidance | 4 | 4 | ✅ |

## Completeness: issuer-quarters with no reported result

| ticker | missing_quarter |
|---|---|
| ZTSR | 2026Q2 |
