"""Run SQL on the bundle's SQL warehouse through the Databricks CLI and print the result as a Markdown table.

Usage: python3 -I tools/run_sql.py --profile <p> [--warehouse <id>] "<sql>"
Auth comes from the CLI profile; no token is read or printed by this script.
"""
import argparse
import json
import subprocess
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
ap.add_argument("sql")
a = ap.parse_args()
body = json.dumps({"warehouse_id": a.warehouse, "statement": a.sql, "wait_timeout": "50s",
                   "disposition": "INLINE", "format": "JSON_ARRAY"})
out = subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--json", body, "--profile", a.profile],
                     capture_output=True, text=True)
if out.returncode:
    sys.exit(out.stderr)
d = json.loads(out.stdout)
if d["status"]["state"] != "SUCCEEDED":
    sys.exit(json.dumps(d["status"]))
cols = [c["name"] for c in d.get("manifest", {}).get("schema", {}).get("columns", [])]
if not cols:
    print("OK (statement returned no rows)")
    sys.exit(0)
rows = d.get("result", {}).get("data_array", []) or []
print("| " + " | ".join(cols) + " |")
print("|" + "---|" * len(cols))
for r in rows:
    print("| " + " | ".join("" if v is None else str(v) for v in r) + " |")
print(f"\n({len(rows)} rows)")
