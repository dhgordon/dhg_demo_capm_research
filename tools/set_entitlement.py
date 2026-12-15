"""Admin tool: set one principal's entitlement row (access changes are row changes, D-039).

Usage:
  python3 -I tools/set_entitlement.py --profile <p> --principal me|<sp-application-id>|<group> \
      --type USER|SERVICE_PRINCIPAL|GROUP --persona P1|P2|P3 [--sector ALL|<sector>] [--unpublished true|false]
  python3 -I tools/set_entitlement.py --profile <p> --principal me --remove
'me' means the current CLI user, resolved inside SQL with current_user(), so no email is typed or stored in code.
"""
import argparse
import json
import subprocess
import sys

PERSONAS = {"P1": ("ALL", True), "P2": ("Semiconductors", True), "P3": ("ALL", False)}
T = "capm_research_copilot_catalog.research.entitlements"

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
ap.add_argument("--principal", required=True)
ap.add_argument("--type", default="USER")
ap.add_argument("--persona", choices=list(PERSONAS))
ap.add_argument("--sector")
ap.add_argument("--unpublished")
ap.add_argument("--remove", action="store_true")
a = ap.parse_args()

who = "current_user()" if a.principal == "me" else "'" + a.principal.replace("'", "") + "'"
if a.remove:
    sql = f"DELETE FROM {T} WHERE principal = {who}"
else:
    sector, unpub = PERSONAS[a.persona]
    sector = a.sector or sector
    unpub = (a.unpublished.lower() == "true") if a.unpublished else unpub
    sql = (f"MERGE INTO {T} t USING (SELECT {who} AS principal) s ON t.principal = s.principal "
           f"WHEN MATCHED THEN UPDATE SET principal_type = '{a.type}', persona = '{a.persona}', allowed_sector = '{sector}', "
           f"can_see_unpublished = {str(unpub).lower()}, updated_at = current_timestamp() "
           f"WHEN NOT MATCHED THEN INSERT (principal, principal_type, persona, allowed_sector, can_see_unpublished, updated_at) "
           f"VALUES (s.principal, '{a.type}', '{a.persona}', '{sector}', {str(unpub).lower()}, current_timestamp())")
body = json.dumps({"warehouse_id": a.warehouse, "statement": sql, "wait_timeout": "50s"})
out = subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--json", body, "--profile", a.profile],
                     capture_output=True, text=True)
d = json.loads(out.stdout or "{}")
state = d.get("status", {}).get("state")
print(json.dumps({"action": "remove" if a.remove else "set", "principal": "me" if a.principal == "me" else a.principal,
                  "persona": a.persona, "state": state}))
sys.exit(0 if state == "SUCCEEDED" else 1)
