# Evidence 06 — Unity Catalog governance per persona

Generated 2026-12-16 01:02:41 UTC by tools/generate_evidence.py from the live workspace.

Proves access is enforced by the platform. It runs the same query as each persona (by switching the caller's own entitlement row, then restoring it) and shows the differing results. It includes the non-admin service-principal access test, read from that job's recorded runs, plus the policy definitions, effective grants and lineage.

## The same queries as each persona

### No entitlement row

_(no rows)_

_(no rows)_

### P1 Head of Capital Markets Research

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Regional banks | 5 | 0 | 0 |
| Semiconductors | 5 | 0 | 0 |
| Specialty retail | 5 | 0 | 0 |

| ticker | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|
| ZDRV | -12.7 | 29.9 | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q |
| ZFNW | -16.4 | 28.0 | EPS miss 16.4%; credit provisions +161.1% q/q |

### P2 Sector analyst (Semiconductors)

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Semiconductors | 5 | 0 | 0 |

| ticker | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|
| ZDRV | -12.7 | 29.9 | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q |

### P3 Sales reader

| sector | rows_visible | reasons_masked | scores_masked |
|---|---|---|---|
| Regional banks | 5 | 5 | 5 |
| Semiconductors | 5 | 5 | 5 |
| Specialty retail | 5 | 5 | 5 |

| ticker | eps_surprise_pct | rule_score | score_reasons |
|---|---|---|---|
| ZDRV | -12.7 |  | RESTRICTED |
| ZFNW | -16.4 |  | RESTRICTED |

(The caller's entitlement row was restored to P1.)

## Policy definitions

| routine_name | routine_definition |
|---|---|
| f_mask_unpublished_number | CASE WHEN EXISTS (   SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e   WHERE (e.principal = current_user() OR is_account_group_member(e.principal)) AND e.can_see_unpublished ) THEN v ELSE NULL END |
| f_mask_unpublished_text | CASE WHEN EXISTS (   SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e   WHERE (e.principal = current_user() OR is_account_group_member(e.principal)) AND e.can_see_unpublished ) THEN v ELSE 'RESTRICTED' END |
| f_sector_filter | EXISTS (   SELECT 1 FROM capm_research_copilot_catalog.research.entitlements e   WHERE (e.principal = current_user() OR is_account_group_member(e.principal))     AND (e.allowed_sector = 'ALL' OR e.allowed_sector = sector) ) |

## Policies attached to the people-facing table

| col_name | data_type | comment |
|---|---|---|
| Comment | Reported results vs consensus for people and Genie. Governed: sector row filter and masks on unpublished fields (entitlements table). Synthetic data. |  |
| Row Filter | `capm_research_copilot_catalog`.`research`.`f_sector_filter` ON (sector) |  |
| # Column Masks |  |  |
| rule_score | `capm_research_copilot_catalog`.`research`.`f_mask_unpublished_number` |  |
| score_reasons | `capm_research_copilot_catalog`.`research`.`f_mask_unpublished_text` |  |

## Non-admin test: the access-test job, run as the service principal `sp-research-reader` (recorded runs)

- Run 1012787580339354: FAILED, failed before the test ran (no summary).
### Phase `1_no_grants` (run 372969970820413, 2026-12-15 16:57 UTC)

| check | status | error_class | rows | response_chars |
|---|---|---|---|---|
| whoami | OK |  | 1 |  |
| read_approved_counts | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| read_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| join_on_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 22115 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 22115 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| describe_masked_column_stats | DENIED_OR_ERROR | UnknownException |  |  |
| read_column_tags | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |

### Phase `2_approved_table_granted` (run 890373455414569, 2026-12-15 17:02 UTC)

| check | status | error_class | rows | response_chars |
|---|---|---|---|---|
| whoami | OK |  | 1 |  |
| read_approved_counts | OK |  | 3 |  |
| read_masked_column | OK |  | 2 |  |
| join_on_masked_column | OK |  | 1 |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21472 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| describe_masked_column_stats | OK |  | 10 |  |
| read_column_tags | OK |  | 4 |  |

### Phase `3_probe_granted` (run 745932933827040, 2026-12-15 17:07 UTC)

| check | status | error_class | rows | response_chars |
|---|---|---|---|---|
| whoami | OK |  | 1 |  |
| read_approved_counts | OK |  | 3 |  |
| read_masked_column | OK |  | 2 |  |
| join_on_masked_column | OK |  | 1 |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21469 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21472 |
| probe_table_same_permissions | OK |  | 1 |  |
| describe_masked_column_stats | OK |  | 10 |  |
| read_column_tags | OK |  | 4 |  |

### Phase `4_grants_removed` (run 598600369873836, 2026-12-15 17:12 UTC)

| check | status | error_class | rows | response_chars |
|---|---|---|---|---|
| whoami | OK |  | 1 |  |
| read_approved_counts | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| read_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| join_on_masked_column | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |
| protected_read_silver | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| protected_read_source_gold | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| probe_table_same_permissions | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  | 21447 |
| describe_masked_column_stats | DENIED_OR_ERROR | UnknownException |  |  |
| read_column_tags | DENIED_OR_ERROR | INSUFFICIENT_PERMISSIONS |  |  |

Phases: 1 no grants; 2 temporary SELECT on the approved table only; 3 the probe table granted (proving the cause is permissions); 4 all grants removed. The protected reads record only status and size.

## Effective grants for the service principal now

`SHOW GRANTS <sp-research-reader> ON CATALOG capm_research_copilot_catalog`

| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

`SHOW GRANTS <sp-research-reader> ON SCHEMA capm_research_copilot_catalog.research`

| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

`SHOW GRANTS <sp-research-reader> ON TABLE capm_research_copilot_catalog.research.gold_coverage_results`

| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

`SHOW GRANTS <sp-research-reader> ON TABLE capm_research_copilot_catalog.research.silver_fundamentals`

| Principal | ActionType | ObjectType | ObjectKey |
|---|---|---|---|
| account users | READ METADATA | METASTORE | metastore_aws_us_east_1 |

## Lineage (system.access.table_lineage, last 3 days)

| source | target |
|---|---|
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
| bronze_coverage | silver_fundamentals |
| bronze_fundamentals | silver_fundamentals |
