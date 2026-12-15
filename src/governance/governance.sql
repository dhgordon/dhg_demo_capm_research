-- GOVERNANCE (part 1, runs BEFORE the pipeline): entitlements as data, and policy functions.
-- Personas P1–P4 and rules: D-039. Policies attach to the people-facing table gold_coverage_results
-- (defined in src/pipeline/05_consumption.sql), never to tables the pipeline or the AI reads.
-- Function bodies use literal object names (no parameter markers or IDENTIFIER() inside functions).

CREATE TABLE IF NOT EXISTS capm_research_copilot_catalog.research.entitlements (
  principal            STRING  COMMENT 'User email, service principal application ID, or account group name',
  principal_type       STRING  COMMENT 'USER, SERVICE_PRINCIPAL or GROUP',
  persona              STRING  COMMENT 'P1 Head of Research, P2 Sector analyst, P3 Sales reader',
  allowed_sector       STRING  COMMENT 'ALL, or one sector name (Semiconductors, Regional banks, Specialty retail)',
  can_see_unpublished  BOOLEAN COMMENT 'True if the principal may see unpublished research fields (score, reasons, drafts)',
  updated_at           TIMESTAMP
)
COMMENT 'Who may see which coverage sectors and unpublished research fields. Access changes are row changes, managed by an admin (tools/set_entitlement.py). Synthetic demo.';

ALTER TABLE capm_research_copilot_catalog.research.entitlements SET TAGS ('synthetic' = 'true', 'classification' = 'confidential');

-- Row filter: a row is visible if the caller (or a group they belong to) is entitled to its sector.
CREATE OR REPLACE FUNCTION capm_research_copilot_catalog.research.f_sector_filter(sector STRING)
RETURNS BOOLEAN
COMMENT 'Row filter: show a row only if the caller is entitled to its coverage sector (or ALL).'
RETURN EXISTS (
  SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e
  WHERE (e.principal = current_user() OR is_account_group_member(e.principal))
    AND (e.allowed_sector = 'ALL' OR e.allowed_sector = sector)
);

-- Column masks: unpublished research fields are visible only to principals cleared for them.
CREATE OR REPLACE FUNCTION capm_research_copilot_catalog.research.f_mask_unpublished_text(v STRING)
RETURNS STRING
COMMENT 'Column mask: returns RESTRICTED unless the caller may see unpublished research.'
RETURN CASE WHEN EXISTS (
  SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e
  WHERE (e.principal = current_user() OR is_account_group_member(e.principal)) AND e.can_see_unpublished
) THEN v ELSE 'RESTRICTED' END;

CREATE OR REPLACE FUNCTION capm_research_copilot_catalog.research.f_mask_unpublished_number(v DOUBLE)
RETURNS DOUBLE
COMMENT 'Column mask: returns NULL unless the caller may see unpublished research.'
RETURN CASE WHEN EXISTS (
  SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e
  WHERE (e.principal = current_user() OR is_account_group_member(e.principal)) AND e.can_see_unpublished
) THEN v ELSE NULL END;
