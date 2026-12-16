"""Evaluate the GenAI step against EVAL_PROTOCOL.md (D-029, D-030, D-040). Run as a job task.

Measures:
  M1 queue ranks of the planted issuers vs the calendar-order baseline
  M2 ZPRV tone flag vs the numbers-only baseline
  M3 negative flags among the 12 in-line issuers
  M4 numeric accuracy of drafts vs gold facts
  M5 sourcing: every claim cites a valid source; quotes are verbatim
  M6 MLflow GenAI judges (4 Guidelines), judge model from a different family than the generator
  M7 time from the last raw file landing to drafts ready (descriptive)
Writes research.eval_results (one row per run x measure) and research.eval_judgments (one row per run x issuer x check).
Prints RUN_SUMMARY <json>. M1–M3 pass marks are defined for the evaluation quarter 2026Q3, where the planted signals live.
"""
import argparse
import json
import os
import re
import sys
import uuid
from datetime import datetime, timezone

from pyspark.sql import SparkSession

ap = argparse.ArgumentParser()
ap.add_argument("--catalog", default="capm_research_copilot_catalog")
ap.add_argument("--schema", default="research")
ap.add_argument("--quarter", default="latest")
ap.add_argument("--prompt_version", default="v1")
ap.add_argument("--judge_model", default="databricks-claude-opus-5-5")
ap.add_argument("--label", default="")
ap.add_argument("--eval_quarter", default="2026Q3")  # EVAL_PROTOCOL.md §3: the evaluation set is 2026Q3
ap.add_argument("--force", default="false")  # D-047: evaluate once per quarter x prompt version unless forced
a = ap.parse_args()
spark = SparkSession.builder.getOrCreate()
T = f"{a.catalog}.{a.schema}"
quarter = a.quarter if a.quarter != "latest" else spark.sql(f"SELECT max(fiscal_quarter) q FROM {T}.gold_earnings_surprise").first()["q"]
run_id = f"eval-{quarter}-{a.prompt_version}-{uuid.uuid4().hex[:8]}"
def skip_reason():
    """D-047: evaluate once per quarter x prompt version, and only the protocol's evaluation quarter, unless forced.
    Returns a reason to skip, or None. (A task must not call sys.exit: the platform treats SystemExit as a failure.)"""
    if a.force.lower() == "true":
        return None
    if quarter != a.eval_quarter:
        return f"protocol evaluates {a.eval_quarter} only; latest quarter is {quarter}"
    if spark.catalog.tableExists(f"{T}.eval_results") and spark.sql(f"SELECT 1 FROM {T}.eval_results WHERE fiscal_quarter = '{quarter}' AND prompt_version = '{a.prompt_version}' LIMIT 1").count():
        return f"{quarter} {a.prompt_version} already evaluated (results are append-only; use --force to re-evaluate)"
    return None


def evaluate():
    PLANTED = ["ZDRV", "ZFNW", "ZPRV"]

    g = {r["ticker"]: r.asDict() for r in spark.sql(f"SELECT * FROM {T}.gold_earnings_surprise WHERE fiscal_quarter = '{quarter}'").collect()}
    sig = {r["ticker"]: r.asDict() for r in spark.sql(f"SELECT * FROM {T}.gold_issuer_signals WHERE fiscal_quarter = '{quarter}' AND prompt_version = '{a.prompt_version}'").collect()}
    dr = {r["ticker"]: r.asDict() for r in spark.sql(f"SELECT * FROM {T}.gold_update_drafts WHERE fiscal_quarter = '{quarter}' AND prompt_version = '{a.prompt_version}'").collect()}
    inp = {r["ticker"]: r.asDict() for r in spark.sql(f"SELECT * FROM {T}.ai_inputs WHERE fiscal_quarter = '{quarter}' AND prompt_version = '{a.prompt_version}'").collect()}
    tr = {r["ticker"]: r["body"] for r in spark.sql(f"SELECT ticker, body FROM {T}.silver_transcripts WHERE fiscal_quarter = '{quarter}' AND transcript_type = 'full'").collect()}
    news = {r["news_id"]: f"{r['headline']}. {r['body']}" for r in spark.sql(f"SELECT news_id, headline, body FROM {T}.silver_news").collect()}
    tickers = sorted(dr)
    measures, judgments = [], []


    def measure(mid, name, value, passed, details):
        measures.append({"measure_id": mid, "measure": name, "value": None if value is None else float(value),
                         "passed": passed, "details": json.dumps(details, default=str)})


    # ---- M1: queue rank (rule score + named tone component) vs calendar-order baseline
    tone_pts = lambda t: 5.0 if t == "negative" else 3.0 if t == "cautious" else 0.0  # noqa: E731
    qscore = {t: float(g[t]["rule_score"]) + tone_pts(sig.get(t, {}).get("tone")) for t in g}
    ai_rank = {t: 1 + sum(1 for u in qscore if qscore[u] > qscore[t]) for t in qscore}
    cal = sorted(g, key=lambda t: (g[t]["report_date"], t))
    cal_rank = {t: i + 1 for i, t in enumerate(cal)}
    m1 = {"queue_rank": {t: ai_rank[t] for t in PLANTED if t in ai_rank}, "calendar_rank": {t: cal_rank[t] for t in PLANTED if t in cal_rank}}
    m1_pass = all(ai_rank.get(t, 99) <= 3 for t in PLANTED) and sum(ai_rank.get(t, 99) for t in PLANTED) < sum(cal_rank.get(t, 99) for t in PLANTED)
    measure("M1", "planted issuers in top 3 of the queue, better than calendar order", sum(1 for t in PLANTED if ai_rank.get(t, 99) <= 3), m1_pass, m1)

    # ---- M2 / M3: tone vs the numbers-only baseline
    baseline_tone = lambda t: "positive" if (g[t]["eps_surprise_pct"] or 0) > 3 else "negative" if (g[t]["eps_surprise_pct"] or 0) < -3 else "neutral"  # noqa: E731
    m2_ai, m2_base = sig.get("ZPRV", {}).get("tone"), baseline_tone("ZPRV") if "ZPRV" in g else None
    measure("M2", "ZPRV flagged cautious or negative (baseline: numbers only)", None, m2_ai in ("cautious", "negative"),
            {"ai_tone": m2_ai, "baseline_tone": m2_base})
    inline = [t for t in g if t not in PLANTED]
    neg = [t for t in inline if sig.get(t, {}).get("tone") == "negative"]
    measure("M3", "in-line issuers flagged negative (at most 1 of 12)", len(neg), len(neg) <= 1,
            {"negative": neg, "all_tones": {t: sig.get(t, {}).get("tone") for t in inline}})

    # ---- M4 numeric accuracy and M5 sourcing (automatic checks)
    NUM = re.compile(r"(?<![A-Za-z0-9\-])[-−]?\$?\d[\d,]*(?:\.\d+)?%?(?![A-Za-z0-9])")  # skips ID digits such as N-000136
    norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip().lower()  # noqa: E731


    def allowed_numbers(facts):
        vals = set()
        for k, v in facts.items():
            if isinstance(v, float):
                for x in (abs(v), abs(v) / 1000 if "musd" in k else None):
                    if x is not None:
                        vals.update({round(x, 2), round(x, 1), round(x, 0)})
        return vals


    def check_numbers(texts, facts):
        allowed, found, bad = allowed_numbers(facts), 0, []
        for txt in texts:
            for tok in NUM.findall(txt or ""):
                raw = tok.replace("$", "").replace("%", "").replace(",", "").replace("−", "-")
                try:
                    x = abs(float(raw))
                except ValueError:
                    continue
                if "%" not in tok and "$" not in tok and float(x).is_integer() and (x <= 12 or 2020 <= x <= 2030):
                    continue  # small counts, ordinals and years are not financial figures
                found += 1
                if not any(abs(x - y) <= 0.0051 for y in allowed):  # allowed already holds each fact at 0, 1 and 2 decimals
                    bad.append(tok)
        return found, bad


    tot_nums = tot_bad = 0
    planted_ok, src_ok_all = True, True
    per_row = {}
    for t in tickers:
        d = json.loads(dr[t]["draft_json"]) if dr[t]["draft_json"] else {}
        facts = json.loads(inp[t]["facts_json"]) if t in inp else {}
        valid_ids = set(facts) | {inp[t]["transcript_id"]} | set(inp[t]["news_ids"] or []) if t in inp else set()
        texts = [d.get("summary", "")] + [x.get("statement", "") for x in d.get("results_vs_consensus", [])] + \
                [x.get("risk", "") for x in d.get("risks", [])] + [d.get("next_action", {}).get("action", ""), d.get("next_action", {}).get("rationale", "")]
        n, bad = check_numbers(texts, facts)
        tot_nums += n
        tot_bad += len(bad)
        if t in PLANTED and bad:
            planted_ok = False
        claims = [x.get("source_ids", []) for x in d.get("results_vs_consensus", [])] + [x.get("source_ids", []) for x in d.get("risks", [])] + \
                 [d.get("next_action", {}).get("source_ids", [])] + [[x.get("source_id", "")] for x in d.get("key_themes", [])]
        unsourced = sum(1 for c in claims if not c)
        invalid_ids = sorted({i for c in claims for i in c if i not in valid_ids})
        # stricter M5 (D-042): every source ID written anywhere in draft or tone text must resolve
        text_blob = json.dumps(d) + " " + (sig.get(t, {}).get("reason") or "")
        ids_in_text = set(re.findall(r"\bF\.[a-z_]+|\bT\.[A-Z]+_\d{4}Q\d|\bN-\d{6}", text_blob))
        invalid_ids = sorted(set(invalid_ids) | {i for i in ids_in_text if i not in valid_ids})
        ids_in_tone_reason = sorted(set(re.findall(r"\bF\.[a-z_]+|\bT\.[A-Z]+_\d{4}Q\d|\bN-\d{6}", sig.get(t, {}).get("reason") or "")))
        body = norm(tr.get(t, ""))
        bad_quotes = [x.get("quote", "")[:80] for x in d.get("key_themes", []) if norm(x.get("quote", "")) not in body]
        tone_quote_ok = norm(sig.get(t, {}).get("evidence_quote") or "") in body
        src_ok = bool(d) and unsourced == 0 and not invalid_ids and not bad_quotes and tone_quote_ok
        src_ok_all &= src_ok
        per_row[t] = {"numbers_checked": n, "numbers_not_in_facts": bad, "claims": len(claims), "unsourced_claims": unsourced,
                      "invalid_source_ids": invalid_ids, "non_verbatim_quotes": bad_quotes, "tone_quote_verbatim": tone_quote_ok, "ids_in_tone_reason": ids_in_tone_reason}
        judgments.append({"ticker": t, "check": "M4_numeric_accuracy", "value": 1.0 if not bad else 0.0, "rationale": json.dumps({"checked": n, "not_in_facts": bad})})
        judgments.append({"ticker": t, "check": "M5_sourcing", "value": 1.0 if src_ok else 0.0, "rationale": json.dumps(per_row[t])})
    acc = 1.0 if tot_nums == 0 else 1 - tot_bad / tot_nums
    measure("M4", "numbers in drafts that match gold facts", acc, planted_ok and acc >= 0.98,
            {"numbers_checked": tot_nums, "not_in_facts": tot_bad, "planted_drafts_all_correct": planted_ok})
    ok_rows = [t for t in tickers if per_row[t]["unsourced_claims"] == 0 and not per_row[t]["invalid_source_ids"]
               and not per_row[t]["non_verbatim_quotes"] and per_row[t]["tone_quote_verbatim"]]
    measure("M5", "every claim sourced, IDs valid, quotes verbatim", len(ok_rows) / max(1, len(tickers)),
            src_ok_all, {"per_issuer": per_row})

    # ---- M6: MLflow GenAI judges (Guidelines), limited concurrency
    os.environ.setdefault("MLFLOW_GENAI_EVAL_MAX_WORKERS", "2")
    import mlflow  # noqa: E402
    from mlflow.genai.scorers import Guidelines  # noqa: E402

    mlflow.set_tracking_uri("databricks")
    user = spark.sql("SELECT current_user() AS u").first()["u"]
    mlflow.set_experiment(f"/Users/{user}/capm_research_copilot_eval")
    jm = f"databricks:/{a.judge_model}"
    GUIDELINES = {
        "grounded": "Every factual statement in the response about the issuer's results, metrics, management statements or news must be supported by the facts, transcript or news in the request. Any unsupported factual statement fails.",
        "no_invented_data": "The response must not contain any person's name, amount, percentage, date or document that does not appear in the request.",
        "actionable_next_step": "The response's next_action must be a concrete, specific step an equity analyst could take before publishing, such as a precise question for management or a specific figure to verify, tied to this issuer's results. Generic advice fails.",
        "hedged_inference": "Wherever the response explains causes or implications that the request does not state directly, it must label them as likely or possible rather than state them as fact.",
    }
    scorers = [Guidelines(name=k, guidelines=v, model=jm) for k, v in GUIDELINES.items()]
    data = []
    for t in tickers:
        # the judges see the same inputs the generator saw: identifiers, quarter, tone flag, facts, transcript (with its ID) and news
        data.append({"inputs": {"ticker": t, "issuer_name": g[t]["issuer_name"], "quarter": quarter, "report_date": str(g[t]["report_date"]),
                                "management_tone_input": {"tone": sig.get(t, {}).get("tone"), "reason": sig.get(t, {}).get("reason")},
                                "facts": json.loads(inp[t]["facts_json"]), "transcript_id": inp[t]["transcript_id"],
                                "transcript": tr.get(t, ""), "news": {i: news.get(i, "") for i in (inp[t]["news_ids"] or [])}},
                     "outputs": json.loads(dr[t]["draft_json"]) if dr[t]["draft_json"] else {}})
    with mlflow.start_run(run_name=f"{run_id}{('-' + a.label) if a.label else ''}") as run:
        mlflow.log_params({"quarter": quarter, "prompt_version": a.prompt_version, "judge_model": a.judge_model,
                           "draft_model": next(iter(dr.values()))["model"] if dr else None})
        res = mlflow.genai.evaluate(data=data, scorers=scorers)
        traces = mlflow.search_traces(run_id=res.run_id)
    judge_scores = {k: [] for k in GUIDELINES}
    debug = {"trace_columns": list(traces.columns), "n_traces": len(traces)}
    by_input = {json.dumps(d["inputs"]["facts"], sort_keys=True): d["inputs"]["ticker"] for d in data}


    def as_dict(x):
        if isinstance(x, str):
            try:
                return json.loads(x)
            except ValueError:
                return {}
        return x if isinstance(x, dict) else {}


    for _, row in traces.iterrows():
        req = as_dict(row.get("request")) or as_dict(row.get("inputs"))
        t = req.get("ticker") or by_input.get(json.dumps(req.get("facts", {}), sort_keys=True))
        for asm in (row.get("assessments") if row.get("assessments") is not None else []):
            if isinstance(asm, dict):
                name = asm.get("assessment_name") or asm.get("name")
                fb = asm.get("feedback") or {}
                val = fb.get("value") if isinstance(fb, dict) else None
                rat = asm.get("rationale") or ""
            else:
                name = getattr(asm, "name", None)
                fb = getattr(asm, "feedback", None)
                val = getattr(fb, "value", None) if fb is not None else getattr(asm, "value", None)
                rat = getattr(asm, "rationale", "") or ""
            debug.setdefault("assessment_names_seen", set()).add(str(name))
            if name in GUIDELINES:
                v = 1.0 if str(val).lower() in ("yes", "true", "pass") else 0.0
                judge_scores[name].append(v)
                judgments.append({"ticker": t, "check": f"M6_{name}", "value": v, "rationale": rat})
    debug["assessment_names_seen"] = sorted(debug.get("assessment_names_seen", set()))
    m6 = {k: (sum(v) / len(v) if v else None) for k, v in judge_scores.items()}
    grounded = m6["grounded"]
    failing_grounded = sorted({j["ticker"] for j in judgments if j["check"] == "M6_grounded" and j["value"] == 0})
    measure("M6", "grounded judge pass rate (D-041); other judges reported without a pass mark", grounded,
            grounded is not None and grounded >= 0.9, {"pass_rate_by_judge": m6, "n_judged": {k: len(v) for k, v in judge_scores.items()},
                                                       "failing_grounded_drafts": failing_grounded, "mlflow_run_id": res.run_id, "judge_model": a.judge_model, "debug": debug})

    # ---- M7: time from the last raw file landing to drafts ready (descriptive)
    landed = spark.sql(f"SELECT max(_ingested_at) t FROM {T}.bronze_fundamentals WHERE _period_from_path = '{quarter}'").first()["t"]
    ready = max(d["generated_at"] for d in dr.values()) if dr else None
    measure("M7", "minutes from the last raw file landing to all drafts ready", (ready - landed).total_seconds() / 60 if landed and ready else None,
            None, {"landed": landed, "drafts_ready": ready, "note": "descriptive only; includes any manual gap between pipeline and AI runs"})

    now = datetime.now(timezone.utc)
    for m in measures:
        m.update(run_id=run_id, fiscal_quarter=quarter, prompt_version=a.prompt_version, judge_model=a.judge_model, evaluated_at=now)
    for j in judgments:
        j.update(run_id=run_id, fiscal_quarter=quarter, prompt_version=a.prompt_version, evaluated_at=now)
    spark.createDataFrame(measures, "measure_id string, measure string, value double, passed boolean, details string, run_id string, fiscal_quarter string, prompt_version string, judge_model string, evaluated_at timestamp") \
        .write.mode("append").saveAsTable(f"{T}.eval_results")
    spark.createDataFrame(judgments, "ticker string, check string, value double, rationale string, run_id string, fiscal_quarter string, prompt_version string, evaluated_at timestamp") \
        .write.mode("append").saveAsTable(f"{T}.eval_judgments")
    print("RUN_SUMMARY " + json.dumps({"task": "evaluate_drafts", "run_id": run_id, "quarter": quarter, "prompt_version": a.prompt_version,
                                       "measures": [{k: m[k] for k in ("measure_id", "value", "passed")} for m in measures],
                                       "judge_pass_rates": m6, "judge_debug": debug}, default=str))


reason = skip_reason()
if reason:
    print("RUN_SUMMARY " + json.dumps({"task": "evaluate_drafts", "skipped": reason}))
else:
    evaluate()
