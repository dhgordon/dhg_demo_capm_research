-- CONSUMPTION: the people-facing copy that Genie, the app and sales query (D-039).
-- Row filter by coverage sector, and masks on unpublished research fields, read entitlements for the caller.
-- The AI stage reads gold_earnings_surprise (no policies), so who runs a job never changes the research.

CREATE OR REFRESH MATERIALIZED VIEW gold_coverage_results (
  ticker                  STRING        COMMENT 'Issuer ticker (synthetic)',
  issuer_name             STRING        COMMENT 'Issuer name (synthetic)',
  sector                  STRING        COMMENT 'Coverage sector; drives the row filter',
  fiscal_quarter          STRING        COMMENT 'Fiscal quarter, for example 2026Q3',
  report_date             DATE          COMMENT 'Date the issuer reported results',
  revenue_musd            DECIMAL(12,1) COMMENT 'Reported revenue, USD millions',
  consensus_revenue_musd  DECIMAL(12,1) COMMENT 'Consensus revenue before the report, USD millions',
  revenue_surprise_pct    DOUBLE        COMMENT 'Revenue vs consensus, percent',
  eps_diluted             DECIMAL(8,2)  COMMENT 'Reported diluted EPS, USD',
  consensus_eps           DECIMAL(8,2)  COMMENT 'Consensus EPS before the report, USD',
  eps_surprise_pct        DOUBLE        COMMENT 'EPS vs consensus, percent (negative = miss)',
  guidance_gap_pct        DOUBLE        COMMENT 'Next-quarter revenue guidance vs consensus, percent',
  rule_score              DOUBLE        COMMENT 'UNPUBLISHED: internal attention score for the morning queue' MASK capm_research_copilot_catalog.research.f_mask_unpublished_number,
  score_reasons           STRING        COMMENT 'UNPUBLISHED: why the issuer scored high' MASK capm_research_copilot_catalog.research.f_mask_unpublished_text
)
WITH ROW FILTER capm_research_copilot_catalog.research.f_sector_filter ON (sector)
COMMENT 'Reported results vs consensus for people and Genie. Governed: sector row filter and masks on unpublished fields (entitlements table). Synthetic data.'
AS SELECT ticker, issuer_name, sector, fiscal_quarter, report_date, revenue_musd, consensus_revenue_musd,
          CAST(revenue_surprise_pct AS DOUBLE), eps_diluted, consensus_eps, CAST(eps_surprise_pct AS DOUBLE),
          CAST(guidance_gap_pct AS DOUBLE), CAST(rule_score AS DOUBLE), score_reasons
FROM gold_earnings_surprise;
