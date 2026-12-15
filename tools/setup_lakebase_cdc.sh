#!/usr/bin/env bash
# One-time setup (D-044): Lakehouse Sync (CDC, Beta) of the Lakebase `workflow` schema into Unity Catalog.
# The tables need REPLICA IDENTITY FULL first (set in src/serve/workflow_ddl.sql). The config is immutable:
# if it was created before that, delete it and create it again.
# Usage: tools/setup_lakebase_cdc.sh <cli-profile>
set -euo pipefail
P="$1"
DB=projects/research-workbench/branches/production/databases/databricks-postgres
databricks postgres create-cdf-config "$DB" capm_research_copilot_catalog research_workflow workflow \
  --cdf-config-id workflow_to_uc --profile "$P" -o json
databricks postgres list-cdf-statuses "$DB/cdf-configs/workflow_to_uc" --profile "$P" -o json
