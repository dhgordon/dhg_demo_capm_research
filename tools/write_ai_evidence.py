"""SUPERSEDED by tools/generate_evidence.py (D-048). Kept for the build history; its output is not the final-run evidence.

Write evidence/04_ai_output.md and evidence/05_ai_evaluation.md from the tables (D-040–D-042).
Usage: python3 -I tools/write_ai_evidence.py --profile <p>
"""
import argparse
import json
import subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
a = ap.parse_args()
T = "capm_research_copilot_catalog.research"
RUNS = [("eval-2026Q3-v1-668ac7d4", "v1, first and only frozen run (protocol as of the M6 note)"),
        ("eval-2026Q3-v1-e3ea95fc", "v1 drafts re-evaluated under the stricter M5 (no regeneration)"),
        ("eval-2026Q3-v2-398efbfc", "v2 prompt (the one iteration)")]


def q(sql):
    body = json.dumps({"warehouse_id": a.warehouse, "statement": sql, "wait_timeout": "50s", "disposition": "INLINE", "format": "JSON_ARRAY"})
    d = json.loads(subprocess.run(["databricks", "api", "post", "/api/2.0/sql/statements", "--json", body, "--profile", a.profile],
                                  capture_output=True, text=True, check=True).stdout)
    cols = [c["name"] for c in d["manifest"]["schema"]["columns"]]
    return [dict(zip(cols, r)) for r in d.get("result", {}).get("data_array", []) or []]


def md_draft(d):
    out = [f"**Summary:** {d['summary']}", "", "**Results vs consensus:**"]
    out += [f"- {x['statement']} _(sources: {', '.join(x['source_ids'])})_" for x in d["results_vs_consensus"]]
    out += ["", "**Key themes:**"] + [f"- **{x['theme']}**: \"{x['quote']}\" _({x['source_id']})_" for x in d["key_themes"]]
    out += ["", "**Risks:**"] + [f"- [{x['basis']}] {x['risk']} _(sources: {', '.join(x['source_ids'])})_" for x in d["risks"]]
    na = d["next_action"]
    out += ["", f"**Next action:** {na['action']}", f"_Rationale:_ {na['rationale']} _(sources: {', '.join(na['source_ids'])})_"]
    return "\n".join(out)


# ---------------- 04: verbatim outputs for a sample of rows, with the facts given
sample = ["ZDRV", "ZFNW", "ZPRV", "ZQRL"]
rows = q(f"""SELECT d.ticker, d.prompt_version, d.model, d.draft_json, s.tone, s.evidence_quote, s.reason, i.facts_json, i.transcript_id,
                    i.news_ids, g.queue_rank, g.queue_score, g.rule_score, g.score_drivers
             FROM {T}.gold_update_drafts d JOIN {T}.gold_issuer_signals s USING (ticker, fiscal_quarter, prompt_version)
             JOIN {T}.ai_inputs i USING (ticker, fiscal_quarter, prompt_version)
             JOIN {T}.gold_coverage_queue g ON g.ticker = d.ticker
             WHERE d.fiscal_quarter = '2026Q3' AND d.prompt_version = 'v2' AND d.ticker IN ({", ".join(repr(t) for t in sample)})
             ORDER BY g.queue_rank""")
doc = ["# Evidence 04 — GenAI output (2026Q3, prompt v2)", "",
       "- **Model:** `databricks-gpt-5-4`, via `ai_query` with a strict JSON schema, temperature 0 and `failOnError => false`. Prompts are in `src/ai/prompts.py`.",
       "- **Sample:** the 3 planted issuers plus 1 in-line issuer flagged cautious.",
       "- **Inputs:** exactly as given to the model (timing rule, EVAL_PROTOCOL.md §4): the facts, the transcript ID and the news IDs before decision time.",
       "- **Rank:** comes from the explainable score (pipeline) plus a named tone component. The model never outputs a rank.", ""]
for r in rows:
    facts = json.loads(r["facts_json"])
    doc += [f"## {r['ticker']} — queue rank {r['queue_rank']} (score {r['queue_score']} = rule score {r['rule_score']} + tone points)", "",
            f"- **Score drivers:** {r['score_drivers']}",
            f"- **Tone:** **{r['tone']}**. Evidence (verbatim): \"{r['evidence_quote']}\". Reason: {r['reason']}",
            f"- **Inputs:** transcript `{r['transcript_id']}`, news {r['news_ids']}", "",
            "<details><summary>Facts given to the model</summary>", "", "```json", json.dumps(facts, indent=1), "```", "</details>", "",
            "### Draft (verbatim)", "", md_draft(json.loads(r["draft_json"])), ""]
open("evidence/04_ai_output.md", "w").write("\n".join(doc))

# ---------------- 05: scores per measure and judge, iteration history, items flagged for review
doc = ["# Evidence 05 — GenAI evaluation", "",
       "- **Protocol:** EVAL_PROTOCOL.md, including the dated notes for D-041 (M6) and D-042 (stricter M5).",
       "- **Judge:** `databricks-claude-opus-5-5`, a different family from the generator `databricks-gpt-5-4`. MLflow 3 `mlflow.genai.evaluate` ran with 4 Guidelines judges and limited concurrency.",
       "- **Results tables:** `research.eval_results` (per measure) and `research.eval_judgments` (per issuer × check, with rationale).", ""]
for run, label in RUNS:
    ms = q(f"SELECT measure_id, measure, value, passed, details FROM {T}.eval_results WHERE run_id = '{run}' ORDER BY measure_id")
    doc += [f"## {run}: {label}", "", "| Measure | Description | Value | Pass |", "|---|---|---|---|"]
    for m in ms:
        v = m["value"]
        v = "" if v is None else (f"{float(v):.3f}" if "." in v else v)
        doc.append(f"| {m['measure_id']} | {m['measure']} | {v} | {m['passed']} |")
        if m["measure_id"] == "M6":
            det = json.loads(m["details"])
            doc += ["", "Judge pass rates: " + ", ".join(f"`{k}` {v:.3f}" for k, v in det["pass_rate_by_judge"].items()), "",
                    "| Measure | Description | Value | Pass |", "|---|---|---|---|"]
        if m["measure_id"] == "M1":
            det = json.loads(m["details"])
            doc[-1] += f" queue ranks {det['queue_rank']} vs calendar {det['calendar_rank']}"
    fails = q(f"SELECT ticker, check, rationale FROM {T}.eval_judgments WHERE run_id = '{run}' AND value = 0 ORDER BY check, ticker")
    doc += ["", f"**Failing checks ({len(fails)}):**", ""] + ([f"- `{f['ticker']}` {f['check']}: {f['rationale'][:600]}" for f in fails] or ["- none"]) + [""]
doc += ["## Iteration history (before and after)", "",
        "| Step | What | Result |", "|---|---|---|",
        "| Tuning on 2026Q2 (3 runs) | Tightened the number rule; judges given the same inputs as the generator; hedging and verbatim-quote rules | Q2 tuning run 3: M4 1.0, M5 1.0, grounded 1.0 |",
        "| v1 on 2026Q3 (frozen) | First and only frozen run | Every measure passed as implemented. A manual review then found an invalid source ID (`F.revenue`) in ZDRV's tone reason, which M5 didn't check |",
        "| Stricter M5 (dated note) | M5 now checks every source ID written anywhere in the text | v1 re-evaluated: M5 fails (ZDRV) |",
        "| v2 prompt | Tone task gets its own rules, with no source IDs in the reason | Target defect fixed (0 IDs in tone reasons). New failures: ZFNW draft repeats a transcript figure (`$619.0`) to flag a mismatch with the facts (M4), and ZQND's tone quote isn't verbatim (M5) |", "",
        "## What we claim, and what we don't (EVAL_PROTOCOL.md §6)", "",
        "- **Claimed:** the morning queue puts the planted issuers first (M1). The explainable score achieves this on its own; the tone component doesn't change the top 3 on this data.",
        "- **Claimed:** the AI reads tone, not just numbers. It flags ZPRV cautious where the numbers-only baseline says positive (M2), with no negative flags on in-line issuers (M3).",
        "- **Claimed:** the grounded judge passes 15 of 15 in every 2026Q3 run (M6).",
        "- **Not claimed:** 'accurate, sourced drafts'. Under the stricter M5, v1 fails on a planted issuer (ZDRV), and v2 fails M4 on a planted issuer (ZFNW). Per §6 there's no such claim until a versioned rerun passes.",
        "- **Not claimed:** analyst hours saved. That's an [ASSUMPTION] in USE_CASE.md.",
        "- **Uncertainty:** with 15 drafts, 0 failures on a check is still consistent with a true failure rate up to about 20% (rule of three, 95%). The drafts share one prompt and model, so they aren't independent.", "",
        "## Items flagged for review", "",
        "1. **ZFNW v2 next action:** the draft found that the transcript and one news item state revenue of $619.0M, but the facts say $590.2M. That's a real inconsistency in the synthetic transcript, which the generator's text checks didn't catch. The draft breaks the 'no transcript figures' rule, but the content is useful. Policy decision for the builder: allow labeled discrepancies in the next action?",
        "2. **Judge variance:** the actionable-next-step judge scored the *same* v1 drafts 15 of 15 in one run and 14 of 15 in the next (ZTSR). Judge outputs aren't deterministic, so single-run judge rates are approximate.",
        "3. **ZQRL is flagged cautious** although its results were in line. The evidence (guidance below consensus, a 'measured view of the holiday consumer') is defensible. It's ranked 4th, below the planted three.",
        "4. **M7 (152–173 minutes)** is dominated by the manual gap between my pipeline and AI runs. A single orchestrated run is needed for a representative figure.", ""]
open("evidence/05_ai_evaluation.md", "w").write("\n".join(doc))
print("written 04 and 05")
