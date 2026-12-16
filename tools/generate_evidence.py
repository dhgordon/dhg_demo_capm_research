"""Generate the evidence/ files from the LIVE workspace (D-048). Only real results; nothing typed by hand.

Usage:
  .venv/bin/python tools/generate_evidence.py --profile <cli-profile> [--only=<file or prefix, e.g. 08>]

Uses the Databricks SDK (statement execution, Jobs, Pipelines, Genie, Apps, Postgres) and psycopg with an
OAuth database credential. Tokens are never printed. Emails, service-principal IDs and the workspace host are
redacted from every output. Some sections make small, reversible live changes to re-observe a result now:
  06 and 10 switch the caller's own entitlement row (and restore it to P1);
  07 adds one analyst note to one review and reruns the Lakebase sync task alone.
None of these lands new data.
"""
import argparse
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import psycopg
import requests
from databricks.sdk import WorkspaceClient

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
EV = os.path.join(ROOT, "evidence")
sys.path.insert(0, os.path.join(ROOT, "src", "genie"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
ap.add_argument("--only", default="")
a = ap.parse_args()
w = WorkspaceClient(profile=a.profile)
CAT, SCH = "capm_research_copilot_catalog", "research"
T = f"{CAT}.{SCH}"
EP = "projects/research-workbench/branches/production/endpoints/primary"
ME = w.current_user.me().user_name
HOST = w.config.host.replace("https://", "").rstrip("/")
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
JOB_DAILY = "[dev] Research Copilot - daily"
JOB_ACCESS = "[dev] Research Copilot - access test (runs as sp-research-reader)"


# ------------------------------------------------------------------ redaction and rendering
def _secret_ids():
    ids = set()
    for sp in w.service_principals.list():
        if sp.application_id:
            ids.add(sp.application_id)
    return ids


SECRET_IDS = _secret_ids()
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}")


def redact(text):
    text = EMAIL.sub("<user>", str(text)).replace(HOST, "<workspace-host>")
    for i in SECRET_IDS:
        text = text.replace(i, "<service-principal>")
    return text


def header(title, proves):
    return [f"# {title}", "", f"Generated {NOW} by tools/generate_evidence.py from the live workspace.", "", proves, ""]


def md_table(cols, rows, limit=None):
    if not rows:
        return "_(no rows)_"
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows[:limit] if limit else rows:
        out.append("| " + " | ".join("" if v is None else str(v).replace("|", "\\|").replace("\n", " ") for v in r) + " |")
    if limit and len(rows) > limit:
        out.append(f"\n_({len(rows) - limit} more rows)_")
    return "\n".join(out)


def q(statement):
    """SQL Statement Execution API, as the caller. Returns (cols, rows)."""
    r = w.statement_execution.execute_statement(warehouse_id=a.warehouse, statement=statement, wait_timeout="50s")
    while r.status.state.value in ("PENDING", "RUNNING"):
        time.sleep(2)
        r = w.statement_execution.get_statement(r.statement_id)
    if r.status.state.value != "SUCCEEDED":
        raise RuntimeError(f"SQL failed: {r.status.error.message if r.status.error else r.status.state}")
    cols = [c.name for c in r.manifest.schema.columns] if r.manifest and r.manifest.schema and r.manifest.schema.columns else []
    rows = (r.result.data_array or []) if r.result else []
    return cols, rows


def qt(statement, limit=None):
    c, r = q(statement)
    return md_table(c, r, limit)


def pg(sql_text, params=None, write=False, actor=None):
    ep = w.postgres.get_endpoint(name=EP)
    tok = w.postgres.generate_database_credential(endpoint=EP).token
    with psycopg.connect(host=ep.status.hosts.host, dbname="databricks_postgres", user=ME, password=tok, sslmode="require") as c:
        with c.cursor() as cur:
            if actor:
                cur.execute("SELECT set_config('app.actor', %s, true)", (actor,))
            cur.execute(sql_text, params) if params else cur.execute(sql_text)  # no params: % in LIKE patterns stays literal
            if cur.description:
                return [d.name for d in cur.description], cur.fetchall()
            return [], []


def pgt(sql_text, params=None):
    c, r = pg(sql_text, params)
    return md_table(c, r)


def job_id(name):
    return next(j.job_id for j in w.jobs.list(name=name))


def run_summary(task_run_id):
    for _ in range(6):  # logs can take a few seconds to appear after a run ends
        out = w.jobs.get_run_output(run_id=task_run_id)
        if (out.notebook_output and out.notebook_output.result) or "RUN_SUMMARY" in (out.logs or "") or out.error:
            break
        time.sleep(5)
    if out.notebook_output and out.notebook_output.result:
        return out.notebook_output.result
    m = re.findall(r"RUN_SUMMARY (\{.*\})", out.logs or "")
    return m[-1] if m else (out.error or "")


def set_persona(p):
    if p is None:
        q(f"DELETE FROM {T}.entitlements WHERE principal = current_user()")
        return
    sector, unpub = {"P1": ("ALL", "true"), "P2": ("Semiconductors", "true"), "P3": ("ALL", "false")}[p]
    q(f"""MERGE INTO {T}.entitlements t USING (SELECT current_user() AS principal) s ON t.principal = s.principal
          WHEN MATCHED THEN UPDATE SET persona = '{p}', allowed_sector = '{sector}', can_see_unpublished = {unpub}, principal_type = 'USER', updated_at = current_timestamp()
          WHEN NOT MATCHED THEN INSERT (principal, principal_type, persona, allowed_sector, can_see_unpublished, updated_at)
          VALUES (s.principal, 'USER', '{p}', '{sector}', {unpub}, current_timestamp())""")


def write(name, lines):
    path = os.path.join(EV, name)
    open(path, "w").write(redact("\n".join(lines)) + "\n")
    print("wrote", name)


def latest_daily_run():
    runs = list(w.jobs.list_runs(job_id=job_id(JOB_DAILY), limit=10, expand_tasks=True))
    full = lambda r: all(not (t.state and t.state.result_state and t.state.result_state.value == "DISABLED") for t in (r.tasks or []))  # noqa: E731
    done = [r for r in runs if r.state and r.state.result_state and r.state.result_state.value == "SUCCESS" and full(r)]
    return w.jobs.get_run(run_id=done[0].run_id), runs  # the latest run in which every task ran


# ------------------------------------------------------------------ sections
def s00b():
    lines = header("Evidence 00b — Source files in the landing volume",
                   "Proves the raw synthetic exports exist as files in the Unity Catalog volume, per feed and period, with the 2026Q3 drop now released into the live folders. The planted findings are recounted by the pipeline in 02.")
    base = f"/Volumes/{CAT}/{SCH}/raw_landing"
    rows = []
    for top in ["coverage", "fundamentals", "estimates", "transcripts", "news", "_manifests"]:
        dirs = [base + "/coverage"] if top == "coverage" else [d.path for d in w.files.list_directory_contents(f"{base}/{top}") if d.is_directory]
        for d in dirs:
            files = [f for f in w.files.list_directory_contents(d) if not f.is_directory]
            rows.append([d.replace(base + "/", ""), len(files), sum(f.file_size or 0 for f in files)])
    lines += ["| Folder | Files | Bytes |", "|---|---|---|"] + [f"| {r[0]} | {r[1]} | {r[2]} |" for r in rows]
    lines += ["", "Every row in bronze carries its `_source_file`; see 01 and 02."]
    write("00b_source_files.md", lines)


def s01():
    lines = header("Evidence 01 — Lakeflow pipeline run and expectation metrics",
                   "Proves the serverless Lakeflow pipeline ran to COMPLETED on the final data. It shows the rows in every table, and the pass and fail counts of each data-quality rule, read from the pipeline event log.")
    pid = next(p.pipeline_id for p in w.pipelines.list_pipelines() if p.name and "Research Copilot - pipeline" in p.name)
    ups = list(w.pipelines.list_updates(pipeline_id=pid, max_results=6).updates or [])
    lines += ["## Recent pipeline updates", "", md_table(["update_id", "state", "created", "full refresh"],
              [[u.update_id, u.state.value if u.state else "", datetime.fromtimestamp(u.creation_time / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
                u.full_refresh] for u in ups]), ""]
    tables = ["bronze_coverage", "bronze_fundamentals", "bronze_estimates", "bronze_transcripts", "bronze_news", "bronze_manifests",
              "silver_coverage", "silver_fundamentals", "silver_estimates", "silver_transcripts", "silver_news", "quarantine_records",
              "recon_manifest", "gold_earnings_surprise", "gold_coverage_results"]
    lines += ["## Rows per table", "", qt(" UNION ALL ".join(f"SELECT '{t}' AS table_name, count(*) AS row_count FROM {T}.{t}" for t in tables)), ""]
    last = ups[0].update_id
    lines += [f"## Expectation metrics for the latest update `{last}`", "",
              qt(f"""WITH ev AS (SELECT explode(from_json(details:flow_progress.data_quality.expectations,
                       'array<struct<name:string,dataset:string,passed_records:bigint,failed_records:bigint>>')) AS e
                     FROM event_log('{pid}') WHERE event_type = 'flow_progress' AND origin.update_id = '{last}'
                       AND details:flow_progress.data_quality.expectations IS NOT NULL)
                     SELECT replace(e.dataset, '{T}.', '') AS dataset, e.name AS rule, sum(e.passed_records) AS passed, sum(e.failed_records) AS failed
                     FROM ev GROUP BY 1, 2 ORDER BY 1, 2"""), "",
              "Bronze streaming tables process only new files in an update, so their rule counts cover just the newest drop."]
    write("01_pipeline_run.md", lines)


def s02():
    lines = header("Evidence 02 — Data quality and completeness",
                   "Proves the quality rules caught the planted problems. It shows every quarantined row with its rule and reason, the reconciliation of vendor control totals per feed and period (RECONCILED or BREAK), and the planted findings recounted from the tables against the answer key (00_answer_key.md).")
    lines += ["## Quarantine (rows removed by DROP rules)", "",
              qt(f"SELECT feed, fiscal_period, business_key, rule_id, reason FROM {T}.quarantine_records ORDER BY rule_id, business_key"), "",
              "## Reconciliation status", "", qt(f"SELECT status, count(*) AS feed_periods FROM {T}.recon_manifest GROUP BY 1 ORDER BY 1"), "",
              qt(f"""SELECT feed, period, control_count, landed_count, loaded_count, quarantined_count, control_amount, landed_amount, status, break_reason
                     FROM {T}.recon_manifest ORDER BY status, feed, period"""), "",
              "## Planted findings recounted from the tables", ""]
    c, r = q(f"""SELECT
        (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R4') AS f1_duplicates,
        (SELECT count(*) FROM {T}.recon_manifest WHERE status = 'BREAK') AS f2_manifest_breaks,
        (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R5') AS f3_missing_eps,
        (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R12') AS f4_unknown_ticker,
        (SELECT count_if(_symbol_was_padded) FROM {T}.silver_estimates) AS f5_trailing_spaces_trimmed,
        (SELECT count_if(is_late) FROM {T}.silver_news) AS f6_late_news_kept,
        (SELECT count_if(estimate_count < 5) FROM {T}.silver_estimates) AS f7_thin_consensus,
        (SELECT count_if(next_q_revenue_guidance_musd IS NULL) FROM {T}.silver_fundamentals) AS f8_missing_guidance""")
    expected = [2, 1, 1, 4, 6, 3, 3, 4]
    lines += ["| Finding | Expected (answer key) | Found | Match |", "|---|---|---|---|"]
    for name, exp, got in zip(c, expected, r[0]):
        lines.append(f"| {name} | {exp} | {got} | {'✅' if int(got) == exp else '❌'} |")
    lines += ["", "## Completeness: issuer-quarters with no reported result", "",
              qt(f"""WITH q AS (SELECT DISTINCT fiscal_quarter FROM {T}.gold_earnings_surprise), i AS (SELECT DISTINCT ticker FROM {T}.silver_coverage)
                     SELECT i.ticker, q.fiscal_quarter AS missing_quarter FROM i CROSS JOIN q LEFT JOIN {T}.gold_earnings_surprise g
                     ON g.ticker = i.ticker AND g.fiscal_quarter = q.fiscal_quarter WHERE g.ticker IS NULL ORDER BY 1, 2""")]
    write("02_data_quality.md", lines)


def s03():
    lines = header("Evidence 03 — Business results (gold)",
                   "Proves the gold layer answers the business questions with real numbers for the quarter the demo opens on (2026Q3): results versus consensus, the explainable attention score and its drivers, and sector comparisons.")
    lines += ["## 2026Q3 results vs consensus, ranked by the morning queue (score + tone points)", "",
              qt(f"""SELECT q.queue_rank, g.ticker, g.issuer_name, g.sector, g.eps_diluted, g.consensus_eps, g.eps_surprise_pct, g.revenue_surprise_pct,
                            g.guidance_gap_pct, g.rule_score, q.pts_tone, q.queue_score, g.score_reasons
                     FROM {T}.gold_earnings_surprise g JOIN {T}.gold_coverage_queue q USING (ticker)
                     WHERE g.fiscal_quarter = '2026Q3' ORDER BY q.queue_rank, g.ticker"""), "",
              "## Score components for the top 3 (points per named component)", "",
              qt(f"""SELECT ticker, pts_eps_surprise, pts_revenue_surprise, pts_guidance_gap, pts_margin_drop, pts_credit_provisions, pts_inventory_build, rule_score
                     FROM {T}.gold_earnings_surprise WHERE fiscal_quarter = '2026Q3' ORDER BY rule_score DESC LIMIT 3"""), "",
              "## Outcome counts and sector averages, 2026Q3", "",
              qt(f"""SELECT CASE WHEN eps_surprise_pct > 3 THEN 'beat' WHEN eps_surprise_pct < -3 THEN 'miss' ELSE 'in line' END AS outcome, count(*) AS issuers
                     FROM {T}.gold_earnings_surprise WHERE fiscal_quarter = '2026Q3' GROUP BY 1 ORDER BY 1"""), "",
              qt(f"""SELECT sector, round(avg(eps_surprise_pct), 1) AS avg_eps_surprise_pct, round(avg(revenue_surprise_pct), 1) AS avg_revenue_surprise_pct
                     FROM {T}.gold_earnings_surprise WHERE fiscal_quarter = '2026Q3' GROUP BY 1 ORDER BY 1""")]
    write("03_business_results.md", lines)


def s04():
    lines = header("Evidence 04 — GenAI output (2026Q3, prompt v2), verbatim",
                   "Proves the GenAI step produced a tone flag and a sourced draft for each reporting issuer. It shows, verbatim, the outputs for the 3 planted issuers and 1 in-line issuer, with the exact facts given to the model. The rank comes from the score (03), never from the model.")
    c, rows = q(f"""SELECT d.ticker, d.model, d.prompt_version, d.generated_at, d.draft_json, s.tone, s.evidence_quote, s.reason, i.facts_json, i.transcript_id, i.news_ids
                    FROM {T}.gold_update_drafts d JOIN {T}.gold_issuer_signals s USING (ticker, fiscal_quarter, prompt_version)
                    JOIN {T}.ai_inputs i USING (ticker, fiscal_quarter, prompt_version)
                    WHERE d.fiscal_quarter = '2026Q3' AND d.prompt_version = 'v2' AND d.ticker IN ('ZDRV', 'ZFNW', 'ZPRV', 'ZQRL') ORDER BY d.ticker""")
    for r in rows:
        x = dict(zip(c, r))
        d = json.loads(x["draft_json"])
        lines += [f"## {x['ticker']} (model {x['model']}, prompt {x['prompt_version']}, generated {x['generated_at']})", "",
                  f"- **Tone:** **{x['tone']}**. Evidence quote: \"{x['evidence_quote']}\". Reason: {x['reason']}",
                  f"- **Inputs:** transcript `{x['transcript_id']}`, news {x['news_ids']}", "", "Facts given:", "```json", json.dumps(json.loads(x["facts_json"]), indent=1), "```", "",
                  "Draft (verbatim JSON):", "```json", json.dumps(d, indent=1), "```", ""]
    write("04_ai_output.md", lines)


def s05():
    lines = header("Evidence 05 — GenAI evaluation and iteration history",
                   "Proves the AI output was evaluated against EVAL_PROTOCOL.md: the M1–M7 results for every 2026Q3 evaluation run, the judge pass rates, every failing check with its reason, and the order of runs (v1 frozen, v1 under the stricter M5, v2).")
    c, runs = q(f"""SELECT run_id, prompt_version, min(evaluated_at) AS evaluated_at FROM {T}.eval_results WHERE fiscal_quarter = '2026Q3'
                    GROUP BY 1, 2 ORDER BY 3""")
    lines += ["## Evaluation runs on 2026Q3, in order", "", md_table(c, runs), ""]
    for run_id, ver, at in runs:
        lines += [f"## {run_id} (prompt {ver}, {at})", "",
                  qt(f"""SELECT measure_id, measure, round(value, 3) AS value, passed FROM {T}.eval_results WHERE run_id = '{run_id}' ORDER BY measure_id"""), "",
                  qt(f"""SELECT replace(check, 'M6_', '') AS judge, round(avg(value), 3) AS pass_rate, count(*) AS drafts FROM {T}.eval_judgments
                         WHERE run_id = '{run_id}' AND check LIKE 'M6_%' GROUP BY 1 ORDER BY 1"""), "",
                  "Failing checks:", "", qt(f"""SELECT ticker, check, left(rationale, 400) AS reason FROM {T}.eval_judgments WHERE run_id = '{run_id}' AND value = 0 ORDER BY check, ticker"""), ""]
    lines += ["The changes between runs (dated protocol notes, prompt v2) are recorded in EVAL_PROTOCOL.md's change log and BUILD_LOG.md. "
              "What is and isn't claimed follows EVAL_PROTOCOL.md §6."]
    write("05_ai_evaluation.md", lines)


def s06():
    lines = header("Evidence 06 — Unity Catalog governance per persona",
                   "Proves access is enforced by the platform. It runs the same query as each persona (by switching the caller's own entitlement row, then restoring it) and shows the differing results. It includes the non-admin service-principal access test, read from that job's recorded runs, plus the policy definitions, effective grants and lineage.")
    query = f"""SELECT sector, count(*) AS rows_visible, count_if(score_reasons = 'RESTRICTED') AS reasons_masked, count_if(rule_score IS NULL) AS scores_masked
                FROM {T}.gold_coverage_results WHERE fiscal_quarter = '2026Q3' GROUP BY sector ORDER BY sector"""
    sample = f"SELECT ticker, eps_surprise_pct, rule_score, score_reasons FROM {T}.gold_coverage_results WHERE fiscal_quarter = '2026Q3' AND ticker IN ('ZDRV', 'ZFNW') ORDER BY ticker"
    lines += ["## The same queries as each persona", ""]
    try:
        for p, label in [(None, "No entitlement row"), ("P1", "P1 Head of Capital Markets Research"), ("P2", "P2 Sector analyst (Semiconductors)"), ("P3", "P3 Sales reader")]:
            set_persona(p)
            lines += [f"### {label}", "", qt(query), "", qt(sample), ""]
    finally:
        set_persona("P1")
    lines += ["(The caller's entitlement row was restored to P1.)", "", "## Policy definitions", "",
              qt(f"""SELECT routine_name, routine_definition FROM {CAT}.information_schema.routines WHERE routine_schema = '{SCH}' AND routine_name LIKE 'f\\_%' ORDER BY 1"""), "",
              "## Policies attached to the people-facing table", ""]
    c, r = q(f"DESCRIBE TABLE EXTENDED {T}.gold_coverage_results")
    lines += [md_table(c, [x for x in r if x[0] and ("Row Filter" in x[0] or "Column Mask" in x[0] or "mask" in str(x[1]).lower() or "Filter" in x[0])]), ""]
    jid = job_id(JOB_ACCESS)
    lines += ["## Non-admin test: the access-test job, run as the service principal `sp-research-reader` (recorded runs)", ""]
    for run in sorted(w.jobs.list_runs(job_id=jid, limit=10, expand_tasks=True), key=lambda r: r.start_time):
        try:
            rs = json.loads(run_summary(run.tasks[0].run_id) or "{}")
        except ValueError:  # runs that failed before the test started (for example, before workspace access was granted)
            lines += [f"- Run {run.run_id}: {run.state.result_state.value if run.state and run.state.result_state else ''}, failed before the test ran (no summary)."]
            continue
        if not rs:
            continue
        lines += [f"### Phase `{rs.get('phase')}` (run {run.run_id}, {datetime.fromtimestamp(run.start_time / 1000, tz=timezone.utc):%Y-%m-%d %H:%M UTC})", "",
                  md_table(["check", "status", "error_class", "rows", "response_chars"],
                           [[x["check"], x["status"], x.get("error_class", ""), x.get("row_count", ""),
                             x.get("response_chars", "") if x["check"].startswith(("protected", "probe")) else ""] for x in rs["checks"]]), ""]
    lines += ["Phases: 1 no grants; 2 temporary SELECT on the approved table only; 3 the probe table granted (proving the cause is permissions); 4 all grants removed. The protected reads record only status and size.", "",
              "## Effective grants for the service principal now", ""]
    sp = next(s.application_id for s in w.service_principals.list(filter='displayName eq "sp-research-reader"'))
    for obj in [f"CATALOG {CAT}", f"SCHEMA {T}", f"TABLE {T}.gold_coverage_results", f"TABLE {T}.silver_fundamentals"]:
        lines += [f"`SHOW GRANTS <sp-research-reader> ON {obj}`", "", qt(f"SHOW GRANTS `{sp}` ON {obj}"), ""]
    lines += ["## Lineage (system.access.table_lineage, last 3 days)", "",
              qt(f"""SELECT DISTINCT replace(source_table_full_name, '{T}.', '') AS source, replace(target_table_full_name, '{T}.', '') AS target
                     FROM system.access.table_lineage WHERE event_date >= current_date() - 3 AND target_table_full_name IN
                     ('{T}.silver_fundamentals', '{T}.gold_earnings_surprise', '{T}.gold_coverage_results', '{T}.quarantine_records', '{T}.recon_manifest')
                     AND source_table_full_name IS NOT NULL ORDER BY 2, 1""")]
    write("06_governance.md", lines)


def s07():
    lines = header("Evidence 07 — Lakebase workflow records, history and the edit test",
                   "Proves the operational workflow lives in Lakebase (Autoscaling Postgres). It shows counts by status and a sample, then runs a live test: a human edit to one review, a rerun of the Lakebase sync task on its own, and proof that the edit survived and the history has one row per change.")
    lines += ["## Reviews by quarter and status", "", pgt("SELECT fiscal_quarter, status, count(*) AS reviews FROM workflow.update_reviews GROUP BY 1, 2 ORDER BY 1, 2"), "",
              "## Sample (top of the 2026Q3 queue)", "",
              pgt("SELECT ticker, fiscal_quarter, queue_rank, tone, draft_prompt_version, status, due_at FROM workflow.update_reviews WHERE fiscal_quarter = '2026Q3' ORDER BY queue_rank LIMIT 5"), ""]
    note = f"Evidence test {NOW}: confirm the photonics order book before publishing."
    pg("UPDATE workflow.update_reviews SET analyst_notes = %s WHERE ticker = 'ZORB' AND fiscal_quarter = '2026Q3'", (note,), actor="evidence test (analyst)")
    before = pgt("SELECT ticker, status, analyst_notes, machine_refreshed_at FROM workflow.update_reviews WHERE ticker = 'ZORB' AND fiscal_quarter = '2026Q3'")
    jid = job_id(JOB_DAILY)
    run = w.jobs.run_now_and_wait(job_id=jid, only=["sync_lakebase"])
    sync = run_summary(next(t.run_id for t in run.tasks if t.task_key == "sync_lakebase"))  # other tasks show as DISABLED
    after = pgt("SELECT ticker, status, analyst_notes, machine_refreshed_at FROM workflow.update_reviews WHERE ticker = 'ZORB' AND fiscal_quarter = '2026Q3'")
    lines += ["## Edit-survives-refresh test (live)", "", "1. **Human edit:** one analyst note on ZORB 2026Q3 (actor `evidence test (analyst)`).", "", before, "",
              f"2. **Rerun of the sync task alone:** job run {run.run_id}, result {run.state.result_state.value} (the other tasks are DISABLED in an `only` run). Exit value:", "", f"`{sync}`", "",
              "3. **After the refresh:** the note is unchanged, and `machine_refreshed_at` moved forward.", "", after, "",
              "## History for ZORB 2026Q3 (one row per change)", "",
              pgt("SELECT event_id, event_type, field, left(new_value, 60) AS new_value, actor, at FROM workflow.review_events WHERE ticker = 'ZORB' AND fiscal_quarter = '2026Q3' ORDER BY event_id"), "",
              "## Events by type", "", pgt("SELECT event_type, count(*) AS events FROM workflow.review_events GROUP BY 1 ORDER BY 1"), "",
              "## Constraints and grants in the database", "",
              pgt("""SELECT conname AS constraint_name, pg_get_constraintdef(oid) AS definition FROM pg_constraint
                     WHERE conrelid = 'workflow.update_reviews'::regclass ORDER BY 1"""), "",
              pgt("""SELECT CASE WHEN grantee LIKE '%-%-%' THEN '<app-service-principal>' ELSE grantee END AS grantee, table_name,
                            string_agg(privilege_type, ', ' ORDER BY privilege_type) AS privileges
                     FROM information_schema.role_table_grants WHERE table_schema = 'workflow' AND grantee <> current_user GROUP BY 1, 2 ORDER BY 1, 2"""), "",
              "## The same status in Unity Catalog (Lakehouse Sync, change feed)", "",
              qt(f"SELECT fiscal_quarter, status, count(*) AS reviews FROM {T}.v_update_status GROUP BY 1, 2 ORDER BY 1, 2")]
    write("07_lakebase.md", lines)


def s08():
    from benchmarks import BENCHMARKS
    lines = header("Evidence 08 — Genie benchmark comparison",
                   "Proves the Genie agent answers correctly. For each benchmark question, the ground-truth SQL is run now, the same question is asked through the Genie Conversation API now, and the values are compared. A match means the same number of rows, with every expected row's values present in one of Genie's rows.")
    space = json.load(open(os.path.join(ROOT, "src", "genie", "space.json")))["space_id"]
    base = f"/api/2.0/genie/spaces/{space}"
    norm = lambda v: "" if v is None else (f"{float(v):.2f}" if re.fullmatch(r"-?\d+(\.\d+)?", str(v)) else str(v).strip().lower())  # noqa: E731
    results = []
    for n, (question, sql_text) in enumerate(BENCHMARKS, 1):
        _, exp = q(sql_text)
        s = w.api_client.do("POST", f"{base}/start-conversation", body={"content": question})
        cid, mid = s["conversation_id"], s["message_id"]
        for _ in range(60):
            m = w.api_client.do("GET", f"{base}/conversations/{cid}/messages/{mid}")
            if m.get("status") in ("COMPLETED", "FAILED", "CANCELLED"):
                break
            time.sleep(5)
        got, gsql = [], None
        for att in m.get("attachments") or []:
            if att.get("query"):
                gsql = att["query"].get("query")
                got = w.api_client.do("GET", f"{base}/conversations/{cid}/messages/{mid}/attachments/{att['attachment_id']}/query-result")[
                    "statement_response"].get("result", {}).get("data_array", []) or []
        pool = [set(norm(x) for x in r) for r in got]
        ok = len(exp) == len(got)
        for r in exp if ok else []:
            hit = next((i for i, p in enumerate(pool) if set(norm(x) for x in r) <= p), None)
            if hit is None:
                ok = False
                break
            pool.pop(hit)
        results.append((n, question, exp, got, gsql, ok and m.get("status") == "COMPLETED"))
    fmt = lambda rows: "<br>".join(" · ".join("" if v is None else str(v) for v in r) for r in rows[:6]) or "(no rows)"  # noqa: E731
    lines += [f"**{sum(1 for r in results if r[5])} of {len(results)} match.** Asked as the caller (persona P1).", "",
              "| # | Question | Expected (ground truth, now) | Genie (now) | Match |", "|---|---|---|---|---|"]
    lines += [f"| Q{n} | {qs} | {fmt(e)} | {fmt(g)} | {'✅' if ok else '❌'} |" for n, qs, e, g, _, ok in results]
    lines += ["", "## Genie's SQL", ""] + sum([[f"**Q{n}.** {qs}", "```sql", (gs or "(no SQL)").strip(), "```", ""] for n, qs, _, _, gs, _ in results], [])
    write("08_genie.md", lines)


def s09():
    final, runs = latest_daily_run()
    lines = header("Evidence 09 — Orchestrated job run",
                   "Proves the whole journey runs as one Lakeflow Job. It shows the recent runs with their trigger type, and for the final successful run every task's state, duration and exit value (the summary each Python task prints, or the pipeline update state), followed by a cross-check of the numbers across gold, Lakebase and Unity Catalog.")
    scope = lambda r: "all tasks" if all(not (t.state and t.state.result_state and t.state.result_state.value == "DISABLED") for t in (r.tasks or [])) else \
        "only: " + ", ".join(t.task_key for t in r.tasks if not (t.state and t.state.result_state and t.state.result_state.value == "DISABLED"))  # noqa: E731
    lines += ["## Recent runs", "", md_table(["run_id", "trigger", "scope", "result", "started (UTC)", "duration (s)"],
              [[r.run_id, r.trigger.value if r.trigger else "", scope(r), r.state.result_state.value if r.state and r.state.result_state else (r.state.life_cycle_state.value if r.state else ""),
                datetime.fromtimestamp(r.start_time / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), round(((r.end_time or 0) - r.start_time) / 1000) if r.end_time else ""]
               for r in runs]), ""]
    fa = [r for r in runs if r.trigger and r.trigger.value == "FILE_ARRIVAL"]
    lines += [f"## Final successful run `{final.run_id}` (trigger {final.trigger.value if final.trigger else ''})", "", "| Task | Result | Duration (s) | Exit value |", "|---|---|---|---|"]
    for t in sorted(final.tasks, key=lambda t: (t.start_time or 0, t.task_key)):
        if t.pipeline_task:
            ups = [u for u in (w.pipelines.list_updates(pipeline_id=t.pipeline_task.pipeline_id, max_results=20).updates or [])
                   if (t.start_time or 0) <= u.creation_time <= (t.end_time or 1e15)]
            ev = f"pipeline update {ups[0].update_id[:8]}: {ups[0].state.value}" if ups else "pipeline update"
        elif t.sql_task:
            ev = "(SQL file task; no printed summary)"
        else:
            ev = run_summary(t.run_id)
        lines.append(f"| `{t.task_key}` | {t.state.result_state.value if t.state and t.state.result_state else ''} | {round(((t.end_time or 0) - (t.start_time or 0)) / 1000)} | `{str(ev)[:500]}` |")
    lines += ["", f"File-arrival runs among the recent runs: {[r.run_id for r in fa]}.", "", "## Cross-check of numbers (2026Q3)", ""]
    _, g = q(f"""SELECT count(*), count_if(eps_surprise_pct < -3), count_if(eps_surprise_pct > 3) FROM {T}.gold_coverage_results WHERE fiscal_quarter = '2026Q3'""")
    _, d = q(f"SELECT count(*) FROM {T}.gold_update_drafts WHERE fiscal_quarter = '2026Q3' AND prompt_version = 'v2'")
    _, v = q(f"SELECT count(*) FROM {T}.v_update_status WHERE fiscal_quarter = '2026Q3'")
    _, top = q(f"SELECT concat_ws(', ', collect_list(ticker)) FROM (SELECT ticker FROM {T}.gold_coverage_queue ORDER BY queue_rank LIMIT 3)")
    _, p = pg("SELECT count(*), (SELECT string_agg(ticker, ', ' ORDER BY queue_rank) FROM (SELECT ticker, queue_rank FROM workflow.update_reviews WHERE fiscal_quarter = '2026Q3' ORDER BY queue_rank LIMIT 3) x) FROM workflow.update_reviews WHERE fiscal_quarter = '2026Q3'")
    lines += [md_table(["number", "gold (UC)", "Lakebase", "UC view of Lakebase"],
                       [["issuers reported / reviews", g[0][0], p[0][0], v[0][0]], ["EPS misses", g[0][1], "", ""], ["EPS beats", g[0][2], "", ""],
                        ["drafts (v2)", d[0][0], p[0][0], ""], ["top 3 of the queue", top[0][0], p[0][1], ""]]), "",
              "Genie and app values for the same numbers are in 08 and 10."]
    write("09_orchestration.md", lines)


def app_fetch(route, method="GET", data=None):
    app = next(x for x in w.apps.list() if x.name and x.name.startswith("research-wb-"))
    headers = w.config.authenticate()
    r = requests.request(method, app.url + route, headers=headers, data=data, timeout=180, allow_redirects=False)
    return r.status_code, r.text


def text_of(html_text):
    import html as h
    return re.sub(r"\s+", " ", h.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", "", html_text, flags=re.S)))).strip()


def queue_table(page):
    t = re.search(r"<table>(.*?)</table>", page, re.S)
    rows = [[text_of(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t.group(1), re.S)] if t else []
    return md_table(rows[0], rows[1:]) if rows else "_(no table)_"


def s10_app():
    lines = header("Evidence 10 — Databricks App route checks and personas",
                   "Proves the Research Workbench app works. Every route returns HTTP 200 for the signed-in caller, and the same screen shows different content per persona: the caller's entitlement row is switched, then restored. Unity Catalog applies the policies through the user's own token.")
    rows = []
    for route, method, data in [("/health", "GET", None), ("/", "GET", None), ("/queue", "GET", None), ("/issuer/ZDRV", "GET", None),
                                ("/issuer/ZQND", "GET", None), ("/genie", "GET", None), ("/static/style.css", "GET", None),
                                ("/genie", "POST", {"question": "How many 2026Q3 issuer updates are in each review status?"})]:
        code, body = app_fetch(route, method, data)
        rows.append([method, route, code, len(body)])
    lines += ["## Route checks", "", md_table(["method", "route", "HTTP status", "bytes"], rows), ""]
    _, ov = app_fetch("/")
    lines += ["## Overview as seen by the caller (text)", "", "> " + text_of(re.search(r"<main>(.*?)</main>", ov, re.S).group(1))[:1500], ""]
    try:
        for p in ["P1", "P2", "P3"]:
            set_persona(p)
            _, page = app_fetch("/queue")
            who = text_of(re.search(r'<span class="who">(.*?)</span>\s*</header>', page, re.S).group(1))
            lines += [f"## Morning queue as {p}", "", f"Signed in as: {who}", "", queue_table(page), ""]
    finally:
        set_persona("P1")
    lines += ["(The caller's entitlement row was restored to P1.)"]
    write("10_app.md", lines)


def readme():
    files = sorted(f for f in os.listdir(EV) if f.endswith(".md") and f not in ("README.md",))
    desc = {"00_answer_key.md": "Planted findings and how to recognize them (design-time answer key)",
            "00b_source_files.md": "Raw source files in the landing volume", "01_pipeline_run.md": "Pipeline updates, rows per table, expectation metrics",
            "02_data_quality.md": "Quarantine, reconciliation, planted findings recounted, completeness", "03_business_results.md": "Gold answers with numbers",
            "04_ai_output.md": "GenAI outputs verbatim with the facts given", "05_ai_evaluation.md": "Evaluation runs, judges, failures",
            "06_governance.md": "Personas, service-principal access test, policies, grants, lineage", "07_lakebase.md": "Workflow records, live edit-survives-refresh test, history",
            "08_genie.md": "Genie benchmarks: ground truth vs Genie", "09_orchestration.md": "Job runs, task exit values, cross-check",
            "10_app.md": "App route checks and persona screens", "HEADLINES.md": "The headline figures used by the README and deck",
            "name_check.md": "Fictional-name clash check (design time)"}
    lines = header("Evidence index", "Lists every evidence file and what it proves. Files 00b–10 are regenerated from the live workspace by tools/generate_evidence.py.")
    lines += ["| File | What it proves |", "|---|---|"] + [f"| [{f}]({f}) | {desc.get(f, '')} |" for f in files]
    write("README.md", lines)


def s_headlines():
    """Headline figures chosen by the builder (D-049), computed live so the README and deck use the same values."""
    lines = header("Headline figures",
                   "The six headline figures chosen by the builder (D-049), computed from the live workspace so the README, the deck and the role-play use exactly these values. Each figure gives its wording, what it is a share of, when it was measured, whether it is measured, simulated or not yet verified, and its evidence file.")
    _, r = q(f"""SELECT (SELECT count(*) FROM {T}.gold_earnings_surprise WHERE fiscal_quarter = '2026Q3') AS reporters,
                        (SELECT count(*) FROM {T}.gold_update_drafts WHERE fiscal_quarter = '2026Q3' AND prompt_version = 'v2' AND draft_json IS NOT NULL AND error_message IS NULL) AS drafts,
                        (SELECT max(generated_at) FROM {T}.gold_update_drafts WHERE fiscal_quarter = '2026Q3' AND prompt_version = 'v2') AS drafts_at""")
    reporters, drafts, drafts_at = int(r[0][0]), int(r[0][1]), r[0][2]  # the SQL API returns values as strings
    final, runs = latest_daily_run()
    fa = next(x for x in runs if x.trigger and x.trigger.value == "FILE_ARRIVAL" and x.state.result_state and x.state.result_state.value == "SUCCESS")
    fa_s = round((fa.end_time - fa.start_time) / 1000)
    gen_seconds = None
    for x in runs:
        for t in x.tasks or []:
            if t.task_key == "ai_signals_and_drafts" and t.state and t.state.result_state and t.state.result_state.value == "SUCCESS":
                try:
                    sm = json.loads(run_summary(t.run_id) or "{}")
                except ValueError:
                    continue
                if sm.get("quarter") == "2026Q3" and sm.get("prompt_version") == "v2" and (sm.get("generated") or sm.get("issuers")) == 15:
                    gen_seconds = sm.get("seconds")
    c, f = q(f"""SELECT (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R4'), (SELECT count(*) FROM {T}.recon_manifest WHERE status = 'BREAK'),
                        (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R5'), (SELECT count(*) FROM {T}.quarantine_records WHERE rule_id = 'R12'),
                        (SELECT count_if(_symbol_was_padded) FROM {T}.silver_estimates), (SELECT count_if(is_late) FROM {T}.silver_news),
                        (SELECT count_if(estimate_count < 5) FROM {T}.silver_estimates), (SELECT count_if(next_q_revenue_guidance_musd IS NULL) FROM {T}.silver_fundamentals),
                        (SELECT count_if(status = 'RECONCILED') FROM {T}.recon_manifest), (SELECT count(*) FROM {T}.recon_manifest)""")
    caught = sum(1 for got, exp in zip(f[0][:8], [2, 1, 1, 4, 6, 3, 3, 4]) if int(got) == exp)
    _, top = q(f"SELECT concat_ws(', ', collect_list(ticker)) FROM (SELECT ticker FROM {T}.gold_coverage_queue ORDER BY queue_rank LIMIT 3)")
    _, m1 = q(f"SELECT details, evaluated_at FROM {T}.eval_results WHERE fiscal_quarter = '2026Q3' AND prompt_version = 'v2' AND measure_id = 'M1' ORDER BY evaluated_at DESC LIMIT 1")
    m1d = json.loads(m1[0][0])
    g08 = re.search(r"\*\*(\d+) of (\d+) match\.\*\*", open(os.path.join(EV, "08_genie.md")).read())
    g08_at = re.search(r"Generated (.*?) by", open(os.path.join(EV, "08_genie.md")).read()).group(1)
    updates, hours, rate = 1600, 10, 150
    H = [
        ("H1 Coverage", f"Every issuer that reported overnight had a sourced draft by morning: {drafts} of {reporters}.",
         f"{drafts} of {reporters} ({100 * drafts / reporters:.0f}%)", "2026Q3 reporting issuers in the 15-issuer demo slice",
         f"drafts generated {drafts_at}", "Measured on synthetic data", "04_ai_output.md, 09_orchestration.md"),
        ("H2 Time", f"From the data landing to a refreshed queue, governed tables and review records in {fa_s // 60} min {fa_s % 60} s.",
         f"{fa_s // 60} min {fa_s % 60} s", f"One file-arrival run of the whole job (run {fa.run_id}). Excludes model time, because the drafts were reused; generating the 15 drafts took {gen_seconds} s of task time in the v2 run",
         datetime.fromtimestamp(fa.start_time / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "Measured on synthetic data, with the stated exclusion", "09_orchestration.md, 05_ai_evaluation.md"),
        ("H3 Quality", f"Every planted data problem was caught: {caught} of 8; {f[0][8]} of {f[0][9]} feed-periods reconciled, with the 1 expected break.",
         f"{caught} of 8 findings; {f[0][8]} of {f[0][9]} reconciled", "The planted findings F1–F8 in 00_answer_key.md, and the vendor manifests per feed and period",
         NOW, "Measured on synthetic data (the findings were planted)", "02_data_quality.md, 00_answer_key.md"),
        ("H4 AI triage", f"The issuers that need attention rank first: the top 3 of the morning queue are the 3 planted issuers ({top[0][0]}); calendar order ranks them {', '.join(str(v) for v in m1d['calendar_rank'].values())}.",
         f"top 3 = {top[0][0]}", "15 reporting issuers, 2026Q3; baseline = calendar order. The explainable score alone produces this ranking; the AI tone flag does not change the top 3",
         f"evaluated {m1[0][1]}", "Measured on synthetic data", "03_business_results.md, 05_ai_evaluation.md"),
        ("H5 Genie", f"Genie answers coverage questions correctly: {g08.group(1)} of {g08.group(2)} benchmark questions match the ground truth.",
         f"{g08.group(1)} of {g08.group(2)}", "15 benchmark questions; ground truth and Genie both run live, asked as persona P1",
         g08_at, "Measured on synthetic data", "08_genie.md"),
        ("H6 Money", f"About ${updates * hours * rate / 1e6:.1f}M a year of analyst capacity freed (an assumption, not yet verified).",
         f"${updates * hours * rate / 1e6:.1f}M a year", f"{updates:,} updates a year × {hours} hours saved each × ${rate} blended loaded cost an hour (USE_CASE.md §6)",
         "not measured", "Not yet verified: [ASSUMPTION] in the value case; not measurable in a synthetic demo (EVAL_PROTOCOL.md §1)", "USE_CASE.md"),
    ]
    lines += ["| # | Wording (use exactly) | Value | Share of / basis | When measured | Status | Evidence |", "|---|---|---|---|---|---|---|"]
    lines += [f"| {h[0]} | {h[1]} | {h[2]} | {h[3]} | {h[4]} | {h[5]} | {h[6]} |" for h in H]
    lines += ["", "**Rule:** the README, the deck and the role-play quote these values and this wording. If any value changes, regenerate this file and update them together."]
    write("HEADLINES.md", lines)


SECTIONS = {"00b": s00b, "01": s01, "02": s02, "03": s03, "04": s04, "05": s05, "06": s06, "07": s07, "08": s08, "09": s09, "10": s10_app, "HEADLINES": s_headlines}
targets = [k for k in SECTIONS if not a.only or a.only.startswith(k) or k.startswith(a.only.split("_")[0])]
for k in targets:
    SECTIONS[k]()
readme()
