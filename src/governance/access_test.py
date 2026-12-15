"""Access test, run AS the non-admin service principal sp-research-reader (D-026, D-039).

Each check records the outcome: OK with a row count, or DENIED with the error class and the response size.
For protected reads only the status and size are recorded, never the content.
Prints RUN_SUMMARY <json>.
"""
import json
import re
import sys

from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()
T = "capm_research_copilot_catalog.research"
phase = sys.argv[sys.argv.index("--phase") + 1] if "--phase" in sys.argv else "unspecified"


def run(name, sql, show_rows=False):
    try:
        rows = spark.sql(sql).collect()
        out = {"check": name, "status": "OK", "row_count": len(rows)}
        if show_rows:
            out["rows"] = [r.asDict() for r in rows]
    except Exception as e:  # noqa: BLE001
        msg = str(e)
        m = re.search(r"\[([A-Z_\.]+)\]", msg)
        out = {"check": name, "status": "DENIED_OR_ERROR", "error_class": m.group(1) if m else type(e).__name__,
               "response_chars": len(msg)}
    return out


checks = [
    run("whoami", "SELECT current_user() AS principal", show_rows=True),
    run("read_approved_counts",
        f"SELECT sector, count(*) AS rows_visible, count_if(score_reasons = 'RESTRICTED') AS reasons_masked, "
        f"count_if(rule_score IS NULL) AS scores_masked FROM {T}.gold_coverage_results "
        f"WHERE fiscal_quarter = '2026Q3' GROUP BY sector ORDER BY sector", show_rows=True),
    run("read_masked_column",
        f"SELECT ticker, eps_surprise_pct, rule_score, score_reasons FROM {T}.gold_coverage_results "
        f"WHERE fiscal_quarter = '2026Q3' AND ticker IN ('ZDRV', 'ZFNW') ORDER BY ticker", show_rows=True),
    run("join_on_masked_column",
        f"SELECT a.score_reasons AS joined_value, count(*) AS pairs FROM {T}.gold_coverage_results a "
        f"JOIN {T}.gold_coverage_results b ON a.score_reasons = b.score_reasons "
        f"WHERE a.fiscal_quarter = '2026Q3' AND b.fiscal_quarter = '2026Q3' GROUP BY 1", show_rows=True),
    run("protected_read_silver", f"SELECT count(*) AS n FROM {T}.silver_fundamentals"),
    run("protected_read_source_gold", f"SELECT count(*) AS n FROM {T}.gold_earnings_surprise"),
    run("probe_table_same_permissions", f"SELECT count(*) AS n FROM {T}.zz_permission_probe"),
]
# Platform-leak checks: do metadata or statistics reveal masked values?
desc = run("describe_masked_column_stats", f"DESCRIBE TABLE EXTENDED {T}.gold_coverage_results score_reasons", show_rows=True)
if desc["status"] == "OK":
    info = {r["info_name"]: r["info_value"] for r in desc.pop("rows")}
    desc["stat_fields_present"] = sorted(k for k in info if k in ("min", "max", "num_nulls", "distinct_count"))
    desc["min_max_reveal_values"] = any(info.get(k) not in (None, "NULL", "") for k in ("min", "max"))
checks.append(desc)
tags = run("read_column_tags", f"SELECT column_name, tag_name, tag_value FROM {T.split('.')[0]}.information_schema.column_tags "
                               f"WHERE table_name = 'gold_coverage_results'", show_rows=True)
checks.append(tags)
print("RUN_SUMMARY " + json.dumps({"task": "access_test", "phase": phase, "checks": checks}, default=str))
