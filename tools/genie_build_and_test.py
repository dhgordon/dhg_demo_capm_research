"""Build or update the Genie space from src/genie (D-045), export it to src/genie/space.json, and test every benchmark
through the Conversation API, comparing Genie's result with the ground truth (src/genie/ground_truth.json).

Usage:
  python3 -I tools/genie_build_and_test.py --profile <p> build          # create the space, or update it if space.json has an ID
  python3 -I tools/genie_build_and_test.py --profile <p> test [--only 3,11]
Writes src/genie/space.json and src/genie/test_results.json.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "src", "genie"))
from benchmarks import BENCHMARKS, R, S  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("--warehouse", default="78d6465319bb3ca3")
ap.add_argument("action", choices=["build", "test"])
ap.add_argument("--only", default="")
a = ap.parse_args()


def cli(*args, body=None):
    cmd = ["databricks", *args, "--profile", a.profile, "-o", "json"]
    if body is not None:
        cmd[3:3] = ["--json", json.dumps(body)] if args[0] != "api" else []
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"{' '.join(args[:3])} failed: {out.stderr[:800]}")
    return json.loads(out.stdout or "{}")


def hid(s):
    return hashlib.md5(s.encode()).hexdigest()


TEXT_INSTRUCTIONS = [
    "PURPOSE: This space answers questions from the Head of Capital Markets Research and equity research analysts about the coverage universe: reported results versus consensus, and the status of issuer updates. All data is synthetic.",
    "TABLES: gold_coverage_results has one row per issuer (ticker) and fiscal quarter, with results versus consensus. v_update_status has one row per issuer update (ticker and fiscal quarter) with its review status. Join them on ticker and fiscal_quarter.",
    "QUARTERS: fiscal_quarter is text like '2026Q3'. 'This quarter' or 'latest quarter' means the maximum fiscal_quarter (2026Q3). 'Last 8 quarters' means every quarter in the table.",
    "UNITS: amounts ending _musd are USD millions. Columns ending _pct are percentages (12.5 means 12.5%). eps_surprise_pct = (EPS / consensus EPS - 1) x 100; negative means a miss.",
    "DEFINITIONS: an EPS 'miss' means eps_surprise_pct < -3; a 'beat' means eps_surprise_pct > 3; anything else is 'in line'. 'Missed by more than X%' means eps_surprise_pct < -X. 'Below consensus guidance' means guidance_gap_pct < 0.",
    "ATTENTION SCORE: rule_score ranks which issuers need an analyst's attention first. Higher is more urgent, and score_reasons explains it. Rank by rule_score descending. rule_score, score_reasons, tone and queue_rank are UNPUBLISHED fields: some users see RESTRICTED or empty values. Say so instead of guessing.",
    "WORKFLOW: status is one of new, in_review, changes_requested, approved. An update is 'approved' only when status = 'approved'. review_minutes is the time from draft ready to approval. An update is 'late' when is_late is true (not approved within 24 hours of the draft being ready). Use is_late; do not recompute it.",
    "ROUNDING: round every average, percentage and percentage-point result to 1 decimal place with round(x, 1), and keep the alias that describes it (for example avg_eps_surprise_pct).",
    "TONE: tone is management's tone on the earnings call (positive, neutral, cautious, negative), read by AI from the transcript.",
    "COMPLETENESS: an issuer is missing results for a quarter when it has no row for that fiscal_quarter in gold_coverage_results (for example a vendor row held back by a data-quality rule).",
    "DO NOT ANSWER: rating or price-target recommendations, forecasts beyond the data, questions about people, or the text of draft updates (those are in the Research Workbench app). Do not use any tables other than the two in this space.",
]
COLS_R = {
    "ticker": ("Issuer ticker (synthetic)", ["symbol"], True), "issuer_name": ("Issuer name", ["company", "issuer"], True),
    "sector": ("Coverage sector", ["industry", "coverage team"], True), "fiscal_quarter": ("Fiscal quarter, for example 2026Q3", ["quarter", "period"], True),
    "eps_surprise_pct": ("EPS versus consensus, percent; negative = miss", ["EPS surprise", "earnings surprise"], False),
    "revenue_surprise_pct": ("Revenue versus consensus, percent", ["revenue surprise", "sales surprise"], False),
    "guidance_gap_pct": ("Next-quarter revenue guidance versus consensus, percent", ["guidance gap", "guide vs consensus"], False),
    "rule_score": ("UNPUBLISHED attention score; higher = review first", ["attention score", "priority score"], False),
    "score_reasons": ("UNPUBLISHED reasons for the attention score", ["why", "drivers"], False),
}
COLS_S = {
    "status": ("Review status: new, in_review, changes_requested, approved", ["review status", "workflow status"], True),
    "is_late": ("True when not approved within 24 hours of the draft being ready", ["late", "overdue"], False),
    "review_minutes": ("Minutes from draft ready to approval", ["review time", "time to approve"], False),
    "tone": ("UNPUBLISHED management tone on the call: positive, neutral, cautious, negative", ["call tone", "sentiment"], True),
    "queue_rank": ("UNPUBLISHED position in the morning queue (1 = first)", ["queue position", "rank"], False),
}


def col_configs(spec, exclude=()):
    out = []
    for c, (d, syn, cat) in spec.items():
        cc = {"column_name": c, "description": [d]}
        if syn:
            cc["synonyms"] = syn
        if cat:
            cc["enable_format_assistance"] = True
            cc["enable_entity_matching"] = True
        out.append(cc)
    out += [{"column_name": c, "exclude": True} for c in exclude]
    return sorted(out, key=lambda x: x["column_name"])


def serialized():
    ex = [BENCHMARKS[i] for i in (2, 10, 11, 13)]  # tricky patterns: outcome buckets, join, median, completeness
    samples = ["Which issuers missed EPS consensus by more than 5% this quarter?", "How many updates are in each review status?",
               "Which misses don't have an approved update yet?", "What was the average EPS surprise by sector in 2026Q3?",
               "Which issuers' calls were flagged cautious or negative?"]
    return {
        "version": 2,
        "config": {"sample_questions": sorted([{"id": hid("s" + q), "question": [q]} for q in samples], key=lambda x: x["id"])},
        "data_sources": {"tables": sorted([
            {"identifier": R, "column_configs": col_configs(COLS_R)},
            {"identifier": S, "column_configs": col_configs(COLS_S, exclude=("last_change_at",))},
        ], key=lambda t: t["identifier"])},
        "instructions": {
            "text_instructions": [{"id": hid("text-v1"), "content": TEXT_INSTRUCTIONS}],  # v2 (retest): ROUNDING rule added
            "example_question_sqls": sorted([{"id": hid("e" + q), "question": [q], "sql": [s]} for q, s in ex], key=lambda x: x["id"]),
            "join_specs": [{"id": hid("join-results-status"),
                            "left": {"identifier": R, "alias": "gold_coverage_results"},
                            "right": {"identifier": S, "alias": "v_update_status"},
                            "sql": ["`gold_coverage_results`.`ticker` = `v_update_status`.`ticker` AND `gold_coverage_results`.`fiscal_quarter` = `v_update_status`.`fiscal_quarter`",
                                    "--rt=FROM_RELATIONSHIP_TYPE_ONE_TO_ONE--"]}],
        },
        "benchmarks": {"questions": sorted([{"id": hid("b" + q), "question": [q], "answer": [{"format": "SQL", "content": [s]}]}
                                            for q, s in BENCHMARKS], key=lambda x: x["id"])},
    }


space_file = os.path.join(ROOT, "src", "genie", "space.json")
if a.action == "build":
    me = cli("current-user", "me")["userName"]
    parent = f"/Workspace/Users/{me}/genie_spaces"
    subprocess.run(["databricks", "workspace", "mkdirs", parent, "--profile", a.profile], check=True)
    existing = json.load(open(space_file)).get("space_id") if os.path.exists(space_file) else None
    body = {"warehouse_id": a.warehouse, "title": "Research Coverage (synthetic)",
            "description": "Results vs consensus and issuer-update status for the research coverage universe. Synthetic data; governed gold tables only.",
            "serialized_space": json.dumps(serialized())}
    if existing:
        res = cli("genie", "update-space", existing, body={k: body[k] for k in ("title", "description", "serialized_space", "warehouse_id")})
    else:
        res = cli("genie", "create-space", body={**body, "parent_path": parent})
    sid = res.get("space_id") or existing
    exp = cli("genie", "get-space", sid, "--include-serialized-space")
    json.dump({"space_id": sid, "title": exp.get("title"), "warehouse_id": exp.get("warehouse_id"),
               "serialized_space": json.loads(exp["serialized_space"])}, open(space_file, "w"), indent=1)
    print(json.dumps({"space_id": sid, "action": "updated" if existing else "created", "exported": "src/genie/space.json"}))
    sys.exit(0)


# ---------------- test
def norm(v):
    if v is None:
        return ""
    try:
        return f"{float(v):.2f}"
    except (TypeError, ValueError):
        return str(v).strip().lower()


def matches(gt_rows, g_rows):
    if len(gt_rows) != len(g_rows):
        return False
    pool = [set(norm(x) for x in r) for r in g_rows]
    for r in gt_rows:
        want = set(norm(x) for x in r)
        hit = next((i for i, p in enumerate(pool) if want <= p), None)
        if hit is None:
            return False
        pool.pop(hit)
    return True


sid = json.load(open(space_file))["space_id"]
gt = json.load(open(os.path.join(ROOT, "src", "genie", "ground_truth.json")))
only = {int(x) for x in a.only.split(",") if x}
results_file = os.path.join(ROOT, "src", "genie", "test_results.json")
results = {r["n"]: r for r in (json.load(open(results_file)) if os.path.exists(results_file) and only else [])}
for b in gt:
    if only and b["n"] not in only:
        continue
    start = cli("genie", "start-conversation", "--no-wait", sid, b["question"])
    cid, mid = start["conversation_id"], start["message_id"]
    for _ in range(60):
        msg = cli("genie", "get-message", sid, cid, mid)
        if msg.get("status") in ("COMPLETED", "FAILED", "CANCELLED"):
            break
        time.sleep(5)
    rec = {"n": b["n"], "question": b["question"], "status": msg.get("status"), "genie_sql": None, "genie_text": None,
           "genie_columns": [], "genie_rows": [], "expected_rows": b["rows"], "expected_columns": b["columns"]}
    for att in msg.get("attachments") or []:
        if att.get("text"):
            rec["genie_text"] = att["text"].get("content")
        if att.get("query"):
            rec["genie_sql"] = att["query"].get("query")
            qr = cli("genie", "get-message-attachment-query-result", sid, cid, mid, att["attachment_id"])
            sr = qr.get("statement_response", {})
            rec["genie_columns"] = [c["name"] for c in sr.get("manifest", {}).get("schema", {}).get("columns", [])]
            rec["genie_rows"] = sr.get("result", {}).get("data_array", []) or []
    rec["match"] = rec["status"] == "COMPLETED" and (matches(b["rows"], rec["genie_rows"]) if rec["genie_sql"] else not b["rows"])
    results[b["n"]] = rec
    print(f"Q{b['n']}: {rec['status']} match={rec['match']} genie_rows={len(rec['genie_rows'])} expected_rows={len(b['rows'])}")
json.dump([results[k] for k in sorted(results)], open(results_file, "w"), indent=1)
print(json.dumps({"matched": sum(1 for r in results.values() if r["match"]), "total": len(results)}))
