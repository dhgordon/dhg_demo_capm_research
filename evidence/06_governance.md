# Evidence 06 — Unity Catalog governance

- **Date:** 2026-12-15. Personas and rules: D-039. Workspace principals are shown by role (`<sp-research-reader>`, `<owner-user>`), not by email.
- **Code:**
  - `src/governance/governance.sql`: the entitlements table and the policy functions. It runs as the `apply_policies` task before the pipeline.
  - `src/pipeline/05_consumption.sql`: the people-facing `gold_coverage_results`, with `WITH ROW FILTER` and `MASK` clauses.
  - `src/governance/grants_and_tags.sql`: tags, run as the `apply_tags` task.
  - `tools/set_entitlement.py`: manages entitlement rows as data.
  - `src/governance/access_test.py`: the non-admin test, run as a job with `run_as` set to the service principal.
- **Design:**
  - Policies are only on `gold_coverage_results`, which people, Genie and the app query.
  - The pipeline and the AI read `gold_earnings_surprise`, which has no policies, so who runs a job never changes the research.

## Policy definitions

```sql
CREATE OR REPLACE FUNCTION capm_research_copilot_catalog.research.f_sector_filter(sector STRING)
RETURNS BOOLEAN
COMMENT 'Row filter: show a row only if the caller is entitled to its coverage sector (or ALL).'
RETURN EXISTS (
  SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e
  WHERE (e.principal = current_user() OR is_account_group_member(e.principal))
    AND (e.allowed_sector = 'ALL' OR e.allowed_sector = sector)
);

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
```

Attached in the pipeline definition of `gold_coverage_results`:

```sql
rule_score              DOUBLE        COMMENT 'UNPUBLISHED: internal attention score for the morning queue' MASK capm_research_copilot_catalog.research.f_mask_unpublished_number,
  score_reasons           STRING        COMMENT 'UNPUBLISHED: why the issuer scored high' MASK capm_research_copilot_catalog.research.f_mask_unpublished_text
WITH ROW FILTER capm_research_copilot_catalog.research.f_sector_filter ON (sector)
```

**Tags:**
- `classification` follows the workspace's governed tag policy, whose allowed values are confidential, restricted, public and internal. It's `restricted` on `rule_score` and `score_reasons`, `confidential` on `entitlements`, and `internal` on `gold_earnings_surprise`.
- `research_status=unpublished` on the two masked columns.
- `synthetic=true` on all three tables.

## Persona results: the same two queries as each persona (my entitlement row switched in turn)

Query 1 counts the 2026Q3 rows visible per sector, and how many have `score_reasons` = RESTRICTED or `rule_score` IS NULL. Query 2 reads ZDRV and ZFNW, including the masked columns.

### No entitlement row

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|

(0 rows)

| ticker | sector | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|---|

(0 rows)

### P1 Head of Capital Markets Research (ALL sectors, unpublished visible)

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Regional banks | 5 | 0 | 0 |
| Semiconductors | 5 | 0 | 0 |
| Specialty retail | 5 | 0 | 0 |

(3 rows)

| ticker | sector | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|---|
| ZDRV | Semiconductors | -12.7 | 29.9 | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q |
| ZFNW | Regional banks | -16.4 | 28.0 | EPS miss 16.4%; credit provisions +161.1% q/q |

(2 rows)

### P2 Sector analyst (Semiconductors, unpublished visible)

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Semiconductors | 5 | 0 | 0 |

(1 rows)

| ticker | sector | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|---|
| ZDRV | Semiconductors | -12.7 | 29.9 | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q |

(1 rows)

### P3 Sales reader (ALL sectors, unpublished masked)

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Regional banks | 5 | 5 | 5 |
| Semiconductors | 5 | 5 | 5 |
| Specialty retail | 5 | 5 | 5 |

(3 rows)

| ticker | sector | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|---|
| ZDRV | Semiconductors | -12.7 |  | RESTRICTED |
| ZFNW | Regional banks | -16.4 |  | RESTRICTED |

(2 rows)

(my row restored to P1)

| Persona | 2026Q3 rows visible | Unpublished fields |
|---|---|---|
| No entitlement row | 0 | — |
| P1 Head of Capital Markets Research | 15 (all sectors) | Visible |
| P2 Sector analyst (Semiconductors) | 5 (Semiconductors only) | Visible |
| P3 Sales reader | 15 (all sectors) | **Masked** (RESTRICTED / null) |

## Non-admin test: `sp-research-reader` (service principal, persona P3)

**Effective permissions checked first, including groups:**
- The service principal has no group memberships (SCIM `groups: []`).
- Its only entitlement is `workspace-access`, needed to run the job. It has no data rights.
- The catalog, schema and table grants (owner view) show privileges only for the owner and the workspace's catalog-owner principal. The only metastore-wide grant is the pre-existing `account users: READ METADATA`.

**Setup (admin):**
- `tools/set_entitlement.py --principal <sp-research-reader> --type SERVICE_PRINCIPAL --persona P3` gave the service principal its P3 entitlement row.
- `CREATE OR REPLACE TABLE research.zz_permission_probe AS SELECT 1 AS probe` created a harmless probe table, with the same permissions as the protected tables (none for the service principal).

### Phase 1: no grants (baseline)
| Check | Status | Error class | Rows | Response size (chars, protected reads only) |
|---|---|---|---|---|
| whoami | OK | | 1 | (current_user() = the service principal's application ID) |
| read_approved_counts | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| read_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| join_on_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 22115 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 22115 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| describe_masked_column_stats | DENIED_OR_ERROR | UnknownException |  |  |
| read_column_tags | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |

### Phase 2: temporary grants on the approved table only
```
GRANT USE CATALOG ON CATALOG capm_research_copilot_catalog TO `<sp-research-reader>`
GRANT USE SCHEMA ON SCHEMA capm_research_copilot_catalog.research TO `<sp-research-reader>`
GRANT SELECT ON TABLE capm_research_copilot_catalog.research.gold_coverage_results TO `<sp-research-reader>`
```
| Check | Status | Error class | Rows | Response size (chars, protected reads only) |
|---|---|---|---|---|
| whoami | OK | | 1 | (current_user() = the service principal's application ID) |
| read_approved_counts | OK |  | 3 |  |
| read_masked_column | OK |  | 2 |  |
| join_on_masked_column | OK |  | 1 |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21472 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| describe_masked_column_stats | OK |  | 10 |  |
| read_column_tags | OK |  | 4 |  |

- **Read that should succeed:** `[{"sector": "Regional banks", "rows_visible": 5, "reasons_masked": 5, "scores_masked": 5}, {"sector": "Semiconductors", "rows_visible": 5, "reasons_masked": 5, "scores_masked": 5}, {"sector": "Specialty retail", "rows_visible": 5, "reasons_masked": 5, "scores_masked": 5}]`
- **Masked column:** `[{"ticker": "ZDRV", "eps_surprise_pct": -12.7, "rule_score": null, "score_reasons": "RESTRICTED"}, {"ticker": "ZFNW", "eps_surprise_pct": -16.4, "rule_score": null, "score_reasons": "RESTRICTED"}]`
- **Join on the masked column:** `[{"joined_value": "RESTRICTED", "pairs": 225}]`. The mask is applied before the join, so the join can only match the constant RESTRICTED (15 × 15 = 225 pairs) and reveals nothing.
- **Protected reads:** silver and the source gold table return `INSUFFICIENT_PERMISSIONS`. The probe table returns the same error class under the same permissions.

### Phase 3: grant read on the probe table only
`GRANT SELECT ON TABLE capm_research_copilot_catalog.research.zz_permission_probe TO <sp-research-reader>`

| Check | Status | Error class | Rows | Response size (chars, protected reads only) |
|---|---|---|---|---|
| whoami | OK | | 1 | (current_user() = the service principal's application ID) |
| read_approved_counts | OK |  | 3 |  |
| read_masked_column | OK |  | 2 |  |
| join_on_masked_column | OK |  | 1 |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21472 |
| probe_table_same_permissions | OK |  | 1 |  |
| describe_masked_column_stats | OK |  | 10 |  |
| read_column_tags | OK |  | 4 |  |

The probe becomes readable as soon as it's granted, while silver and the source gold table stay denied with the same error. **So the denial is caused by permissions,** not by a missing object.

### Clean-up: all grants removed
```
REVOKE SELECT ON TABLE capm_research_copilot_catalog.research.zz_permission_probe FROM `<sp-research-reader>`
REVOKE SELECT ON TABLE capm_research_copilot_catalog.research.gold_coverage_results FROM `<sp-research-reader>`
REVOKE USE SCHEMA ON SCHEMA capm_research_copilot_catalog.research FROM `<sp-research-reader>`
REVOKE USE CATALOG ON CATALOG capm_research_copilot_catalog FROM `<sp-research-reader>`
```

### Phase 4: after clean-up
| Check | Status | Error class | Rows | Response size (chars, protected reads only) |
|---|---|---|---|---|
| whoami | OK | | 1 | (current_user() = the service principal's application ID) |
| read_approved_counts | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| read_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| join_on_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| describe_masked_column_stats | DENIED_OR_ERROR | UnknownException |  |  |
| read_column_tags | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |

**Effective grants for the service principal after clean-up:**

### SHOW GRANTS <sp-research-reader> ON CATALOG capm_research_copilot_catalog
| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

(1 rows)
### SHOW GRANTS <sp-research-reader> ON SCHEMA capm_research_copilot_catalog.research
| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

(1 rows)
### SHOW GRANTS <sp-research-reader> ON TABLE capm_research_copilot_catalog.research.gold_coverage_results
| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

(1 rows)

Only the inherited, pre-existing metastore `READ METADATA` for `account users` remains. That grant lets every identity see object metadata, but not data. The service principal keeps its P3 entitlement row, which grants nothing without SELECT.

## What the platform adds (leak checks, as the service principal during phase 2)

- **Column statistics:** `DESCRIBE TABLE EXTENDED gold_coverage_results score_reasons` returned the fields `['distinct_count', 'max', 'min', 'num_nulls']`. `min_max_reveal_values` = **False**, so no masked values leak through statistics.
- **Tags:** `information_schema.column_tags` returned 4 rows. The service principal can see *that* a column is classified restricted and unpublished, but not its values. That's accepted: the classification is not secret.
- **Lineage:** visible to admins through system tables (below). The service principal has no access to the `system` catalog.
- **Metadata:** the inherited `READ METADATA` exposes table and column names and comments. That's accepted, because the comments contain no values.

## Lineage (system.access.table_lineage, admin, last 2 days)

| source | target |
|---|---|
|  | bronze_coverage |
|  | bronze_estimates |
|  | bronze_fundamentals |
|  | bronze_manifests |
|  | bronze_news |
|  | bronze_transcripts |
|  | entitlements |
|  | event_log_44730898_3659_4563_a15c_1d247cc101dd |
| gold_earnings_surprise | gold_coverage_results |
| silver_coverage | gold_earnings_surprise |
| silver_estimates | gold_earnings_surprise |
| silver_fundamentals | gold_earnings_surprise |
| silver_transcripts | gold_earnings_surprise |
| bronze_coverage | quarantine_records |
| bronze_estimates | quarantine_records |
| bronze_fundamentals | quarantine_records |
| bronze_news | quarantine_records |
| bronze_transcripts | quarantine_records |
| bronze_estimates | recon_manifest |
| bronze_fundamentals | recon_manifest |
| bronze_manifests | recon_manifest |
| bronze_news | recon_manifest |
| bronze_transcripts | recon_manifest |
| quarantine_records | recon_manifest |
| silver_estimates | recon_manifest |
| silver_fundamentals | recon_manifest |
| silver_news | recon_manifest |
| silver_transcripts | recon_manifest |
| bronze_coverage | silver_coverage |
| bronze_coverage | silver_estimates |
| bronze_estimates | silver_estimates |
| bronze_coverage | silver_fundamentals |
| bronze_fundamentals | silver_fundamentals |
| bronze_coverage | silver_news |
| bronze_news | silver_news |
| bronze_coverage | silver_transcripts |
| bronze_transcripts | silver_transcripts |

The source file of every bronze row is recorded in its `_source_file` column. In system lineage the file-to-bronze edge appears with an empty source path.

## Demo lines [YOUR WORDS]
1. **Sector row filter:** "An analyst only sees the issuers in their own sector; the Head of Research sees all of them, and that's controlled by a row in an entitlements table, not by code."
2. **Mask on unpublished fields:** "Sales can see reported results, but our internal score and reasoning show as RESTRICTED until research is published. That's research independence, enforced by the platform."
3. **People-facing copy:** "The AI and pipeline work from the full data, and people and Genie query a governed copy, so who runs a job never changes the research."
4. **Minimum grants:** "The sales identity can read one approved table and nothing else; anything upstream is denied."
