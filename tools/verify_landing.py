"""Recompute the planted findings FROM THE FILES and compare them with the answer key (evidence/00_answer_key.md).

Independent of the generator: it reads only exported files, never the generator's memory.
Usage:
  databricks fs cp -r dbfs:/Volumes/<catalog>/<schema>/raw_landing <local_dir> --profile <p>
  python3 -I tools/verify_landing.py <local_dir>
Prints a JSON report. Exit code 1 if anything differs from the answer key.
"""
import csv
import glob
import json
import os
import re
import sys
from datetime import date

EXPECTED = {
    "F1_duplicate_rows": 2, "F2_manifest_mismatches": 1, "F3_missing_eps": 1, "F4_unknown_ticker_news": 4,
    "F5_trailing_space_symbols": 6, "F6_late_news": 3, "F7_thin_consensus": 3, "F8_missing_guidance": 4,
}
EXPECTED_SIGNALS = {
    "S1_ZDRV": {"EPS_DIL": 0.62, "eps_mean": 0.71, "REV_USD_MM": 1840.0, "rev_mean_musd": 1920.0,
                "GM_change_bps": -310, "guide_vs_consensus_pct": -8.0},
    "S2_ZFNW": {"PCL_prior": 18.0, "PCL": 47.0, "NCO_prior": 0.31, "NCO": 0.78, "EPS_DIL": 1.12, "eps_mean": 1.34},
    "S3_ZPRV": {"EPS_DIL": 0.88, "eps_mean": 0.80, "INV_YOY_PCT": 22.0, "rev_within_1pct": True},
}


def quarter_end(q):
    y, n = int(q[:4]), int(q[-1])
    return {1: date(y, 3, 31), 2: date(y, 6, 30), 3: date(y, 9, 30), 4: date(y, 12, 31)}[n]


def period_of(path):
    return re.search(r"period=(\d{4}Q\d)", path).group(1)


def read_csv(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def all_files(root, feed, pattern):
    """Live files, plus held-back files for periods not yet released (a released period is counted once)."""
    live = glob.glob(f"{root}/{feed}/period=*/{pattern}")
    live_periods = {period_of(p) for p in live}
    held = [p for p in glob.glob(f"{root}/_holdback/{feed}/period=*/{pattern}") if period_of(p) not in live_periods]
    return sorted(live + held)


def main():
    root = sys.argv[1]
    coverage = {r["IssuerTicker"] for r in read_csv(f"{root}/coverage/coverage.csv")}
    fund, est, news, manifests = [], [], [], []
    for p in all_files(root, "fundamentals", "*.csv"):
        fund += [dict(r, _file=p, _period=period_of(p)) for r in read_csv(p)]
    for p in all_files(root, "estimates", "*.csv"):
        est += [dict(r, _file=p, _period=period_of(p)) for r in read_csv(p)]
    for p in all_files(root, "news", "*.jsonl"):
        news += [dict(json.loads(line), _period=period_of(p)) for line in open(p) if line.strip()]
    for p in all_files(root, "_manifests", "*.json"):
        manifests.append(dict(json.load(open(p)), _dir=os.path.dirname(p)))
    transcripts = all_files(root, "transcripts", "*.txt")

    keys = [(r["TICKER"], r["FISCAL_PERIOD"]) for r in fund]
    found = {
        "F1_duplicate_rows": len(keys) - len(set(keys)),
        "F3_missing_eps": sum(1 for r in fund if r["EPS_DIL"].strip() == ""),
        "F4_unknown_ticker_news": sum(1 for r in news if r["tkr"] not in coverage),
        "F5_trailing_space_symbols": sum(1 for r in est if r["symbol"] != r["symbol"].strip()),
        "F6_late_news": sum(1 for r in news if date.fromisoformat(r["ts"][:10]) <= quarter_end(r["_period"])),
        "F7_thin_consensus": sum(1 for r in est if r["num_est"].strip() and int(r["num_est"]) < 5),
        "F8_missing_guidance": sum(1 for r in fund if r["GUIDE_NQ_REV_USD_MM"].strip() == ""),
    }
    mismatches = []
    for m in manifests:
        if m["feed"] in ("fundamentals", "estimates", "news"):
            actual = sum(1 for _ in open(os.path.join(m["_dir"].replace("_manifests", m["feed"]), m["file"]))) - \
                (1 if m["feed"] != "news" else 0)
            if actual != m["record_count"]:
                mismatches.append({"feed": m["feed"], "period": m["period"], "manifest": m["record_count"], "file": actual})
    found["F2_manifest_mismatches"] = len(mismatches)

    f = {(r["TICKER"], r["FISCAL_PERIOD"]): r for r in fund}
    e = {(r["symbol"].strip(), r["period_id"]): r for r in est}
    L, P = "2026Q3", "2026Q2"
    num = lambda v: float(v)  # noqa: E731
    signals = {
        "S1_ZDRV": {"EPS_DIL": num(f[("ZDRV", L)]["EPS_DIL"]), "eps_mean": num(e[("ZDRV", L)]["eps_mean"]),
                    "REV_USD_MM": num(f[("ZDRV", L)]["REV_USD_MM"]), "rev_mean_musd": num(e[("ZDRV", L)]["rev_mean_musd"]),
                    "GM_change_bps": round((num(f[("ZDRV", L)]["GM_PCT"]) - num(f[("ZDRV", P)]["GM_PCT"])) * 100),
                    "guide_vs_consensus_pct": round((num(f[("ZDRV", L)]["GUIDE_NQ_REV_USD_MM"]) /
                                                     num(e[("ZDRV", L)]["nq_rev_mean_musd"]) - 1) * 100, 1)},
        "S2_ZFNW": {"PCL_prior": num(f[("ZFNW", P)]["PCL_USD_MM"]), "PCL": num(f[("ZFNW", L)]["PCL_USD_MM"]),
                    "NCO_prior": num(f[("ZFNW", P)]["NCO_RATIO_PCT"]), "NCO": num(f[("ZFNW", L)]["NCO_RATIO_PCT"]),
                    "EPS_DIL": num(f[("ZFNW", L)]["EPS_DIL"]), "eps_mean": num(e[("ZFNW", L)]["eps_mean"])},
        "S3_ZPRV": {"EPS_DIL": num(f[("ZPRV", L)]["EPS_DIL"]), "eps_mean": num(e[("ZPRV", L)]["eps_mean"]),
                    "INV_YOY_PCT": num(f[("ZPRV", L)]["INV_YOY_PCT"]),
                    "rev_within_1pct": abs(num(f[("ZPRV", L)]["REV_USD_MM"]) / num(e[("ZPRV", L)]["rev_mean_musd"]) - 1) <= 0.01},
    }
    dates = sorted(r["RPT_DT"] for r in fund)
    joins = {
        "fundamentals_tickers_in_coverage": all(r["TICKER"] in coverage for r in fund),
        "estimates_symbols_in_coverage_after_trim": all(r["symbol"].strip() in coverage for r in est),
        "every_fundamentals_row_has_estimate": all(k in e for k in set(keys)),
        "weekend_report_dates": sum(1 for d in dates if date(int(d[:4]), int(d[4:6]), int(d[6:])).weekday() >= 5),
        "report_date_span": [dates[0], dates[-1]],
    }
    counts = {"coverage_rows": len(coverage), "fundamentals_rows": len(fund), "estimates_rows": len(est),
              "transcript_files": len(transcripts), "news_rows": len(news), "manifests": len(manifests),
              "periods_live": sorted({period_of(p) for p in glob.glob(f"{root}/fundamentals/period=*")}),
              "periods_holdback": sorted({period_of(p) for p in glob.glob(f"{root}/_holdback/fundamentals/period=*")})}
    ok = (found == EXPECTED and signals == EXPECTED_SIGNALS and joins["fundamentals_tickers_in_coverage"] and
          joins["estimates_symbols_in_coverage_after_trim"] and joins["every_fundamentals_row_has_estimate"] and
          joins["weekend_report_dates"] == 0)
    report = {"findings_found": found, "findings_expected": EXPECTED, "manifest_mismatches": mismatches,
              "signals_found": signals, "signals_match": signals == EXPECTED_SIGNALS, "joins": joins,
              "counts": counts, "answer_key_match": ok}
    print(json.dumps(report, indent=1))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
