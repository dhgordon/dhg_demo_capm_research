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

## 3. Planted data-quality problems (in the raw files)

| # | Problem | Where | Expected pipeline outcome |
|---|---|---|---|
| Q1 | Exact duplicate rows | The Q3 2026 financials rows for 2 issuers are each delivered twice | One copy kept, and the number of duplicates removed is reported |
| Q2 | Missing EPS value | Tessaroy Systems (ZTSR), Q2 2026 | Row flagged and kept out of the clean tables |
| Q3 | Ticker not in the coverage list | 4 news rows tagged `ZXQV` (checked: not in use on any US exchange) | Rows set aside for review |

Whether flagged rows are dropped, set aside for review, or stop the pipeline is a separate data-quality decision, made when the pipeline is built.

## 4. Acceptance checks (run after generating the data)

These checks must pass, and their output is committed as text evidence:

1. 15 issuers, each with 8 quarters of financials and consensus data.
2. S1–S3 values match section 2 exactly.
3. All other issuers are within ±3% of consensus for Q3 2026.
4. Q1: exactly 2 duplicated Q3 2026 rows. Q2: exactly 1 missing EPS value (ZTSR, Q2 2026). Q3: exactly 4 news rows with ticker `ZXQV`.
5. No real company names, tickers or people's names appear anywhere in the data.
6. Every report date is a weekday, and ZDRV, ZFNW and ZPRV report Q3 2026 on 2026-10-29 (D-021).

## 5. Dataset schemas — approved (D-016)

General rules:
- Money is in millions of US dollars (`_musd`). Percentages are numbers (12.5 means 12.5%).
- Quarters use the form `2026Q3`. Dates are ISO 8601.
- No people's names anywhere. Transcript speakers are identified by role only (for example "Chief Executive Officer", "Analyst").
- Sector-specific columns are empty for issuers in other sectors.

### issuers/issuers.csv — 15 rows

| Column | Type | Notes |
|---|---|---|
| ticker | string | Z ticker from §1 (key) |
| issuer_name | string | For example "Dravmont Semiconductor" |
| sector | string | `Semiconductors`, `Regional banks` or `Specialty retail` |
| is_synthetic | boolean | Always `true`. The app shows "(synthetic)" |
| coverage_start_date | date | When the research firm began covering the issuer |

### financials/financials.csv — 120 rows plus 2 planted duplicates

| Column | Type | Notes |
|---|---|---|
| ticker | string | |
| fiscal_quarter | string | `2024Q4` … `2026Q3` |
| report_date | date | Q3 2026 reports fall between 2026-10-20 and 2026-11-10 |
| revenue_musd | decimal | |
| eps_diluted | decimal | Planted Q2: empty for ZTSR in 2026Q2 |
| gross_margin_pct | decimal | Semis and retail only |
| provision_credit_losses_musd | decimal | Banks only |
| net_charge_off_ratio_pct | decimal | Banks only |
| comparable_sales_growth_pct | decimal | Retail only |
| inventory_yoy_pct | decimal | Retail only |
| next_q_revenue_guidance_musd | decimal | The company's guidance for the next quarter |

### consensus/consensus.csv — 120 rows

| Column | Type | Notes |
|---|---|---|
| ticker | string | |
| fiscal_quarter | string | |
| consensus_eps | decimal | |
| consensus_revenue_musd | decimal | |
| consensus_next_q_revenue_musd | decimal | Compared with company guidance (S1) |
| estimate_count | integer | Number of contributing estimates (synthetic) |
| as_of_date | date | The day before report_date |

### transcripts/{ticker}_{fiscal_quarter}.txt — 120 files: 30 full and 90 summaries

- **Full transcripts** (`TYPE: full`): the latest 2 quarters (2026Q2, 2026Q3) for all 15 issuers. Fixed header, then prepared remarks and Q&A.
- **Summaries** (`TYPE: summary`): the 6 older quarters (2024Q4–2026Q1). Fixed header, then one `== SUMMARY ==` section of 1–2 paragraphs.

Full transcript layout:

```
TICKER: ZDRV
ISSUER: Dravmont Semiconductor (synthetic)
QUARTER: 2026Q3
CALL_DATE: 2026-10-28
TYPE: full

== PREPARED REMARKS ==
Chief Executive Officer: ...
Chief Financial Officer: ...

== Q&A ==
Analyst: ...
Chief Financial Officer: ...
```

### news/news.jsonl — about 300 items plus 4 planted `ZXQV` items

One JSON object per line:

| Field | Type | Notes |
|---|---|---|
| news_id | string | For example `N-000123` |
| ticker | string | Planted Q3: 4 items tagged `ZXQV` |
| published_at | timestamp | Within the 8-quarter window |
| headline | string | |
| body | string | 2–4 sentences |
| source | string | Always "Synthetic Newswire" |
