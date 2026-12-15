-- Governed review status in Unity Catalog for Genie and people (D-044, D-045): latest row per review from the
-- Lakehouse Sync (CDC) history of the Lakebase workflow schema. The same policy functions as gold_coverage_results:
-- sector row filter, and masks on the unpublished fields (tone, queue rank). Draft text and notes are left out.
-- "Late" (D-045): not approved within 24 hours of the draft being ready.
CREATE OR REPLACE VIEW capm_research_copilot_catalog.research.v_update_status
COMMENT 'Current review status per issuer update (ticker x fiscal_quarter), from Lakebase via Lakehouse Sync. Governed: sector row filter; tone and queue_rank masked unless cleared for unpublished research. review_minutes = draft ready to approved. is_late = not approved within 24 hours of the draft being ready. Synthetic data.'
AS
WITH latest AS (
  SELECT * FROM capm_research_copilot_catalog.research_workflow.lb_update_reviews_history
  QUALIFY row_number() OVER (PARTITION BY ticker, fiscal_quarter ORDER BY _pg_lsn DESC, _sort_by DESC) = 1
)
SELECT ticker, fiscal_quarter, issuer_name, sector, report_date,
       CAST(capm_research_copilot_catalog.research.f_mask_unpublished_number(CAST(queue_rank AS DOUBLE)) AS INT) AS queue_rank,
       capm_research_copilot_catalog.research.f_mask_unpublished_text(tone) AS tone,
       status, owner_role, draft_ready_at, approved_at, approved_by,
       CASE WHEN approved_at IS NOT NULL THEN round((unix_millis(approved_at) - unix_millis(draft_ready_at)) / 60000.0, 1) END AS review_minutes,
       CASE WHEN approved_at IS NOT NULL THEN approved_at > draft_ready_at + INTERVAL 24 HOURS
            ELSE current_timestamp() > draft_ready_at + INTERVAL 24 HOURS END AS is_late,
       _timestamp AS last_change_at
FROM latest
WHERE _pg_change_type <> 'delete'
  AND capm_research_copilot_catalog.research.f_sector_filter(sector);
