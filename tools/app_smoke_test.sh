#!/usr/bin/env bash
# Smoke test (D-046): request every app route as the signed-in CLI user and print the HTTP status and response size.
# The token is used only in the request header and is never printed. Usage: tools/app_smoke_test.sh <cli-profile>
set -euo pipefail
P="$1"
NAME=$(databricks bundle summary -t dev --profile "$P" -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['resources']['apps']['research_workbench']['name'])")
URL=$(databricks apps get "$NAME" --profile "$P" -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['url'])")
TOKEN=$(databricks auth token --profile "$P" -o json | python3 -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
for route in /health / /queue /issuer/ZDRV /issuer/ZQND /genie /static/style.css; do
  curl -s -o /tmp/app_page.html -w "%{http_code} %{size_download} bytes  GET ${route}\n" -H "Authorization: Bearer ${TOKEN}" "${URL}${route}"
done
curl -s -o /tmp/app_genie.html -w "%{http_code} %{size_download} bytes  POST /genie\n" -H "Authorization: Bearer ${TOKEN}" \
  --data-urlencode "question=How many 2026Q3 issuer updates are in each review status?" "${URL}/genie"
