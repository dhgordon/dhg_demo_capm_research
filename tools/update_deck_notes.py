"""Copy the per-slide script blocks from deck/roleplay-run-sheet.md into the deck's speaker notes (Google Slides) and
deck/speaker_notes.md, so the run sheet and the notes never drift apart.
Usage: GTOKEN=<google oauth token> python3 -I tools/update_deck_notes.py <presentation-id>
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PRES, TOKEN = sys.argv[1], os.environ["GTOKEN"]
API = f"https://slides.googleapis.com/v1/presentations/{PRES}"


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "x-goog-user-project": "gcp-sandbox-field-eng",
                                          "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req))


sheet = open(os.path.join(ROOT, "deck", "roleplay-run-sheet.md")).read()
blocks = re.findall(r"^### Slide (\d+) — (.+?)\n(.*?)(?=^### |^---|^## )", sheet, flags=re.S | re.M)
assert [int(b[0]) for b in blocks] == list(range(1, 13)), [b[0] for b in blocks]
notes = [(t.strip(), "[YOUR WORDS]\n" + re.sub(r"\*", "", body).strip()) for _, t, body in blocks]

d = call("GET", API)
assert len(d["slides"]) == 12
reqs = []
for s, (_, text) in zip(d["slides"], notes):
    nid = s["slideProperties"]["notesPage"]["notesProperties"]["speakerNotesObjectId"]
    el = next((e for e in s["slideProperties"]["notesPage"].get("pageElements", []) if e["objectId"] == nid), {})
    if any(te.get("textRun", {}).get("content", "").strip() for te in el.get("shape", {}).get("text", {}).get("textElements", [])):
        reqs.append({"deleteText": {"objectId": nid, "textRange": {"type": "ALL"}}})
    reqs.append({"insertText": {"objectId": nid, "text": text}})
call("POST", API + ":batchUpdate", {"requests": reqs})

md = ["# Business deck — slide titles and speaker notes", "",
      "The speaker notes are the per-slide script from deck/roleplay-run-sheet.md (Say, Point, Lead, Ready), drafts marked [YOUR WORDS]. "
      "Figures come from evidence/HEADLINES.md, or are labelled with their source or as illustrative assumptions (USE_CASE.md §6). Synthetic data only.", ""]
for i, (t, text) in enumerate(notes, start=1):
    md += [f"## {i}. {t}", "", text, ""]
open(os.path.join(ROOT, "deck", "speaker_notes.md"), "w").write("\n".join(md))
print(json.dumps({"slides_updated": len(notes)}))
