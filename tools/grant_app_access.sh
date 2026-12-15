#!/usr/bin/env bash
# Least-privilege grants for the Research Workbench app's service principal (D-046). Run after the first deploy.
#   Unity Catalog: read entitlements only (the persona lookup). All business data is read with the user's own token.
#   Lakebase: USAGE on schema workflow; SELECT/INSERT/UPDATE on update_reviews; SELECT/INSERT only on review_events
#   (no UPDATE or DELETE, so history can't be rewritten); USAGE on its id sequence (used by the trigger).
# Usage: tools/grant_app_access.sh <cli-profile>
set -euo pipefail
P="$1"
NAME=$(databricks bundle summary -t dev --profile "$P" -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['resources']['apps']['research_workbench']['name'])")
SP=$(databricks apps get "$NAME" --profile "$P" -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['service_principal_client_id'])")
for g in "GRANT USE CATALOG ON CATALOG capm_research_copilot_catalog TO \`$SP\`" \
         "GRANT USE SCHEMA ON SCHEMA capm_research_copilot_catalog.research TO \`$SP\`" \
         "GRANT SELECT ON TABLE capm_research_copilot_catalog.research.entitlements TO \`$SP\`"; do
  python3 -I "$(dirname "$0")/run_sql.py" --profile "$P" "$g"
done
databricks psql --project research-workbench --profile "$P" -- \
  -c "GRANT USAGE ON SCHEMA workflow TO \"$SP\"" \
  -c "GRANT SELECT, INSERT, UPDATE ON workflow.update_reviews TO \"$SP\"" \
  -c "GRANT SELECT, INSERT ON workflow.review_events TO \"$SP\"" \
  -c "GRANT USAGE ON SEQUENCE workflow.review_events_event_id_seq TO \"$SP\""
