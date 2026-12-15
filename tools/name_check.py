"""Check proposed fictional issuer names and tickers against US exchange symbol lists.

Usage:
  curl -s -o <dir>/nasdaqlisted.txt https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt
  curl -s -o <dir>/otherlisted.txt  https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt
  python3 -I tools/name_check.py <dir> Name1:TICK1 Name2:TICK2 ...

Prints one line per candidate plus a JSON summary. A web search for each name is
also done separately, and the result is recorded in evidence/name_check.md.
"""
import json
import sys


def load(d):
    syms, names = {}, []
    for f in ("nasdaqlisted.txt", "otherlisted.txt"):
        with open(f"{d}/{f}", encoding="utf-8", errors="ignore") as fh:
            for line in fh.read().splitlines()[1:]:
                p = line.split("|")
                if len(p) > 2 and not line.startswith("File Creation Time"):
                    syms[p[0].upper()] = p[1]
                    names.append(p[1].lower())
    return syms, names


def main():
    d, pairs = sys.argv[1], [a.split(":") for a in sys.argv[2:]]
    syms, names = load(d)
    results = []
    for name, tick in pairs:
        hits = [n for n in names if name.lower() in n]
        r = {"name": name, "ticker": tick, "listed_name_hits": len(hits), "ticker_in_use": tick in syms}
        results.append(r)
        print(f"{name:12} {tick:5} listed_name_hits={r['listed_name_hits']} ticker_in_use={r['ticker_in_use']}")
    clean = sum(1 for r in results if not r["listed_name_hits"] and not r["ticker_in_use"])
    print(json.dumps({"symbols_checked": len(syms), "candidates": len(results), "clean": clean}))


if __name__ == "__main__":
    main()
