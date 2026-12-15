"""Refresh the Lakebase review records from gold (D-043): upsert machine-owned columns only, so human edits survive.

INSERT ... ON CONFLICT (ticker, fiscal_quarter) DO UPDATE SET <machine-owned columns>. The database trigger writes
one review_events row per change (a 'created' event on insert, 'machine_refresh' when a draft or rank changes).
Auth: an OAuth database credential from the SDK, used as the Postgres password with sslmode=require. No static password.
Prints RUN_SUMMARY <json>.
"""
import argparse
import json
import os
import sys

import psycopg
from databricks.sdk import WorkspaceClient
from pyspark.sql import SparkSession

ap = argparse.ArgumentParser()
ap.add_argument("--catalog", default="capm_research_copilot_catalog")
ap.add_argument("--schema", default="research")
ap.add_argument("--endpoint", default="projects/research-workbench/branches/production/endpoints/primary")
ap.add_argument("--database", default="databricks_postgres")
a = ap.parse_args()
spark = SparkSession.builder.getOrCreate()
T = f"{a.catalog}.{a.schema}"

rows = spark.sql(f"""
  WITH d AS (SELECT * FROM {T}.gold_update_drafts QUALIFY row_number() OVER (PARTITION BY ticker, fiscal_quarter ORDER BY generated_at DESC) = 1),
       s AS (SELECT * FROM {T}.gold_issuer_signals QUALIFY row_number() OVER (PARTITION BY ticker, fiscal_quarter ORDER BY generated_at DESC) = 1)
  SELECT q.ticker, q.fiscal_quarter, q.issuer_name, q.sector, q.report_date, q.queue_rank, q.queue_score, q.rule_score,
         q.score_drivers, s.tone, s.evidence_quote AS tone_quote, d.draft_json, d.prompt_version AS draft_prompt_version,
         d.model AS draft_model, d.generated_at AS draft_generated_at
  FROM {T}.gold_coverage_queue q
  JOIN d ON d.ticker = q.ticker AND d.fiscal_quarter = q.fiscal_quarter
  LEFT JOIN s ON s.ticker = q.ticker AND s.fiscal_quarter = q.fiscal_quarter""").collect()

w = WorkspaceClient()
ep = w.postgres.get_endpoint(name=a.endpoint)
cred = w.postgres.generate_database_credential(endpoint=a.endpoint)   # expires in about an hour: one per run
conn = psycopg.connect(host=ep.status.hosts.host, dbname=a.database, user=w.current_user.me().user_name,
                       password=cred.token, sslmode="require", connect_timeout=30)
ddl = open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "workflow_ddl.sql")).read()
MACHINE = ["issuer_name", "sector", "report_date", "queue_rank", "queue_score", "rule_score", "score_drivers", "tone",
           "tone_quote", "draft_json", "draft_prompt_version", "draft_model", "draft_generated_at", "machine_refreshed_at"]
upsert = f"""
  INSERT INTO workflow.update_reviews (ticker, fiscal_quarter, {", ".join(MACHINE)}, draft_ready_at, due_at)
  VALUES (%(ticker)s, %(fiscal_quarter)s, {", ".join("%(" + c + ")s::jsonb" if c == "draft_json" else "%(" + c + ")s" for c in MACHINE)}, %(draft_generated_at)s,
          (%(report_date)s::date + 1) + time '17:00')
  ON CONFLICT (ticker, fiscal_quarter) DO UPDATE SET {", ".join(f"{c} = EXCLUDED.{c}" for c in MACHINE)}
  RETURNING (xmax = 0) AS inserted"""
inserted = updated = 0
with conn:
    with conn.cursor() as cur:
        cur.execute(ddl)
        cur.execute("SET LOCAL app.actor = 'sync_lakebase'")
        for r in rows:
            p = r.asDict()
            p["queue_score"], p["rule_score"] = float(p["queue_score"]), float(p["rule_score"])
            p["score_drivers"] = list(p["score_drivers"] or [])
            cur.execute("SELECT now()")
            p["machine_refreshed_at"] = cur.fetchone()[0]
            cur.execute(upsert, p)
            if cur.fetchone()[0]:
                inserted += 1
            else:
                updated += 1
        cur.execute("SELECT status, count(*) FROM workflow.update_reviews GROUP BY 1 ORDER BY 1")
        by_status = dict(cur.fetchall())
        cur.execute("SELECT event_type, count(*) FROM workflow.review_events GROUP BY 1 ORDER BY 1")
        events = dict(cur.fetchall())
conn.close()
print("RUN_SUMMARY " + json.dumps({"task": "sync_lakebase", "source_rows": len(rows), "inserted": inserted, "updated": updated,
                                   "reviews_by_status": by_status, "events_by_type": events}, default=str))
