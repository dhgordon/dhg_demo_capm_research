"""Synthetic source-system exports for the Research Copilot build.

Decisions: D-014–D-017, D-021 (numbers, text, dates) and D-034–D-036 (layout, column style, planted findings).
The answer key is in evidence/00_answer_key.md. tools/verify_landing.py recomputes it from the files.

Layout inside the volume (/Volumes/<catalog>/<schema>/<volume>/):
  coverage/coverage.csv                                   internal research management (not periodic)
  fundamentals/period=YYYYQn/fundamentals_YYYYQn.csv      fundamentals vendor
  estimates/period=YYYYQn/estimates_YYYYQn.csv            estimates vendor (different field names)
  transcripts/period=YYYYQn/<TICKER>_YYYYQn.txt           transcript provider
  news/period=YYYYQn/news_YYYYQn.jsonl                    news feed
  _manifests/period=YYYYQn/<feed>_manifest.json           control totals, written after the data files
  _holdback/<same paths for period=2026Q3>                demo quarter, released live with --mode release
  _cache/                                                 model-written text, reused unless --regenerate_text true

Modes:
  --mode generate   rewrite everything (live periods 2024Q4–2026Q2 plus the holdback). This also resets a released demo.
  --mode release    copy _holdback/…/period=2026Q3 into the live folders (data first, manifests last).
Local tests: --out_dir <path> --skip_text
"""
import argparse
import csv
import json
import os
import random
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta

try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
sys.path.insert(0, _HERE)
import prompts as P  # noqa: E402

SEED = 20261215
QUARTERS = ["2024Q4", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1", "2026Q2", "2026Q3"]
FULL_TRANSCRIPT_QUARTERS = ["2026Q2", "2026Q3"]
LATEST, PRIOR = "2026Q3", "2026Q2"
HOLDBACK = LATEST
FEEDS = ["fundamentals", "estimates", "transcripts", "news"]

ISSUERS = [
    ("ZDRV", "Dravmont Semiconductor", "Semiconductors"),
    ("ZQND", "Quendrill Microdevices", "Semiconductors"),
    ("ZVRN", "Varnoch Silicon", "Semiconductors"),
    ("ZTSR", "Tessaroy Systems", "Semiconductors"),
    ("ZORB", "Orrisbay Photonics", "Semiconductors"),
    ("ZCRW", "Carrowmede Bancorp", "Regional banks"),
    ("ZOSW", "Ostrewick Financial", "Regional banks"),
    ("ZFNW", "Fenwarrow Bank", "Regional banks"),
    ("ZDRS", "Drossmere Bancshares", "Regional banks"),
    ("ZBRN", "Brinnoway Savings", "Regional banks"),
    ("ZMRF", "Marlowfen Outfitters", "Specialty retail"),
    ("ZTBC", "Tibbercraft Home", "Specialty retail"),
    ("ZPRV", "Pruvelle Beauty", "Specialty retail"),
    ("ZYRW", "Yarrowcleft Outdoor", "Specialty retail"),
    ("ZQRL", "Quorlane Apparel", "Specialty retail"),
]
SECTOR_CODE = {"Semiconductors": "SEMI", "Regional banks": "RBNK", "Specialty retail": "SRTL"}
ALLOWED_STEMS = {name.split()[0] for _, name, _ in ISSUERS} | {"Hollinvarre", "Synthetic"}
PLANTED_TICKERS = ("ZDRV", "ZFNW", "ZPRV")
PLANTED_REPORT_DATE = date(2026, 10, 29)  # D-021

# ---- Planted findings (D-036). Fixed lists, so counts are identical on every run.
F1_DUPLICATES = [("ZQND", LATEST), ("ZMRF", LATEST)]        # exact duplicate fundamentals rows
F2_MANIFEST = ("fundamentals", LATEST, 15)                   # manifest claims 15 records (file has 17)
F3_MISSING_EPS = ("ZTSR", PRIOR)                             # EPS_DIL empty
F4_UNKNOWN_TICKER, F4_COUNT = "ZXQV", 4                      # news tagged with a ticker outside coverage
F5_TRAILING_SPACES = [("ZORB", "2025Q2"), ("ZQRL", "2025Q4"), ("ZCRW", "2026Q1"),
                      ("ZBRN", "2026Q2"), ("ZVRN", LATEST), ("ZTBC", LATEST)]   # estimates symbol "ZORB "
F6_LATE_NEWS = ["ZOSW", "ZYRW", "ZDRS"]                      # one 2026Q2 item each, delivered in the 2026Q3 folder
F7_THIN_CONSENSUS = [("ZQND", "2025Q1"), ("ZOSW", "2025Q3"), ("ZYRW", "2026Q2")]  # num_est 3 or 4
F8_MISSING_GUIDANCE = [("ZVRN", "2024Q4"), ("ZCRW", "2025Q1"), ("ZTBC", "2025Q2"), ("ZORB", "2025Q3")]
NEWS_PER_ISSUER = 20


def quarter_end(q):
    y, n = int(q[:4]), int(q[-1])
    return {1: date(y, 3, 31), 2: date(y, 6, 30), 3: date(y, 9, 30), 4: date(y, 12, 31)}[n]


def next_weekday(d):
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def prev_weekday(d):
    d -= timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return d


# ------------------------------------------------------------------ numbers (unchanged logic from D-014/D-021)
def generate_numbers(rng):
    fin, con = [], []
    for ticker, name, sector in ISSUERS:
        growth = rng.uniform(0.005, 0.02)
        rev = rng.uniform(600, 2200) if sector != "Regional banks" else rng.uniform(300, 900)
        eps = rng.uniform(0.5, 1.4)
        gm = rng.uniform(46, 58) if sector == "Semiconductors" else rng.uniform(36, 44)
        prov, nco = rng.uniform(10, 22), rng.uniform(0.22, 0.36)
        comps, inv = rng.uniform(1.5, 4.5), rng.uniform(2, 8)
        if ticker == "ZDRV":
            rev, eps, gm = 1950 / (1 + growth) ** 6, 0.76 / (1 + growth) ** 6, 52.4
        if ticker == "ZFNW":
            eps = 1.32
        if ticker == "ZPRV":
            eps = 0.82 / (1 + growth) ** 6
        rows = []
        for i, q in enumerate(QUARTERS):
            rows.append({"q": q, "rev": rev * (1 + growth) ** i * rng.uniform(0.99, 1.01),
                         "eps": eps * (1 + growth) ** i * rng.uniform(0.98, 1.02),
                         "gm": gm + rng.uniform(-0.4, 0.4) if sector != "Regional banks" else None,
                         "prov": prov * rng.uniform(0.9, 1.1) if sector == "Regional banks" else None,
                         "nco": nco + rng.uniform(-0.03, 0.03) if sector == "Regional banks" else None,
                         "comps": comps + rng.uniform(-0.5, 0.5) if sector == "Specialty retail" else None,
                         "inv": inv + rng.uniform(-1, 1) if sector == "Specialty retail" else None})
        by_q = {r["q"]: r for r in rows}
        if ticker == "ZDRV":
            by_q[PRIOR].update(rev=1950.0, eps=0.76, gm=52.4)
            by_q[LATEST].update(rev=1840.0, eps=0.62, gm=52.4 - 3.1)
        if ticker == "ZFNW":
            by_q[PRIOR].update(prov=18.0, nco=0.31)
            by_q[LATEST].update(prov=47.0, nco=0.78, eps=1.12)
        if ticker == "ZPRV":
            by_q[PRIOR]["comps"] = 4.1
            by_q[LATEST].update(eps=0.88, comps=1.2, inv=22.0)
        for row in rows:
            q = row["q"]
            report = next_weekday(quarter_end(q) + timedelta(days=rng.randint(20, 39)))
            if q == LATEST and ticker in PLANTED_TICKERS:
                report = PLANTED_REPORT_DATE
            c_eps = row["eps"] / (1 + rng.uniform(-0.015, 0.015))
            c_rev = row["rev"] / (1 + rng.uniform(-0.015, 0.015))
            c_next = row["rev"] * (1 + growth) * rng.uniform(0.99, 1.01)
            guide = c_next * (1 + rng.uniform(-0.015, 0.015))
            if ticker == "ZDRV" and q == LATEST:
                c_eps, c_rev, c_next, guide = 0.71, 1920.0, 1900.0, 1748.0
            if ticker == "ZFNW" and q == LATEST:
                c_eps = 1.34
            if ticker == "ZPRV" and q == LATEST:
                c_eps, c_rev, guide = 0.80, row["rev"] / 1.005, c_next * 0.99
            n_est = rng.randint(6, 22)
            fin.append({"ticker": ticker, "q": q, "report_date": report.isoformat(),
                        "rev": round(row["rev"], 1), "eps": round(row["eps"], 2),
                        "gm": None if row["gm"] is None else round(row["gm"], 1),
                        "prov": None if row["prov"] is None else round(row["prov"], 1),
                        "nco": None if row["nco"] is None else round(row["nco"], 2),
                        "comps": None if row["comps"] is None else round(row["comps"], 1),
                        "inv": None if row["inv"] is None else round(row["inv"], 1),
                        "guide": round(guide, 1)})
            con.append({"ticker": ticker, "q": q, "eps": round(c_eps, 2), "rev": round(c_rev, 1),
                        "next": round(c_next, 1), "n_est": n_est, "as_of": prev_weekday(report).isoformat()})
    coverage = [{"ticker": t, "name": n, "sector": s,
                 "start": date(rng.randint(2019, 2023), rng.randint(1, 12), 1).isoformat()} for t, n, s in ISSUERS]
    return coverage, fin, con


def apply_planted(fin, con):
    """Messiness and planted findings on the export rows (D-036). Returns fundamentals rows incl. duplicates."""
    for f in fin:
        if (f["ticker"], f["q"]) == F3_MISSING_EPS:
            f["eps"] = None
        if (f["ticker"], f["q"]) in F8_MISSING_GUIDANCE:
            f["guide"] = None
    for c in con:
        c["symbol"] = c["ticker"] + " " if (c["ticker"], c["q"]) in F5_TRAILING_SPACES else c["ticker"]
        if (c["ticker"], c["q"]) in F7_THIN_CONSENSUS:
            c["n_est"] = 3 if c["ticker"] < "ZR" else 4
    out = []
    for f in fin:
        out.append(f)
        if (f["ticker"], f["q"]) in F1_DUPLICATES:
            out.append(dict(f))
    return out


# ------------------------------------------------------------------ text (prompts in prompts.py)
def facts_text(f, c):
    eps = f"${f['eps']:.2f}" if f["eps"] is not None else "not available"
    lines = [f"- Diluted EPS: {eps} (consensus ${c['eps']:.2f})",
             f"- Revenue: ${f['rev']:,.1f} million (consensus ${c['rev']:,.1f} million)"]
    if f["guide"] is not None:
        lines.append(f"- Next-quarter revenue guidance: ${f['guide']:,.1f} million (consensus ${c['next']:,.1f} million)")
    for key, label, unit in [("gm", "Gross margin", "%"), ("prov", "Provision for credit losses", " million (USD)"),
                             ("nco", "Net charge-off ratio", "%"), ("comps", "Comparable sales growth", "%"),
                             ("inv", "Inventory change from a year earlier", "%")]:
        if f[key] is not None:
            lines.append(f"- {label}: {f[key]}{unit}")
    return "\n".join(lines)


def make_llm(model):
    from databricks.sdk import WorkspaceClient
    from databricks.sdk.core import Config
    from databricks.sdk.service.serving import ChatMessage, ChatMessageRole
    try:  # long transcripts can take minutes; the default HTTP timeout is shorter
        w = WorkspaceClient(config=Config(http_timeout_seconds=600))
    except TypeError:
        w = WorkspaceClient()

    def call(prompt, max_tokens):
        r = w.serving_endpoints.query(  # this endpoint rejects a temperature setting
            name=model, max_tokens=max_tokens,
            messages=[ChatMessage(role=ChatMessageRole.SYSTEM, content=P.SYSTEM_PROMPT),
                      ChatMessage(role=ChatMessageRole.USER, content=prompt)])
        content = r.choices[0].message.content
        if isinstance(content, list):
            content = "".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
        return content.strip()
    return call


def parse_json(text):
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    start = min([i for i in (text.find("["), text.find("{")) if i >= 0])
    return json.loads(text[start:])


FIRST_NAMES = {"James", "John", "Robert", "Michael", "William", "David", "Richard", "Joseph", "Thomas", "Charles",
               "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Barbara", "Susan", "Jessica", "Sarah", "Karen",
               "Daniel", "Matthew", "Anthony", "Mark", "Paul", "Steven", "Andrew", "Kevin", "Brian", "George",
               "Emily", "Laura", "Anna", "Maria", "Lisa", "Nancy", "Sandra", "Ashley", "Michelle", "Amanda",
               "Peter", "Eric", "Jason", "Ryan", "Jacob", "Gary", "Nicholas", "Jonathan", "Stephen", "Larry"}
CORP_SUFFIX = re.compile(r"\b([A-Z][A-Za-z&\-]+)(?:\s[A-Z][A-Za-z&\-]+)*\s(?:Inc\.?|Corp\.?|Corporation|Ltd\.?|LLC|plc|"
                         r"Holdings|Group|Co\.)\b")
NAME_LIKE = re.compile(r"\b(" + "|".join(sorted(FIRST_NAMES)) + r")\s[A-Z][a-z]+")


def name_flags(text):
    return [m.group(0) for m in CORP_SUFFIX.finditer(text) if m.group(1) not in ALLOWED_STEMS] + \
           [m.group(0) for m in NAME_LIKE.finditer(text)]


def speaker_flags(text):
    bad = []
    for line in text.splitlines():
        m = re.match(r"^([A-Z][A-Za-z ]{1,40}):", line)
        if m and m.group(1) not in P.ALLOWED_ROLES:
            bad.append(m.group(1))
    return bad


def clean_transcript(text):
    i = text.find("== PREPARED REMARKS ==")
    return text[i:].strip() if i >= 0 else text.strip()


def write_text_cache(cache, fin, con, llm, regenerate):
    """Model-written bodies, cached under _cache/ so the layout can be rewritten without new model calls."""
    fb = {(f["ticker"], f["q"]): f for f in fin}
    cb = {(c["ticker"], c["q"]): c for c in con}
    stats = {"model_calls": 0, "retries": 0, "reused": 0}
    os.makedirs(f"{cache}/transcripts", exist_ok=True)
    os.makedirs(f"{cache}/news", exist_ok=True)

    def full_job(args):
        t, name, sector, q = args
        path = f"{cache}/transcripts/{t}_{q}.txt"
        if not regenerate and os.path.exists(path):
            stats["reused"] += 1
            return
        sig = P.SIGNAL_REQUIREMENTS.get(t) if q == LATEST else None
        prompt = P.TRANSCRIPT_PROMPT.format(issuer_name=name, sector=sector, quarter=q,
                                            call_date=fb[(t, q)]["report_date"], facts=facts_text(fb[(t, q)], cb[(t, q)]),
                                            required=sig["transcript"] if sig else P.DEFAULT_TRANSCRIPT_REQUIREMENT,
                                            roles=", ".join(P.ALLOWED_ROLES))
        body = ""
        for _ in range(3):
            stats["model_calls"] += 1
            body = clean_transcript(llm(prompt, 3000))
            if not name_flags(body) and not speaker_flags(body) and \
                    (not sig or all(s.lower() in body.lower() for s in sig["must_contain"])):
                break
            stats["retries"] += 1
        with open(path, "w") as fh:
            fh.write(body + "\n")

    def summary_job(args):
        t, name, sector = args
        older = [q for q in QUARTERS if q not in FULL_TRANSCRIPT_QUARTERS]
        path = f"{cache}/transcripts/{t}_summaries.json"
        if not regenerate and os.path.exists(path):
            stats["reused"] += 1
            return
        qf = "\n\n".join(f"Quarter {q}:\n{facts_text(fb[(t, q)], cb[(t, q)])}" for q in older)
        data = {}
        for _ in range(3):
            stats["model_calls"] += 1
            try:
                data = parse_json(llm(P.SUMMARY_PROMPT.format(issuer_name=name, sector=sector, quarter_facts=qf), 2500))
                if all(q in data for q in older) and not any(name_flags(data[q]) for q in older):
                    break
            except Exception:
                pass
            stats["retries"] += 1
        with open(path, "w") as fh:
            json.dump(data, fh)

    def news_job(args):
        t, name, sector = args
        path = f"{cache}/news/{t}.json"
        if not regenerate and os.path.exists(path):
            stats["reused"] += 1
            return
        qf = "\n\n".join(f"Quarter {q}:\n{facts_text(fb[(t, q)], cb[(t, q)])}" for q in QUARTERS)
        sig = P.SIGNAL_REQUIREMENTS.get(t)
        items = []
        for _ in range(3):
            stats["model_calls"] += 1
            try:
                items = parse_json(llm(P.NEWS_PROMPT.format(
                    n=NEWS_PER_ISSUER, issuer_name=name, sector=sector, quarter_facts=qf,
                    required=sig["news"] if sig else P.DEFAULT_NEWS_REQUIREMENT), 6000))
                items = [i for i in items if i.get("quarter") in QUARTERS and i.get("headline") and i.get("body")]
                if len(items) >= NEWS_PER_ISSUER and not any(name_flags(i["headline"] + " " + i["body"]) for i in items):
                    break
            except Exception:
                pass
            stats["retries"] += 1
        with open(path, "w") as fh:
            json.dump(items[:NEWS_PER_ISSUER], fh)

    with ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(full_job, [(t, n, s, q) for t, n, s in ISSUERS for q in FULL_TRANSCRIPT_QUARTERS]))
        list(ex.map(summary_job, ISSUERS))
        list(ex.map(news_job, ISSUERS))
    return stats


def migrate_legacy_text(root, cache):
    """One-time: move text written under the pre-D-035 layout into _cache/ so it is not regenerated."""
    moved = 0
    os.makedirs(f"{cache}/transcripts", exist_ok=True)
    os.makedirs(f"{cache}/news", exist_ok=True)
    for t, _, _ in ISSUERS:
        for q in FULL_TRANSCRIPT_QUARTERS:
            old, new = f"{root}/transcripts/{t}_{q}.txt", f"{cache}/transcripts/{t}_{q}.txt"
            if os.path.exists(old) and not os.path.exists(new):
                with open(new, "w") as fh:
                    fh.write(clean_transcript(open(old).read()) + "\n")
                moved += 1
        new = f"{cache}/transcripts/{t}_summaries.json"
        olds = {q: f"{root}/transcripts/{t}_{q}.txt" for q in QUARTERS if q not in FULL_TRANSCRIPT_QUARTERS}
        if not os.path.exists(new) and all(os.path.exists(o) for o in olds.values()):
            data = {q: open(o).read().split("== SUMMARY ==", 1)[-1].strip() for q, o in olds.items()}
            with open(new, "w") as fh:
                json.dump(data, fh)
            moved += 1
        old, new = f"{root}/news/_parts/{t}.json", f"{cache}/news/{t}.json"
        if os.path.exists(old) and not os.path.exists(new):
            shutil.copyfile(old, new)
            moved += 1
    return moved


def placeholder_cache(cache):
    """--skip_text: deterministic stand-in text so the layout and checks can be tested without the model."""
    os.makedirs(f"{cache}/transcripts", exist_ok=True)
    os.makedirs(f"{cache}/news", exist_ok=True)
    for t, name, _ in ISSUERS:
        for q in FULL_TRANSCRIPT_QUARTERS:
            req = P.SIGNAL_REQUIREMENTS.get(t, {}).get("must_contain", []) if q == LATEST else []
            with open(f"{cache}/transcripts/{t}_{q}.txt", "w") as fh:
                fh.write("== PREPARED REMARKS ==\nChief Executive Officer: placeholder " + " ".join(req) +
                         "\n\n== Q&A ==\nAnalyst: placeholder?\nChief Financial Officer: placeholder.\n")
        with open(f"{cache}/transcripts/{t}_summaries.json", "w") as fh:
            json.dump({q: "placeholder summary" for q in QUARTERS if q not in FULL_TRANSCRIPT_QUARTERS}, fh)
        with open(f"{cache}/news/{t}.json", "w") as fh:
            json.dump([{"quarter": QUARTERS[i % 8], "headline": f"placeholder {i}", "body": "placeholder"}
                       for i in range(NEWS_PER_ISSUER)], fh)


# ------------------------------------------------------------------ export writers
def period_dir(root, feed, q):
    base = f"{root}/_holdback" if q == HOLDBACK else root
    return f"{base}/{feed}/period={q}"


def write_csv(path, header, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows([["" if v is None else v for v in r] for r in rows])


def build_news(cache, fin, rng):
    report = {(f["ticker"], f["q"]): date.fromisoformat(f["report_date"]) for f in fin}
    by_period, n = {q: [] for q in QUARTERS}, 0
    for t, _, _ in ISSUERS:
        with open(f"{cache}/news/{t}.json") as fh:
            items = json.load(fh)
        seen = {}
        for it in items:
            q = it["quarter"]
            k = seen.get(q, 0)
            seen[q] = k + 1
            rd = datetime.combine(report[(t, q)], datetime.min.time())
            # the first 3 items per issuer-quarter go out on the evening of the report (usable by 07:00 next day)
            ts = rd + timedelta(hours=18 + rng.randint(0, 5), minutes=rng.randint(0, 59)) if k < 3 else \
                rd + timedelta(days=rng.randint(1, 30), hours=rng.randint(6, 20), minutes=rng.randint(0, 59))
            n += 1
            row = {"id": f"N-{n:06d}", "tkr": t, "ts": ts.isoformat(timespec="seconds"),
                   "hl": it["headline"].strip(), "body": it["body"].strip(), "src": "Synthetic Newswire"}
            late = (t in F6_LATE_NEWS and q == PRIOR and k == 0)
            by_period[LATEST if late else q].append(row)   # F6: delivered one period late
    for k in range(F4_COUNT):  # F4: ticker outside the coverage list
        n += 1
        by_period[LATEST].append({"id": f"N-{n:06d}", "tkr": F4_UNKNOWN_TICKER,
                                  "ts": (datetime(2026, 10, 23, 9, 30) + timedelta(days=4 * k)).isoformat(timespec="seconds"),
                                  "hl": f"Market update {k + 1} for an issuer outside the coverage list",
                                  "body": "A short market update tagged with a ticker that is not in the coverage list.",
                                  "src": "Synthetic Newswire"})
    for q in by_period:
        by_period[q].sort(key=lambda r: r["ts"])
    return by_period


def write_exports(root, cache, coverage, fin_rows, con, news_by_period):
    for d in ["coverage", "_manifests", "_holdback"] + FEEDS:      # full overwrite: reruns are safe
        shutil.rmtree(f"{root}/{d}", ignore_errors=True)
    for legacy in ["issuers", "financials", "consensus"]:          # layout before D-035
        shutil.rmtree(f"{root}/{legacy}", ignore_errors=True)
    fb = {(f["ticker"], f["q"]): f for f in fin_rows}
    write_csv(f"{root}/coverage/coverage.csv", ["IssuerTicker", "IssuerName", "SectorCode", "CoverageStart", "IsSynthetic"],
              [[c["ticker"], c["name"], SECTOR_CODE[c["sector"]], c["start"], "Y"] for c in coverage])
    manifests = {}
    for q in QUARTERS:
        fr = [f for f in fin_rows if f["q"] == q]
        write_csv(f"{period_dir(root, 'fundamentals', q)}/fundamentals_{q}.csv",
                  ["TICKER", "FISCAL_PERIOD", "RPT_DT", "REV_USD_MM", "EPS_DIL", "GM_PCT", "PCL_USD_MM", "NCO_RATIO_PCT",
                   "COMP_SALES_PCT", "INV_YOY_PCT", "GUIDE_NQ_REV_USD_MM"],
                  [[f["ticker"], f["q"], f["report_date"].replace("-", ""), f["rev"], f["eps"], f["gm"], f["prov"],
                    f["nco"], f["comps"], f["inv"], f["guide"]] for f in fr])
        uniq = {(f["ticker"], f["q"]): f for f in fr}
        fund_count = F2_MANIFEST[2] if (F2_MANIFEST[0], F2_MANIFEST[1]) == ("fundamentals", q) else len(fr)
        cr = [c for c in con if c["q"] == q]
        write_csv(f"{period_dir(root, 'estimates', q)}/estimates_{q}.csv",
                  ["symbol", "period_id", "eps_mean", "rev_mean_musd", "nq_rev_mean_musd", "num_est", "snapshot_date"],
                  [[c["symbol"], q, c["eps"], c["rev"], c["next"], c["n_est"], c["as_of"]] for c in cr])
        tdir = period_dir(root, "transcripts", q)
        os.makedirs(tdir, exist_ok=True)
        for t, name, _ in ISSUERS:
            hdr = (f"TICKER: {t}\nISSUER: {name} (synthetic)\nQUARTER: {q}\n"
                   f"CALL_DATE: {fb[(t, q)]['report_date']}\n")
            if q in FULL_TRANSCRIPT_QUARTERS:
                body = open(f"{cache}/transcripts/{t}_{q}.txt").read()
                txt = hdr + "TYPE: full\n\n" + body
            else:
                summ = json.load(open(f"{cache}/transcripts/{t}_summaries.json")).get(q, "")
                txt = hdr + "TYPE: summary\n\n== SUMMARY ==\n" + summ.strip() + "\n"
            with open(f"{tdir}/{t}_{q}.txt", "w") as fh:
                fh.write(txt)
        ndir = period_dir(root, "news", q)
        os.makedirs(ndir, exist_ok=True)
        with open(f"{ndir}/news_{q}.jsonl", "w") as fh:
            for r in news_by_period[q]:
                fh.write(json.dumps(r) + "\n")
        manifests[q] = [
            {"feed": "fundamentals", "period": q, "file": f"fundamentals_{q}.csv", "record_count": fund_count,
             "sum_REV_USD_MM": round(sum(f["rev"] for f in uniq.values()), 1)},
            {"feed": "estimates", "period": q, "file": f"estimates_{q}.csv", "record_count": len(cr),
             "sum_eps_mean": round(sum(c["eps"] for c in cr), 2)},
            {"feed": "transcripts", "period": q, "file_count": len(ISSUERS)},
            {"feed": "news", "period": q, "file": f"news_{q}.jsonl", "record_count": len(news_by_period[q])},
        ]
    for q, ms in manifests.items():  # manifests last, after every data file (prompt step 6)
        mdir = period_dir(root, "_manifests", q)
        os.makedirs(mdir, exist_ok=True)
        for m in ms:
            with open(f"{mdir}/{m['feed']}_manifest.json", "w") as fh:
                json.dump(m, fh)


def release(root):
    """Copy the held-back period into the live folders: data feeds first, manifests last."""
    copied = []
    for feed in FEEDS + ["_manifests"]:
        src, dst = f"{root}/_holdback/{feed}/period={HOLDBACK}", f"{root}/{feed}/period={HOLDBACK}"
        shutil.rmtree(dst, ignore_errors=True)
        shutil.copytree(src, dst)
        copied.append({"feed": feed, "files": len(os.listdir(dst))})
    return copied


def inventory(root):
    out = {}
    for dirpath, _, files in os.walk(root):
        rel = os.path.relpath(dirpath, root)
        if files and not rel.startswith("_cache"):
            out[rel] = {"files": len(files), "bytes": sum(os.path.getsize(os.path.join(dirpath, f)) for f in files)}
    return dict(sorted(out.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalog", default="capm_research_copilot_catalog")
    ap.add_argument("--schema", default="research")
    ap.add_argument("--volume", default="raw_landing")
    ap.add_argument("--model", default="databricks-claude-opus-5-5")
    ap.add_argument("--mode", default="generate", choices=["generate", "release"])
    ap.add_argument("--regenerate_text", default="false")
    ap.add_argument("--out_dir", default=None)
    ap.add_argument("--skip_text", action="store_true")
    a = ap.parse_args()
    root = a.out_dir or f"/Volumes/{a.catalog}/{a.schema}/{a.volume}"

    if a.mode == "release":
        summary = {"task": "release_period", "period": HOLDBACK, "copied": release(root)}
        print("RUN_SUMMARY " + json.dumps(summary))
        return

    rng = random.Random(SEED)
    coverage, fin, con = generate_numbers(rng)
    fin_rows = apply_planted(fin, con)
    cache = f"{root}/_cache"
    stats = {"model_calls": 0, "retries": 0, "reused": 0}
    if a.skip_text:
        placeholder_cache(cache)
    else:
        migrated = 0 if a.regenerate_text.lower() == "true" else migrate_legacy_text(root, cache)
        stats = write_text_cache(cache, fin, con, make_llm(a.model), a.regenerate_text.lower() == "true")
        stats["migrated_from_old_layout"] = migrated
    news = build_news(cache, fin, random.Random(SEED + 1))
    write_exports(root, cache, coverage, fin_rows, con, news)

    # text checks on the model-written bodies (the planted-count checks run on the files: tools/verify_landing.py)
    flagged, speakers, facts = [], [], {}
    for t, _, _ in ISSUERS:
        for q in FULL_TRANSCRIPT_QUARTERS:
            body = open(f"{cache}/transcripts/{t}_{q}.txt").read()
            flagged += name_flags(body)
            speakers += speaker_flags(body)
        flagged += sum((name_flags(v) for v in json.load(open(f"{cache}/transcripts/{t}_summaries.json")).values()), [])
    for t, req in P.SIGNAL_REQUIREMENTS.items():
        body = open(f"{cache}/transcripts/{t}_{LATEST}.txt").read().lower()
        facts[t] = all(s.lower() in body for s in req["must_contain"])
    for rows in news.values():
        for r in rows:
            flagged += name_flags(r["hl"] + " " + r["body"])
    text_checks = {"no_real_names": not flagged and not speakers, "flagged": sorted(set(flagged))[:20],
                   "unknown_speakers": sorted(set(speakers))[:20], "planted_facts_in_text": facts}
    ok = text_checks["no_real_names"] and all(facts.values())
    summary = {"task": "generate", "root": root, "seed": SEED, "model": None if a.skip_text else a.model,
               "text": stats, "text_checks": text_checks, "inventory": inventory(root), "all_text_checks_pass": ok}
    print("RUN_SUMMARY " + json.dumps(summary))
    if not ok:
        raise SystemExit("Text checks failed; see RUN_SUMMARY above.")


if __name__ == "__main__":
    main()
