-- SILVER: cleaned and conformed. One materialized view per entity (small data, fully recomputed, so reruns never duplicate).
-- Helper columns (_dup_rank, _in_coverage, ...) are computed in temporary views because expectations cannot use subqueries.
-- DROP rules (R4–R7, R9, R11, R12, R14, R15) also write the failing rows to quarantine_records, with a reason.

-- Coverage list: the reference every other feed joins to. R1 and R2 fail the update.
CREATE TEMPORARY VIEW v_coverage AS
SELECT trim(IssuerTicker) AS ticker, trim(IssuerName) AS issuer_name, trim(SectorCode) AS sector_code,
       CASE trim(SectorCode) WHEN 'SEMI' THEN 'Semiconductors' WHEN 'RBNK' THEN 'Regional banks'
                             WHEN 'SRTL' THEN 'Specialty retail' END AS sector,
       to_date(CoverageStart) AS coverage_start, trim(IsSynthetic) = 'Y' AS is_synthetic,
       count(*) OVER (PARTITION BY trim(IssuerTicker)) AS _ticker_count, _source_file, _ingested_at
FROM bronze_coverage;

CREATE OR REFRESH MATERIALIZED VIEW silver_coverage (
  CONSTRAINT r1_ticker_present_and_unique EXPECT (ticker IS NOT NULL AND ticker <> '' AND _ticker_count = 1) ON VIOLATION FAIL UPDATE,
  CONSTRAINT r2_known_sector_code EXPECT (sector IS NOT NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Coverage list: one row per covered issuer (ticker). Synthetic data.'
AS SELECT * FROM v_coverage;

-- Fundamentals (vendor field names conformed to snake_case).
CREATE TEMPORARY VIEW v_fundamentals AS
SELECT f.*,
       c.ticker IS NOT NULL AS _in_coverage,
       row_number() OVER (PARTITION BY f.ticker, f.fiscal_quarter ORDER BY f._ingested_at, f._source_file) AS _dup_rank
FROM (
  SELECT trim(TICKER) AS ticker, trim(FISCAL_PERIOD) AS fiscal_quarter,
         try_to_date(trim(RPT_DT), 'yyyyMMdd') AS report_date,
         try_cast(REV_USD_MM AS DECIMAL(12,1)) AS revenue_musd, try_cast(EPS_DIL AS DECIMAL(8,2)) AS eps_diluted,
         try_cast(GM_PCT AS DECIMAL(6,1)) AS gross_margin_pct, try_cast(PCL_USD_MM AS DECIMAL(12,1)) AS provision_credit_losses_musd,
         try_cast(NCO_RATIO_PCT AS DECIMAL(6,2)) AS net_charge_off_ratio_pct, try_cast(COMP_SALES_PCT AS DECIMAL(6,1)) AS comparable_sales_growth_pct,
         try_cast(INV_YOY_PCT AS DECIMAL(6,1)) AS inventory_yoy_pct, try_cast(GUIDE_NQ_REV_USD_MM AS DECIMAL(12,1)) AS next_q_revenue_guidance_musd,
         _period_from_path AS _period, _source_file, _ingested_at, to_json(struct(*)) AS _raw
  FROM bronze_fundamentals
) f LEFT JOIN v_coverage c ON f.ticker = c.ticker;

CREATE OR REFRESH MATERIALIZED VIEW silver_fundamentals (
  CONSTRAINT r4_no_duplicate_key EXPECT (_dup_rank = 1) ON VIOLATION DROP ROW,
  CONSTRAINT r5_eps_present EXPECT (eps_diluted IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT r6_ticker_in_coverage EXPECT (_in_coverage) ON VIOLATION DROP ROW,
  CONSTRAINT r7_valid_date_and_revenue EXPECT (report_date IS NOT NULL AND revenue_musd > 0) ON VIOLATION DROP ROW,
  CONSTRAINT r8_guidance_present EXPECT (next_q_revenue_guidance_musd IS NOT NULL)
)
COMMENT 'Reported quarterly actuals: one row per ticker x fiscal_quarter. Deduplicated; bad rows quarantined. Synthetic data.'
AS SELECT * EXCEPT (_raw) FROM v_fundamentals;

-- Estimates (vendor uses symbol / period_id; symbols can carry trailing spaces, F5).
CREATE TEMPORARY VIEW v_estimates AS
SELECT e.*, c.ticker IS NOT NULL AS _in_coverage
FROM (
  SELECT trim(symbol) AS ticker, symbol <> trim(symbol) AS _symbol_was_padded, trim(period_id) AS fiscal_quarter,
         try_cast(eps_mean AS DECIMAL(8,2)) AS consensus_eps, try_cast(rev_mean_musd AS DECIMAL(12,1)) AS consensus_revenue_musd,
         try_cast(nq_rev_mean_musd AS DECIMAL(12,1)) AS consensus_next_q_revenue_musd, try_cast(num_est AS INT) AS estimate_count,
         to_date(snapshot_date) AS as_of_date, _period_from_path AS _period, _source_file, _ingested_at, to_json(struct(*)) AS _raw
  FROM bronze_estimates
) e LEFT JOIN v_coverage c ON e.ticker = c.ticker;

CREATE OR REFRESH MATERIALIZED VIEW silver_estimates (
  CONSTRAINT r9_symbol_in_coverage EXPECT (_in_coverage) ON VIOLATION DROP ROW,
  CONSTRAINT r11_estimates_present EXPECT (consensus_eps IS NOT NULL AND consensus_revenue_musd IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT r10_enough_estimates EXPECT (estimate_count >= 5)
)
COMMENT 'Consensus estimates: one row per ticker x fiscal_quarter, symbols trimmed and conformed to ticker. Synthetic data.'
AS SELECT * EXCEPT (_raw) FROM v_estimates;

-- News (vendor uses tkr / ts / hl). Late = published on or before the end of its folder''s quarter (F6).
CREATE TEMPORARY VIEW v_news AS
SELECT n.*, c.ticker IS NOT NULL AS _in_coverage
FROM (
  SELECT id AS news_id, trim(tkr) AS ticker, to_timestamp(ts) AS published_at, hl AS headline, body, src AS source,
         _period_from_path AS fiscal_quarter,
         to_date(ts) <= last_day(make_date(int(left(_period_from_path, 4)), int(right(_period_from_path, 1)) * 3, 1)) AS is_late,
         _source_file, _ingested_at, to_json(struct(*)) AS _raw
  FROM bronze_news
) n LEFT JOIN v_coverage c ON n.ticker = c.ticker;

CREATE OR REFRESH MATERIALIZED VIEW silver_news (
  CONSTRAINT r12_ticker_in_coverage EXPECT (_in_coverage) ON VIOLATION DROP ROW,
  CONSTRAINT r14_headline_and_body EXPECT (coalesce(trim(headline), '') <> '' AND coalesce(trim(body), '') <> '') ON VIOLATION DROP ROW,
  CONSTRAINT r13_not_late EXPECT (NOT is_late)
)
COMMENT 'News items: one row per news_id, for covered issuers only; late deliveries kept and flagged. Synthetic data.'
AS SELECT * EXCEPT (_raw) FROM v_news;

-- Transcripts: parse the fixed header lines.
CREATE TEMPORARY VIEW v_transcripts AS
SELECT t.*, c.ticker IS NOT NULL AS _in_coverage
FROM (
  SELECT regexp_extract(raw_text, 'TICKER: (\\S+)', 1) AS ticker,
         regexp_extract(raw_text, 'QUARTER: (\\S+)', 1) AS fiscal_quarter,
         try_to_date(regexp_extract(raw_text, 'CALL_DATE: (\\S+)', 1)) AS call_date,
         regexp_extract(raw_text, 'TYPE: (\\S+)', 1) AS transcript_type,
         ltrim(substring(raw_text, instr(raw_text, '\n\n') + 2)) AS body,
         _period_from_path AS _period, _source_file, _ingested_at,
         to_json(named_struct('file', _source_file, 'first_200_chars', left(raw_text, 200))) AS _raw
  FROM bronze_transcripts
) t LEFT JOIN v_coverage c ON t.ticker = c.ticker;

CREATE OR REFRESH MATERIALIZED VIEW silver_transcripts (
  CONSTRAINT r15_header_and_coverage EXPECT (ticker <> '' AND fiscal_quarter <> '' AND call_date IS NOT NULL
                                            AND transcript_type IN ('full', 'summary') AND _in_coverage) ON VIOLATION DROP ROW
)
COMMENT 'Earnings-call transcripts (full) and summaries: one row per ticker x fiscal_quarter. Synthetic data.'
AS SELECT * EXCEPT (_raw) FROM v_transcripts;

-- Quarantine: every row a DROP rule removed, with the rule and the reason. Nothing disappears silently.
CREATE OR REFRESH MATERIALIZED VIEW quarantine_records
COMMENT 'Rows removed by DROP rules: one row per rejected record x rule, with the reason and the raw record. Synthetic data.'
AS
SELECT 'fundamentals' AS feed, _period AS fiscal_period, concat(ticker, '|', fiscal_quarter) AS business_key,
       'R4' AS rule_id, 'duplicate of an earlier row with the same ticker and fiscal period' AS reason, _raw AS raw_record, _source_file, _ingested_at
FROM v_fundamentals WHERE _dup_rank > 1
UNION ALL
SELECT 'fundamentals', _period, concat(ticker, '|', fiscal_quarter), 'R5', 'EPS_DIL is missing', _raw, _source_file, _ingested_at
FROM v_fundamentals WHERE _dup_rank = 1 AND eps_diluted IS NULL
UNION ALL
SELECT 'fundamentals', _period, concat(ticker, '|', fiscal_quarter), 'R6', 'TICKER is not in the coverage list', _raw, _source_file, _ingested_at
FROM v_fundamentals WHERE _dup_rank = 1 AND NOT _in_coverage
UNION ALL
SELECT 'fundamentals', _period, concat(ticker, '|', fiscal_quarter), 'R7', 'RPT_DT is not a valid date or REV_USD_MM is not positive', _raw, _source_file, _ingested_at
FROM v_fundamentals WHERE _dup_rank = 1 AND (report_date IS NULL OR NOT revenue_musd > 0 OR revenue_musd IS NULL)
UNION ALL
SELECT 'estimates', _period, concat(ticker, '|', fiscal_quarter), 'R9', 'symbol is not in the coverage list (after trimming)', _raw, _source_file, _ingested_at
FROM v_estimates WHERE NOT _in_coverage
UNION ALL
SELECT 'estimates', _period, concat(ticker, '|', fiscal_quarter), 'R11', 'eps_mean or rev_mean_musd is missing', _raw, _source_file, _ingested_at
FROM v_estimates WHERE consensus_eps IS NULL OR consensus_revenue_musd IS NULL
UNION ALL
SELECT 'news', fiscal_quarter, news_id, 'R12', concat('tkr ', ticker, ' is not in the coverage list'), _raw, _source_file, _ingested_at
FROM v_news WHERE NOT _in_coverage
UNION ALL
SELECT 'news', fiscal_quarter, news_id, 'R14', 'headline or body is empty', _raw, _source_file, _ingested_at
FROM v_news WHERE coalesce(trim(headline), '') = '' OR coalesce(trim(body), '') = ''
UNION ALL
SELECT 'transcripts', _period, concat(ticker, '|', fiscal_quarter), 'R15', 'header did not parse or ticker is not in the coverage list', _raw, _source_file, _ingested_at
FROM v_transcripts WHERE NOT (ticker <> '' AND fiscal_quarter <> '' AND call_date IS NOT NULL
                              AND transcript_type IN ('full', 'summary') AND _in_coverage);
