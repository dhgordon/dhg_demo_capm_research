-- RECONCILIATION: compare each vendor manifest (control count and amount total) with what landed in bronze,
-- what loaded into silver, and what was quarantined. One row per feed x period, status RECONCILED or BREAK.
-- R16 / R17 are warn-only, so a BREAK is visible in the pipeline without stopping the demo (D-024).

CREATE TEMPORARY VIEW v_landed AS
SELECT 'fundamentals' AS feed, _period_from_path AS period, count(*) AS landed_count FROM bronze_fundamentals GROUP BY ALL
UNION ALL SELECT 'estimates', _period_from_path, count(*) FROM bronze_estimates GROUP BY ALL
UNION ALL SELECT 'news', _period_from_path, count(*) FROM bronze_news GROUP BY ALL
UNION ALL SELECT 'transcripts', _period_from_path, count(*) FROM bronze_transcripts GROUP BY ALL;

-- amount totals over distinct business keys as landed (before quality rules), to compare with the vendor control total
CREATE TEMPORARY VIEW v_landed_amounts AS
SELECT 'fundamentals' AS feed, period, round(sum(amount), 1) AS landed_amount FROM (
  SELECT _period_from_path AS period, try_cast(REV_USD_MM AS DECIMAL(12,1)) AS amount,
         row_number() OVER (PARTITION BY trim(TICKER), trim(FISCAL_PERIOD) ORDER BY _ingested_at, _source_file) AS rn
  FROM bronze_fundamentals) WHERE rn = 1 GROUP BY ALL
UNION ALL
SELECT 'estimates', _period_from_path, round(sum(try_cast(eps_mean AS DECIMAL(8,2))), 2) FROM bronze_estimates GROUP BY ALL;

CREATE TEMPORARY VIEW v_loaded AS
SELECT 'fundamentals' AS feed, _period AS period, count(*) AS loaded_count FROM silver_fundamentals GROUP BY ALL
UNION ALL SELECT 'estimates', _period, count(*) FROM silver_estimates GROUP BY ALL
UNION ALL SELECT 'news', fiscal_quarter, count(*) FROM silver_news GROUP BY ALL
UNION ALL SELECT 'transcripts', _period, count(*) FROM silver_transcripts GROUP BY ALL;

CREATE TEMPORARY VIEW v_quarantined AS
SELECT feed, fiscal_period AS period, count(*) AS quarantined_count FROM quarantine_records GROUP BY ALL;

CREATE OR REFRESH MATERIALIZED VIEW recon_manifest (
  CONSTRAINT r16_manifest_count_matches_landed EXPECT (control_count = landed_count),
  CONSTRAINT r16b_manifest_amount_matches_landed EXPECT (control_amount IS NULL OR control_amount = landed_amount),
  CONSTRAINT r17_landed_equals_loaded_plus_quarantined EXPECT (landed_count = loaded_count + quarantined_count)
)
COMMENT 'Completeness check: one row per feed x period. Vendor control totals vs landed, loaded and quarantined rows. Synthetic data.'
AS
SELECT m.feed, m.period,
       coalesce(try_cast(m.record_count AS INT), try_cast(m.file_count AS INT)) AS control_count,
       coalesce(l.landed_count, 0) AS landed_count,
       coalesce(d.loaded_count, 0) AS loaded_count,
       coalesce(q.quarantined_count, 0) AS quarantined_count,
       coalesce(try_cast(m.sum_REV_USD_MM AS DECIMAL(14,1)), try_cast(m.sum_eps_mean AS DECIMAL(10,2))) AS control_amount,
       a.landed_amount,
       CASE WHEN coalesce(try_cast(m.record_count AS INT), try_cast(m.file_count AS INT)) = coalesce(l.landed_count, 0)
             AND coalesce(l.landed_count, 0) = coalesce(d.loaded_count, 0) + coalesce(q.quarantined_count, 0)
             AND (coalesce(try_cast(m.sum_REV_USD_MM AS DECIMAL(14,1)), try_cast(m.sum_eps_mean AS DECIMAL(10,2))) IS NULL
                  OR coalesce(try_cast(m.sum_REV_USD_MM AS DECIMAL(14,1)), try_cast(m.sum_eps_mean AS DECIMAL(10,2))) = a.landed_amount)
            THEN 'RECONCILED' ELSE 'BREAK' END AS status,
       concat_ws('; ',
         CASE WHEN coalesce(try_cast(m.record_count AS INT), try_cast(m.file_count AS INT)) <> coalesce(l.landed_count, 0)
              THEN concat('manifest says ', coalesce(m.record_count, m.file_count), ', landed ', coalesce(l.landed_count, 0)) END,
         CASE WHEN coalesce(l.landed_count, 0) <> coalesce(d.loaded_count, 0) + coalesce(q.quarantined_count, 0)
              THEN 'landed <> loaded + quarantined' END,
         CASE WHEN coalesce(try_cast(m.sum_REV_USD_MM AS DECIMAL(14,1)), try_cast(m.sum_eps_mean AS DECIMAL(10,2))) <> a.landed_amount
              THEN 'control amount <> landed amount' END) AS break_reason,
       m._source_file AS manifest_file
FROM bronze_manifests m
LEFT JOIN v_landed l ON l.feed = m.feed AND l.period = m.period
LEFT JOIN v_loaded d ON d.feed = m.feed AND d.period = m.period
LEFT JOIN v_quarantined q ON q.feed = m.feed AND q.period = m.period
LEFT JOIN v_landed_amounts a ON a.feed = m.feed AND a.period = m.period;
