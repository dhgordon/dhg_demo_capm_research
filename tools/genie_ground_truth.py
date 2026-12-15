"""Run the ground-truth SQL for every benchmark and save question, SQL and result (D-045).
Usage: python3 -I tools/genie_ground_truth.py --profile <p>   (writes src/genie/ground_truth.json)
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "genie"))
from benchmarks import BENCHMARKS  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
a = ap.parse_args()
out = []
for i, (q, sql) in enumerate(BENCHMARKS, 1):
    body = json.dumps({"warehouse_id": a.warehouse, "statement": sql, "wait_timeout": "50s", "disposition": "INLINE", "format": "JSON_ARRAY"})
    d = json.loads(subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--json", body, "--profile", a.profile],
                                  capture_output=True, text=True, check=True).stdout)
    if d["status"]["state"] != "SUCCEEDED":
        sys.exit(f"Q{i} failed: {d['status']}")
    cols = [c["name"] for c in d["manifest"]["schema"]["columns"]]
    out.append({"n": i, "question": q, "sql": sql, "columns": cols, "rows": d.get("result", {}).get("data_array", []) or []})
    print(f"Q{i}: {len(out[-1]['rows'])} rows")
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "genie", "ground_truth.json"), "w"), indent=1)
