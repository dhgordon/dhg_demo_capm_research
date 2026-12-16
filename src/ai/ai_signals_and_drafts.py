"""GenAI step (D-028, D-040): for every issuer reporting in the target quarter, a tone flag and a sourced draft.

Inputs follow the timing rule (EVAL_PROTOCOL.md §4): consensus as of the day before the report, that report's
financials and transcript, and news published before 07:00 the morning after the report.
Writes (MERGE on ticker, fiscal_quarter, prompt_version, so reruns don't duplicate and versions are kept):
  research.ai_inputs, research.gold_issuer_signals, research.gold_update_drafts
and (re)creates the view research.gold_coverage_queue. Prints RUN_SUMMARY <json>.
"""
import argparse
import json
import os
import sys
import time

from pyspark.sql import SparkSession

try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
except NameError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
import prompts as P  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--catalog", default="capm_research_copilot_catalog")
ap.add_argument("--schema", default="research")
ap.add_argument("--model", default="databricks-gpt-5-4")
ap.add_argument("--quarter", default="latest")
ap.add_argument("--regenerate", default="false")  # D-047: generate once per issuer x quarter x prompt version unless forced
a = ap.parse_args()
spark = SparkSession.builder.getOrCreate()
T = f"{a.catalog}.{a.schema}"
t0 = time.time()
quarter = a.quarter if a.quarter != "latest" else spark.sql(f"SELECT max(fiscal_quarter) q FROM {T}.gold_earnings_surprise").first()["q"]

IN_SCHEMA_COLS = ["ticker", "fiscal_quarter", "issuer_name", "sector", "report_date", "facts_json", "transcript_id", "transcript", "news_ids", "news_text"]
FACT_COLS = ["report_date", "revenue_musd", "consensus_revenue_musd", "revenue_surprise_pct", "eps_diluted", "consensus_eps",
             "eps_surprise_pct", "next_q_revenue_guidance_musd", "consensus_next_q_revenue_musd", "guidance_gap_pct",
             "estimate_count", "gross_margin_pct", "prev_gross_margin_pct", "gross_margin_change_bps",
             "provision_credit_losses_musd", "prev_provision_musd", "provision_change_pct", "net_charge_off_ratio_pct",
             "prev_nco_ratio_pct", "comparable_sales_growth_pct", "prev_comparable_sales_pct", "inventory_yoy_pct"]
rows = spark.sql(f"""
  SELECT g.*, t.body AS transcript
  FROM {T}.gold_earnings_surprise g
  JOIN {T}.silver_transcripts t ON t.ticker = g.ticker AND t.fiscal_quarter = g.fiscal_quarter AND t.transcript_type = 'full'
  WHERE g.fiscal_quarter = '{quarter}'""").collect()
news = spark.sql(f"""
  SELECT g.ticker, n.news_id, n.published_at, n.headline, n.body
  FROM {T}.gold_earnings_surprise g JOIN {T}.silver_news n ON n.ticker = g.ticker
  WHERE g.fiscal_quarter = '{quarter}'
    AND n.published_at < timestampadd(HOUR, 31, CAST(g.report_date AS TIMESTAMP))   -- before 07:00 the next morning
  ORDER BY n.published_at DESC""").collect()
news_by = {}
for n in news:
    news_by.setdefault(n["ticker"], [])
    if len(news_by[n["ticker"]]) < 6:
        news_by[n["ticker"]].append(n)

existing = set()
if a.regenerate.lower() != "true" and spark.catalog.tableExists(f"{T}.gold_update_drafts"):
    existing = {x["ticker"] for x in spark.sql(f"""
        SELECT d.ticker FROM {T}.gold_update_drafts d JOIN {T}.gold_issuer_signals s USING (ticker, fiscal_quarter, prompt_version)
        WHERE d.fiscal_quarter = '{quarter}' AND d.prompt_version = '{P.PROMPT_VERSION}'
          AND d.draft_json IS NOT NULL AND d.error_message IS NULL AND s.tone IS NOT NULL AND s.error_message IS NULL""").collect()}
rows = [r for r in rows if r["ticker"] not in existing]
inputs = []
for r in rows:
    facts = {f"F.{c}": (str(r[c]) if c == "report_date" else float(r[c])) for c in FACT_COLS if r[c] is not None}
    tid = f"T.{r['ticker']}_{quarter}"
    news_txt = "\n".join(f"[{n['news_id']}] {n['published_at']}: {n['headline']}. {n['body']}" for n in news_by.get(r["ticker"], [])) or "(none)"
    inputs.append({"ticker": r["ticker"], "fiscal_quarter": quarter, "issuer_name": r["issuer_name"], "sector": r["sector"],
                   "report_date": str(r["report_date"]), "facts_json": json.dumps(facts), "transcript_id": tid,
                   "transcript": r["transcript"], "news_ids": [n["news_id"] for n in news_by.get(r["ticker"], [])],
                   "news_text": news_txt,
                   "tone_prompt": P.TONE_PROMPT.format(rules=P.TONE_RULES, transcript_id=tid, transcript=r["transcript"])})
IN_SCHEMA = "ticker string, fiscal_quarter string, issuer_name string, sector string, report_date string, facts_json string, transcript_id string, transcript string, news_ids array<string>, news_text string"
spark.createDataFrame([{k: i[k] for k in IN_SCHEMA_COLS} | {"tone_prompt": i["tone_prompt"]} for i in inputs], IN_SCHEMA + ", tone_prompt string").createOrReplaceTempView("v_inputs")

tone_rows, draft_rows = [], []
if inputs:
    esc = lambda s: s.replace("\\", "\\\\").replace("'", "\\'")  # noqa: E731
    tone_rf, draft_rf = esc(P.response_format("tone", P.TONE_SCHEMA)), esc(P.response_format("draft", P.DRAFT_SCHEMA))
    spark.sql(f"""
      CREATE OR REPLACE TEMP VIEW v_tone AS
      SELECT *, ai_query('{a.model}', tone_prompt, responseFormat => '{tone_rf}',
                         modelParameters => named_struct('temperature', CAST(0.0 AS DOUBLE)), failOnError => false) AS tone_raw
      FROM v_inputs""")
    tone_rows = spark.sql("SELECT ticker, tone_raw.result AS tone_json, tone_raw.errorMessage AS tone_error FROM v_tone").collect()
    tone_by = {t["ticker"]: t for t in tone_rows}

    for i in inputs:
        tj = json.loads(tone_by[i["ticker"]]["tone_json"]) if tone_by[i["ticker"]]["tone_json"] else {}
        facts_txt = "\n".join(f"{k}: {v}" for k, v in json.loads(i["facts_json"]).items())
        i["tone"] = tj.get("tone")
        i["draft_prompt"] = P.DRAFT_PROMPT.format(issuer_name=i["issuer_name"], ticker=i["ticker"], sector=i["sector"],
                                                  quarter=quarter, report_date=i["report_date"], rules=P.RULES, facts=facts_txt,
                                                  tone=f"{tj.get('tone', 'unknown')}: {tj.get('reason', '')}",
                                                  news=i["news_text"], transcript_id=i["transcript_id"], transcript=i["transcript"])
    spark.createDataFrame([{k: i[k] for k in IN_SCHEMA_COLS} | {"tone": i["tone"], "draft_prompt": i["draft_prompt"]} for i in inputs], IN_SCHEMA + ", tone string, draft_prompt string").createOrReplaceTempView("v_inputs2")
    spark.sql(f"""
      CREATE OR REPLACE TEMP VIEW v_draft AS
      SELECT *, ai_query('{a.model}', draft_prompt, responseFormat => '{draft_rf}',
                         modelParameters => named_struct('temperature', CAST(0.0 AS DOUBLE)), failOnError => false) AS draft_raw
      FROM v_inputs2""")
    draft_df = spark.sql("SELECT ticker, fiscal_quarter, draft_raw.result AS draft_json, draft_raw.errorMessage AS draft_error FROM v_draft")
    draft_rows = draft_df.collect()

    meta = f"'{a.model}' AS model, '{P.PROMPT_VERSION}' AS prompt_version, current_timestamp() AS generated_at"
    spark.createDataFrame([{"ticker": i["ticker"], "fiscal_quarter": quarter, "facts_json": i["facts_json"],
                            "transcript_id": i["transcript_id"], "news_ids": i["news_ids"],
                            "tone_prompt": P.TONE_PROMPT.format(rules=P.TONE_RULES, transcript_id=i["transcript_id"], transcript="<transcript>"),
                            "draft_prompt_template": P.DRAFT_PROMPT[:400]} for i in inputs], "ticker string, fiscal_quarter string, facts_json string, transcript_id string, news_ids array<string>, tone_prompt string, draft_prompt_template string").createOrReplaceTempView("v_in_store")
    spark.createDataFrame([{"ticker": t["ticker"], "tone_json": t["tone_json"], "tone_error": t["tone_error"]} for t in tone_rows], "ticker string, tone_json string, tone_error string").createOrReplaceTempView("v_tone_store")
    spark.createDataFrame([{"ticker": d["ticker"], "draft_json": d["draft_json"], "draft_error": d["draft_error"]} for d in draft_rows], "ticker string, draft_json string, draft_error string").createOrReplaceTempView("v_draft_store")

    spark.sql(f"""CREATE TABLE IF NOT EXISTS {T}.ai_inputs (ticker STRING, fiscal_quarter STRING, prompt_version STRING, model STRING,
      facts_json STRING, transcript_id STRING, news_ids ARRAY<STRING>, generated_at TIMESTAMP)
      COMMENT 'Exact inputs given to the GenAI step per issuer and prompt version (timing rule: EVAL_PROTOCOL.md §4). Synthetic data.'""")
    spark.sql(f"""CREATE TABLE IF NOT EXISTS {T}.gold_issuer_signals (ticker STRING, fiscal_quarter STRING, prompt_version STRING, model STRING,
      tone STRING, evidence_quote STRING, reason STRING, tone_json STRING, error_message STRING, generated_at TIMESTAMP)
      COMMENT 'GenAI tone flag per issuer x quarter x prompt version, with a verbatim evidence quote. UNPUBLISHED research. Synthetic data.'""")
    spark.sql(f"""CREATE TABLE IF NOT EXISTS {T}.gold_update_drafts (ticker STRING, fiscal_quarter STRING, prompt_version STRING, model STRING,
      draft_json STRING, summary STRING, next_action STRING, error_message STRING, generated_at TIMESTAMP)
      COMMENT 'GenAI sourced draft issuer update per issuer x quarter x prompt version. UNPUBLISHED until approved by an analyst. Synthetic data.'""")
    spark.sql(f"""MERGE INTO {T}.ai_inputs t USING (SELECT ticker, '{quarter}' AS fiscal_quarter, facts_json, transcript_id, news_ids, {meta} FROM v_in_store) s
      ON t.ticker = s.ticker AND t.fiscal_quarter = s.fiscal_quarter AND t.prompt_version = s.prompt_version
      WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")
    spark.sql(f"""MERGE INTO {T}.gold_issuer_signals t USING (
        SELECT ticker, '{quarter}' AS fiscal_quarter, '{P.PROMPT_VERSION}' AS prompt_version, '{a.model}' AS model,
               get_json_object(tone_json, '$.tone') AS tone, get_json_object(tone_json, '$.evidence_quote') AS evidence_quote,
               get_json_object(tone_json, '$.reason') AS reason, tone_json, tone_error AS error_message, current_timestamp() AS generated_at
        FROM v_tone_store) s
      ON t.ticker = s.ticker AND t.fiscal_quarter = s.fiscal_quarter AND t.prompt_version = s.prompt_version
      WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")
    spark.sql(f"""MERGE INTO {T}.gold_update_drafts t USING (
        SELECT ticker, '{quarter}' AS fiscal_quarter, '{P.PROMPT_VERSION}' AS prompt_version, '{a.model}' AS model, draft_json,
               get_json_object(draft_json, '$.summary') AS summary, get_json_object(draft_json, '$.next_action.action') AS next_action,
               draft_error AS error_message, current_timestamp() AS generated_at
        FROM v_draft_store) s
      ON t.ticker = s.ticker AND t.fiscal_quarter = s.fiscal_quarter AND t.prompt_version = s.prompt_version
      WHEN MATCHED THEN UPDATE SET * WHEN NOT MATCHED THEN INSERT *""")

# Morning queue: rank comes from the explainable score only; the tone flag enters as one named component.
spark.sql(f"""CREATE OR REPLACE VIEW {T}.gold_coverage_queue
  COMMENT 'Morning queue for the latest quarter: rule score plus a named tone component (cautious 3 pts, negative 5 pts), ranked. UNPUBLISHED. Synthetic data.'
  AS WITH latest AS (
    SELECT * FROM {T}.gold_issuer_signals QUALIFY row_number() OVER (PARTITION BY ticker, fiscal_quarter ORDER BY generated_at DESC) = 1)
  SELECT g.ticker, g.issuer_name, g.sector, g.fiscal_quarter, g.report_date, g.rule_score, g.score_drivers,
         s.tone, CASE s.tone WHEN 'negative' THEN 5.0 WHEN 'cautious' THEN 3.0 ELSE 0.0 END AS pts_tone,
         g.rule_score + CASE s.tone WHEN 'negative' THEN 5.0 WHEN 'cautious' THEN 3.0 ELSE 0.0 END AS queue_score,
         rank() OVER (PARTITION BY g.fiscal_quarter ORDER BY g.rule_score + CASE s.tone WHEN 'negative' THEN 5.0 WHEN 'cautious' THEN 3.0 ELSE 0.0 END DESC) AS queue_rank,
         s.prompt_version
  FROM {T}.gold_earnings_surprise g LEFT JOIN latest s ON s.ticker = g.ticker AND s.fiscal_quarter = g.fiscal_quarter
  WHERE g.fiscal_quarter = (SELECT max(fiscal_quarter) FROM {T}.gold_earnings_surprise)""")

summary = {"task": "ai_signals_and_drafts", "quarter": quarter, "model": a.model, "prompt_version": P.PROMPT_VERSION,
           "generated": len(inputs), "reused_existing": len(existing), "tone_errors": sum(1 for t in tone_rows if t["tone_error"]),
           "draft_errors": sum(1 for d in draft_rows if d["draft_error"]),
           "tones": {t["ticker"]: (json.loads(t["tone_json"]).get("tone") if t["tone_json"] else None) for t in tone_rows},
           "seconds": round(time.time() - t0, 1)}
print("RUN_SUMMARY " + json.dumps(summary))
if summary["draft_errors"] or summary["tone_errors"]:
    raise SystemExit("Some AI calls failed; see RUN_SUMMARY and the error_message columns.")
