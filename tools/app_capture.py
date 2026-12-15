"""Fetch an app page as the signed-in CLI user and print its visible text (for evidence). The token is never printed.
Usage: python3 -I tools/app_capture.py --profile <p> <route> [--table]   (--table prints the first table as Markdown)
"""
import argparse
import html
import json
import re
import subprocess
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--profile", required=True)
ap.add_argument("route")
ap.add_argument("--table", action="store_true")
a = ap.parse_args()
run = lambda *c: json.loads(subprocess.run(["databricks", *c, "--profile", a.profile, "-o", "json"], capture_output=True, text=True, check=True).stdout)  # noqa: E731
name = run("bundle", "summary", "-t", "dev")["resources"]["apps"]["research_workbench"]["name"]
url = run("apps", "get", name)["url"]
tok = run("auth", "token")["access_token"]
req = urllib.request.Request(url + a.route, headers={"Authorization": f"Bearer {tok}"})
page = urllib.request.urlopen(req, timeout=120).read().decode()
clean = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()  # noqa: E731
email = re.compile(r"[A-Za-z0-9._%+-]+@databricks\.com")
who = clean(re.search(r'<span class="who">(.*?)</span>\s*</header>', page, re.S).group(1))
print("Signed in as:", email.sub("<user>", who))
if a.table:
    t = re.search(r"<table>(.*?)</table>", page, re.S).group(1)
    rows = [[clean(c) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)] for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S)]
    print("| " + " | ".join(rows[0]) + " |\n|" + "---|" * len(rows[0]))
    for r in rows[1:]:
        print("| " + " | ".join(r) + " |")
    notes = re.findall(r'<p class="note">(.*?)</p>', page, re.S)
    for n in notes:
        print("\nNote shown:", clean(n))
else:
    print(email.sub("<user>", clean(re.sub(r"<style.*?</style>", "", page, flags=re.S)))[:3000])
