-- Tag values follow the workspace's governed tag policy: classification in (confidential, restricted, public, internal).
-- GOVERNANCE (part 2, runs AFTER the pipeline): tags on the people-facing table.
-- Grants to specific principals (the sales reader service principal, the app) are made with
-- tools/set_entitlement.py and recorded in evidence, so no IDs are hard-coded here.

ALTER MATERIALIZED VIEW capm_research_copilot_catalog.research.gold_coverage_results SET TAGS ('synthetic' = 'true', 'audience' = 'research_and_sales');
ALTER MATERIALIZED VIEW capm_research_copilot_catalog.research.gold_coverage_results ALTER COLUMN rule_score SET TAGS ('classification' = 'restricted', 'research_status' = 'unpublished');
ALTER MATERIALIZED VIEW capm_research_copilot_catalog.research.gold_coverage_results ALTER COLUMN score_reasons SET TAGS ('classification' = 'restricted', 'research_status' = 'unpublished');
ALTER MATERIALIZED VIEW capm_research_copilot_catalog.research.gold_earnings_surprise SET TAGS ('synthetic' = 'true', 'classification' = 'internal', 'audience' = 'pipeline_and_ai_only');
