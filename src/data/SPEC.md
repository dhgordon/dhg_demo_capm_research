# Synthetic Data Spec

> Status: approved (D-011, D-012). All data is synthetic. Every issuer is fictional and labeled "(synthetic)". The names are checked in evidence/name_check.md.

## 1. Scope

- **Research firm:** Hollinvarre Capital Research (synthetic)
- **Coverage universe:** 15 issuers in 3 sectors of 5 (D-009, D-010)
- **History:** 8 quarters, Q4 2025 through Q3 2026, in calendar quarters
- **Quarter the demo opens on:** Q3 2026, which has just been reported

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

## 5. Datasets — TO BE DESIGNED

The file list, columns and formats (financials, consensus, prices, transcripts, news) are designed in BUILD_PLAN.md.
