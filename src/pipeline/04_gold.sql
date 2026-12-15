-- GOLD: business-ready results vs consensus, with an explainable rule score for the morning queue (D-019, D-028).
-- One row per ticker x fiscal_quarter. The AI stage (job task ai_signals_and_drafts) reads this table.

CREATE OR REFRESH MATERIALIZED VIEW gold_earnings_surprise (
  CONSTRAINT r18_transcript_available EXPECT (has_transcript)
)
COMMENT 'Actuals vs consensus per ticker x fiscal_quarter: surprises, guidance gap, sector metric changes, and an explainable rule score with reasons. Synthetic data.'
AS
WITH base AS (
  SELECT f.ticker, c.issuer_name, c.sector, f.fiscal_quarter, f.report_date,
         f.revenue_musd, e.consensus_revenue_musd, f.eps_diluted, e.consensus_eps,
         f.next_q_revenue_guidance_musd, e.consensus_next_q_revenue_musd, e.estimate_count, e.as_of_date AS consensus_as_of,
         f.gross_margin_pct, f.provision_credit_losses_musd, f.net_charge_off_ratio_pct,
         f.comparable_sales_growth_pct, f.inventory_yoy_pct,
         lag(f.gross_margin_pct) OVER w AS prev_gross_margin_pct,
         lag(f.provision_credit_losses_musd) OVER w AS prev_provision_musd,
         lag(f.net_charge_off_ratio_pct) OVER w AS prev_nco_ratio_pct,
         lag(f.comparable_sales_growth_pct) OVER w AS prev_comparable_sales_pct,
         t.ticker IS NOT NULL AS has_transcript
  FROM silver_fundamentals f
  JOIN silver_coverage c ON c.ticker = f.ticker
  LEFT JOIN silver_estimates e ON e.ticker = f.ticker AND e.fiscal_quarter = f.fiscal_quarter
  LEFT JOIN silver_transcripts t ON t.ticker = f.ticker AND t.fiscal_quarter = f.fiscal_quarter
  WINDOW w AS (PARTITION BY f.ticker ORDER BY f.fiscal_quarter)
), metrics AS (
  SELECT *,
         round((eps_diluted / consensus_eps - 1) * 100, 1) AS eps_surprise_pct,
         round((revenue_musd / consensus_revenue_musd - 1) * 100, 1) AS revenue_surprise_pct,
         round((next_q_revenue_guidance_musd / consensus_next_q_revenue_musd - 1) * 100, 1) AS guidance_gap_pct,
         round((gross_margin_pct - prev_gross_margin_pct) * 100) AS gross_margin_change_bps,
         round((provision_credit_losses_musd / prev_provision_musd - 1) * 100, 1) AS provision_change_pct,
         round(comparable_sales_growth_pct - prev_comparable_sales_pct, 1) AS comparable_sales_change_pts
  FROM base
)
SELECT *,
       round(abs(coalesce(eps_surprise_pct, 0)) + abs(coalesce(revenue_surprise_pct, 0)) + abs(coalesce(guidance_gap_pct, 0))
             + CASE WHEN gross_margin_change_bps <= -150 THEN 5 ELSE 0 END
             + CASE WHEN provision_change_pct >= 50 THEN 10 ELSE 0 END
             + CASE WHEN inventory_yoy_pct >= 15 THEN 5 ELSE 0 END, 1) AS rule_score,
       concat_ws('; ',
         CASE WHEN abs(eps_surprise_pct) >= 5 THEN concat('EPS ', CASE WHEN eps_surprise_pct > 0 THEN 'beat ' ELSE 'miss ' END, abs(eps_surprise_pct), '%') END,
         CASE WHEN abs(revenue_surprise_pct) >= 3 THEN concat('revenue ', revenue_surprise_pct, '% vs consensus') END,
         CASE WHEN abs(guidance_gap_pct) >= 3 THEN concat('guidance ', guidance_gap_pct, '% vs consensus') END,
         CASE WHEN gross_margin_change_bps <= -150 THEN concat('gross margin ', gross_margin_change_bps, ' bps q/q') END,
         CASE WHEN provision_change_pct >= 50 THEN concat('credit provisions +', provision_change_pct, '% q/q') END,
         CASE WHEN inventory_yoy_pct >= 15 THEN concat('inventory +', inventory_yoy_pct, '% y/y') END) AS score_reasons
FROM metrics;
