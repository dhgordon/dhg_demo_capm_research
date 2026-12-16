"""Build the business deck (12 slides) in a copy of the Databricks corporate template, through the Google Slides API.

Every number on a slide comes from evidence/HEADLINES.md, or is labelled with its source or as an illustrative
assumption from USE_CASE.md §6 (builder decision, deck outline option a). Speaker notes are drafts marked [YOUR WORDS].

Usage: GTOKEN=<google oauth token> python3 -I tools/build_deck.py <template-file-id>   (copies the template, then builds the copy)
Also writes deck/speaker_notes.md (the slide text and notes, because the PDF has no notes).
After a rebuild, run tools/update_deck_notes.py to replace these first-draft notes with the run-sheet script.
"""
import json
import os
import sys
import urllib.request

TEMPLATE = sys.argv[1]  # "TEMPLATE Databricks Corporate Slide 2025" in Google Drive
TOKEN = os.environ["GTOKEN"]
EMU = 914400
FONT = "DM Sans"
LAYOUT_CONTENT = "g324ba092b07_3_45"  # 7 Content A - Basic (light master)


def call(method, url, body=None):
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {TOKEN}", "x-goog-user-project": "gcp-sandbox-field-eng",
                                          "Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(req))
    except urllib.error.HTTPError as e:
        msg = f"{e.code}: {e.read().decode()[:2000]}"
        if globals().get("PRES") and "drive/v3" not in url:  # a failed build leaves no half-built copy behind
            call("PATCH", f"https://www.googleapis.com/drive/v3/files/{PRES}?supportsAllDrives=true", {"trashed": True})
        sys.exit(msg)


def batch(reqs):
    for i in range(0, len(reqs), 400):
        call("POST", API + ":batchUpdate", {"requests": reqs[i:i + 400]})


def theme(name):
    return {"opaqueColor": {"themeColor": name}}


def fill(name):
    return {"solidFill": {"color": {"themeColor": name}}}


def xf(x, y, w, h):
    return {"size": {"width": {"magnitude": int(w * EMU), "unit": "EMU"}, "height": {"magnitude": int(h * EMU), "unit": "EMU"}},
            "transform": {"scaleX": 1, "scaleY": 1, "translateX": int(x * EMU), "translateY": int(y * EMU), "unit": "EMU"}}


def styled_text(oid, paras, align="START", cell=None, space=6):
    """paras: list of (text, size, color, bold). Base style on ALL first, then each paragraph range."""
    text = "\n".join(p[0] for p in paras)
    loc = {"cellLocation": cell} if cell else {}
    r = [{"insertText": {"objectId": oid, "text": text, "insertionIndex": 0, **loc}},
         {"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "ALL"},
                              "style": {"fontFamily": FONT, "fontSize": {"magnitude": paras[0][1], "unit": "PT"},
                                        "foregroundColor": theme("DARK1"), "bold": False},
                              "fields": "fontFamily,fontSize,foregroundColor,bold"}},
         {"updateParagraphStyle": {"objectId": oid, **loc, "textRange": {"type": "ALL"},
                                   "style": {"alignment": align, "spaceBelow": {"magnitude": space, "unit": "PT"}, "lineSpacing": 100},
                                   "fields": "alignment,spaceBelow,lineSpacing"}}]
    pos = 0
    for t, size, color, bold in paras:
        end = pos + len(t) + 1  # include the newline (or the API's trailing newline on the last paragraph)
        r.append({"updateTextStyle": {"objectId": oid, **loc, "textRange": {"type": "FIXED_RANGE", "startIndex": pos, "endIndex": end},
                                      "style": {"fontFamily": FONT, "fontSize": {"magnitude": size, "unit": "PT"},
                                                "foregroundColor": theme(color), "bold": bold},
                                      "fields": "fontFamily,fontSize,foregroundColor,bold"}})
        pos = end
    return r


def box(sid, oid, x, y, w, h, paras, bg=None, outline=None, align="START", valign="TOP", shape="RECTANGLE", space=6):
    """A shape that holds its own text (no text boxes layered over shapes)."""
    props = {"contentAlignment": valign, "autofit": {"autofitType": "NONE"}}
    fields = "contentAlignment,autofit.autofitType"
    props["shapeBackgroundFill"] = fill(bg) if bg else {"propertyState": "NOT_RENDERED"}
    fields += ",shapeBackgroundFill"
    props["outline"] = ({"outlineFill": fill(outline), "weight": {"magnitude": 1, "unit": "PT"}} if outline else {"propertyState": "NOT_RENDERED"})
    fields += ",outline"
    r = [{"createShape": {"objectId": oid, "shapeType": shape, "elementProperties": {"pageObjectId": sid, **xf(x, y, w, h)}}},
         {"updateShapeProperties": {"objectId": oid, "shapeProperties": props, "fields": fields}}]
    if paras:
        r += styled_text(oid, paras, align, space=space)
    return r


def bar(sid, oid, x, y, w, color="DARK2", h=0.06):
    return box(sid, oid, x, y, w, h, None, bg=color)


def table(sid, oid, x, y, w, rows, colw, size=15, header_bg="ACCENT1"):
    nr, nc = len(rows), len(rows[0])
    r = [{"createTable": {"objectId": oid, "rows": nr, "columns": nc, "elementProperties": {"pageObjectId": sid, **xf(x, y, w, 0.5 * nr)}}}]
    for c, cw in enumerate(colw):
        r.append({"updateTableColumnProperties": {"objectId": oid, "columnIndices": [c],
                                                  "tableColumnProperties": {"columnWidth": {"magnitude": int(cw * EMU), "unit": "EMU"}},
                                                  "fields": "columnWidth"}})
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            head = i == 0
            r += styled_text(oid, [(val, size, "LIGHT1" if head else "DARK1", head or j == 0)], cell={"rowIndex": i, "columnIndex": j}, space=0)
    r.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": 1, "columnSpan": nc},
                                            "tableCellProperties": {"tableCellBackgroundFill": fill(header_bg)}, "fields": "tableCellBackgroundFill"}})
    r.append({"updateTableCellProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 1, "columnIndex": 0}, "rowSpan": nr - 1, "columnSpan": nc},
                                            "tableCellProperties": {"tableCellBackgroundFill": fill("LIGHT1"), "contentAlignment": "MIDDLE"},
                                            "fields": "tableCellBackgroundFill,contentAlignment"}})
    r.append({"updateTableBorderProperties": {"objectId": oid, "tableRange": {"location": {"rowIndex": 0, "columnIndex": 0}, "rowSpan": nr, "columnSpan": nc},
                                              "borderPosition": "ALL", "tableBorderProperties": {"tableBorderFill": fill("LIGHT2"), "weight": {"magnitude": 1, "unit": "PT"}},
                                              "fields": "tableBorderFill,weight"}})
    return r


# ---------------------------------------------------------------- content (slides 2-11 use the Content A - Basic layout)
CW, X0 = 11.66, 0.83  # content width and left edge
SLIDES = []


def slide(title, subtitle, notes, build):
    SLIDES.append({"title": title, "subtitle": subtitle, "notes": notes, "build": build})


def kpi(sid, k, x, y, w, h, big, label):
    return bar(sid, f"{sid}_k{k}b", x, y, w) + box(sid, f"{sid}_k{k}", x, y + 0.06, w, h - 0.06,
                                                    [(big, 34, "DARK2", True), (label, 16, "DARK1", False)], bg="LIGHT1", outline="LIGHT2")


def s2(sid):
    w, g, y = 2.75, 0.22, 2.2
    items = [("15 of 15", "reporting issuers had a sourced draft by morning"),
             ("10 min 12 s", "from data landing to a refreshed queue, governed tables and review records (excludes model time)"),
             ("8 of 8", "planted data problems caught; 31 of 32 feed-periods reconciled, with the 1 expected break"),
             ("15 of 15", "Genie benchmark questions match the ground truth")]
    r = []
    for k, (big, label) in enumerate(items):
        r += kpi(sid, k, X0 + k * (w + g), y, w, 2.6, big, label)
    r += box(sid, f"{sid}_ask", X0, 5.15, CW, 0.95, [("The ask: a one-sector pilot over one earnings season", 24, "LIGHT1", True)],
             bg="ACCENT1", valign="MIDDLE", align="CENTER")
    return r


slide("15 of 15 drafts by morning, the full refresh in 10 minutes, and every planted data problem caught",
      "The answer up front, measured on synthetic data in a live workspace",
      """[YOUR WORDS] Lead with the outcome. Every issuer that reported overnight had a sourced draft by morning: 15 of 15. From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s (this run reused the drafts, so it excludes model time; generating the 15 drafts took 75.5 s of task time). Every planted data problem was caught: 8 of 8; 31 of 32 feed-periods reconciled, with the 1 expected break. Genie answers coverage questions correctly: 15 of 15 benchmark questions match the ground truth. All of this is synthetic data, measured live. The ask is a one-sector pilot over one earnings season. Sources: evidence/HEADLINES.md H1, H2, H3, H5.""",
      s2)


def s3(sid):
    r = bar(sid, f"{sid}_bb", X0, 2.2, 4.3) + box(sid, f"{sid}_big", X0, 2.26, 4.3, 2.95,
                                                  [("16 hours", 60, "DARK2", True),
                                                   ("of analyst and associate work per issuer update, spread over about 2 days", 20, "DARK1", False),
                                                   ("Illustrative assumption for a firm like this (USE_CASE.md)", 15, "ACCENT5", False)],
                                                  bg="LIGHT1", outline="LIGHT2")
    items = [("Gathering is most of the job", "One estimate puts sell-side analysts' manual collection and analysis at up to 30–40% of their time (Capco, 2025)."),
             ("Research is assessed on quality", "UK and EU payment rules now require explicit assessment of research quality and its value."),
             ("Clients have an alternative", "44% of institutional investors trust AI summaries as much as sell-side summaries (Brunswick, 2026)."),
             ("Coverage grows only with headcount", "And the firm faces a hiring freeze (assumption).")]
    x, w, y, h = X0 + 4.6, CW - 4.6, 2.2, 0.98
    for k, (head, body) in enumerate(items):
        r += box(sid, f"{sid}_i{k}", x, y + k * (h + 0.06), w, h, [(head, 17, "ACCENT1", True), (body, 15, "DARK1", False)], space=2)
    return r


slide("An issuer update takes 2 days, and clients won't wait", "The problem, and why now",
      """[YOUR WORDS] The pain in one number: about 16 hours of analyst and associate work per update, over about 2 days. That number is an illustrative assumption for a firm like this, not a measurement. Most of it is gathering and reading: one industry estimate (Capco Institute Journal 61, 2025) puts the time sell-side analysts spend manually collecting and analyzing research at up to 30–40%. Why now: the UK (from 1 August 2024) and the EU Listing Act changed research-payment rules, and both require explicit assessment of research quality and its value. Clients have an alternative to a late update: in Brunswick's 2026 survey, 44% of institutional investors said they trust AI summaries of financial content as much as sell-side summaries. And coverage only grows by adding analysts, during a hiring freeze (assumption). Sources: USE_CASE.md §2 and §3.""",
      s3)


def s4(sid):
    rows = [["Step", "Today", "Tomorrow"],
            ["Gathering", "Associates copy financials and consensus into spreadsheets", "Results, consensus, transcripts and news land and are cleaned automatically"],
            ["Triage", "Issuers are worked in calendar order, so big surprises wait", "A morning queue ranked by transparent rules, plus a call-tone flag"],
            ["Drafting", "Read everything, then write from a blank page", "Start from a sourced draft, then edit and approve"],
            ["Oversight", "Ask associates for status; answers take days", "Ask Genie in plain language; answers in seconds"]]
    return table(sid, f"{sid}_tbl", X0, 2.2, CW, rows, [2.0, 4.83, 4.83], size=18)


slide("Analysts stop gathering and start reviewing", "Today versus tomorrow",
      """[YOUR WORDS] Walk the four steps. Gathering: today an associate copies financials and consensus from a vendor terminal into spreadsheets; tomorrow the data lands and is cleaned before the analyst starts. Triage: today issuers are worked in calendar order; tomorrow a morning queue ranks them by transparent rules (surprise against consensus and guidance, plus a GenAI flag for cautious call tone). Drafting: today the analyst writes from a blank page; tomorrow they start from a sourced draft, edit it and approve it. Oversight: today the Head of Research asks associates for status; tomorrow they ask Genie. Source: USE_CASE.md §5.""",
      s4)


def s5(sid):
    steps = [("Vendor files land", "financials, consensus, transcripts, news", False),
             ("Clean and reconcile", "quality rules, quarantine, control totals", False),
             ("Score and rank", "surprise against consensus, plus call tone", False),
             ("Sourced draft", "every claim cites its source", False),
             ("Review", "the analyst edits in the app", True),
             ("Approve", "recorded with who and when", True)]
    w, g, y, h = 1.72, 0.268, 2.45, 2.3
    r = []
    for k, (head, body, person) in enumerate(steps):
        x = X0 + k * (w + g)
        r += box(sid, f"{sid}_s{k}", x, y, w, h, [(f"{k + 1}", 24, "LIGHT1" if person else "DARK2", True), (head, 17, "LIGHT1" if person else "DARK1", True),
                                                  (body, 15, "LIGHT1" if person else "DARK1", False)],
                 bg="DARK2" if person else "LIGHT1", outline=None if person else "LIGHT2", space=4)
        if k < 5:
            r += box(sid, f"{sid}_a{k}", x + w + 0.03, y + h / 2 - 0.15, g - 0.06, 0.3, None, bg="ACCENT5", shape="RIGHT_ARROW")
    auto_w = 4 * w + 3 * g
    r += bar(sid, f"{sid}_l1b", X0, 5.0, auto_w, color="ACCENT1") + box(sid, f"{sid}_l1", X0, 5.1, auto_w, 0.5,
                                                                         [("Automated: one Lakeflow Job, started when the files land", 16, "ACCENT1", True)], align="CENTER")
    px = X0 + 4 * (w + g)
    r += bar(sid, f"{sid}_l2b", px, 5.0, 2 * w + g) + box(sid, f"{sid}_l2", px, 5.1, 2 * w + g, 0.5, [("A person", 16, "DARK2", True)], align="CENTER")
    return r


slide("One flow from vendor file to analyst approval; people step in only to review and approve",
      "From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s (excludes model time)",
      """[YOUR WORDS] One connected flow. Raw vendor files land in a governed volume, one folder per quarter, with control-total manifests written last. Their arrival starts one Lakeflow Job: the pipeline cleans and reconciles, an explainable score ranks the issuers, and GenAI writes a tone flag and a sourced draft for each. Only the last two steps need a person: the analyst reviews and edits in the app, then approves, and the approval is recorded with who and when. The measured run: from the data landing to a refreshed queue, governed tables and review records in 10 min 12 s, excluding model time because the drafts were reused (evidence/HEADLINES.md H2).""",
      s5)


def s6(sid):
    stops = [("Data lands", "The 2026Q3 drop arrives and one job runs end to end",
              "Bad rows quarantined with reasons; 31 of 32 feed-periods reconcile, with 1 expected break"),
             ("Morning queue", "Issuers ranked by an explainable score",
              "The top 3 are ZDRV, ZFNW and ZPRV; calendar order ranks them 4, 5, 6"),
             ("Issuer review", "Open a sourced draft, edit it, approve it",
              "Every claim cites a fact, transcript or news item; approval writes a history row"),
             ("Ask Genie", "Coverage questions in plain language",
              "The same answer as the queue; a Sales reader sees unpublished fields masked")]
    w, g, y, h = 2.75, 0.22, 2.2, 3.45
    r = []
    for k, (head, what, watch) in enumerate(stops):
        x = X0 + k * (w + g)
        r += bar(sid, f"{sid}_b{k}", x, y, w) + box(sid, f"{sid}_c{k}", x, y + 0.06, w, h - 0.06,
                                                    [(f"Stop {k + 1}", 15, "ACCENT5", True), (head, 20, "DARK1", True), (what, 15, "DARK1", False),
                                                     ("Watch for", 15, "DARK2", True), (watch, 15, "DARK1", False)], bg="LIGHT1", outline="LIGHT2", space=6)
    return r


slide("What you're about to see: four stops in about 15 minutes", "The demo",
      """[YOUR WORDS] Set up the demo so they know what to look for. Stop 1: the 2026Q3 drop lands and the job starts by itself; watch the quarantine and the reconciliation (31 of 32 feed-periods reconcile, with the 1 expected break). Stop 2: the morning queue; the top 3 are the 3 planted issuers, ZDRV, ZFNW and ZPRV, where calendar order would rank them 4, 5 and 6 (H4). Stop 3: an issuer's sourced draft; every claim cites its fact, transcript or news item, and approving writes a history row in Lakebase. Stop 4: Ask Genie as the Head of Research, then show that a Sales reader sees unpublished fields masked. All data is synthetic.""",
      s6)


def s7(sid):
    cols = [("Head of Capital Markets Research",
             [("Share of updates published within 24 hours", "Demo: 15 of 15 drafts ready by morning", "Pilot: measured; illustrative target from about 30% to 80% or more"),
              ("Cost per covered issuer", "Demo: not measurable on synthetic data", "Pilot: more issuers per team; illustrative 16 → 22 per analyst")]),
            ("Research team (analysts)",
             [("Median time from release to an approved update", "Demo: data landing to review records in 10 min 12 s (excludes model time)",
               "Pilot: measured from the app's draft, edit and approval timestamps"),
              ("Issuers covered per analyst", "Demo: not measurable on synthetic data", "Pilot: illustrative 16 → 22, with no new hires")])]
    w, g, y, h = 5.72, 0.22, 2.2, 3.35
    r = []
    for c, (who, kpis) in enumerate(cols):
        x = X0 + c * (w + g)
        paras = [(who, 20, "ACCENT1", True)]
        for kpi_name, demo, pilot in kpis:
            paras += [(kpi_name, 17, "DARK1", True), (demo, 15, "DARK1", False), (pilot, 15, "ACCENT5", False)]
        r += bar(sid, f"{sid}_b{c}", x, y, w) + box(sid, f"{sid}_c{c}", x, y + 0.06, w, h - 0.06, paras, bg="LIGHT1", outline="LIGHT2", space=5)
    return r


slide("Each leader's own KPI moves", "What the demo measured, and what the pilot will measure",
      """[YOUR WORDS] Each leader sees their own KPI. For the Head of Capital Markets Research: the share of issuer updates published within 24 hours, and the cost per covered issuer. For the Research team: the median time from release to an approved update, and issuers covered per analyst. The demo measured readiness (15 of 15 drafts by morning) and pipeline time (10 min 12 s, excluding model time). It cannot measure hours or cost on synthetic data, so the pilot measures them from the app's timestamps. The 30% to 80% and 16 to 22 figures are illustrative assumptions from USE_CASE.md §6, not results.""",
      s7)


def s8(sid):
    r = bar(sid, f"{sid}_bb", X0, 2.2, 3.9) + box(sid, f"{sid}_big", X0, 2.26, 3.9, 3.45,
                                                  [("$2.4M", 60, "DARK2", True), ("a year of analyst capacity freed", 20, "DARK1", True),
                                                   ("An assumption, not yet verified", 16, "DARK2", False),
                                                   ("1,600 updates a year × 10 hours saved each × $150 blended loaded cost an hour", 16, "DARK1", False)],
                                                  bg="LIGHT1", outline="LIGHT2")
    rows = [["Value driver", "Illustrative", "Assumption"],
            ["Hours per update", "16 → 6 hours", "Gathering and reading (about 8\u00a0h) mostly automated; drafting about 4\u00a0h → 2\u00a0h"],
            ["Release to publication", "Within 24 hours, not about 2 days", "About 6\u00a0h of preparation plus 2–4\u00a0h of review"],
            ["Or: coverage per analyst", "16 → 22 issuers", "Freed time reinvested in coverage: an alternative use, not extra value"]]
    r += table(sid, f"{sid}_tbl", X0 + 4.15, 2.2, CW - 4.15, rows, [1.9, 1.95, 3.66], size=15)
    r += box(sid, f"{sid}_foot", X0 + 4.15, 5.35, CW - 4.15, 0.5,
             [("Hours saved are not measured in this demo. The pilot measures them.", 15, "ACCENT5", False)])
    return r


slide("About $2.4M a year of analyst capacity, with every assumption on the slide", "Illustrative value at a firm like this, not yet verified",
      """[YOUR WORDS] Be explicit that this is illustrative. About $2.4M a year of analyst capacity freed (an assumption, not yet verified): 1,600 updates a year, times 10 hours saved each, times $150 blended loaded cost an hour (USE_CASE.md §6, evidence/HEADLINES.md H6). The 10 hours come from 16 hours down to 6: gathering and reading are mostly automated, and drafting halves with a sourced first draft. The firm can take the same capacity as coverage instead, 16 to 22 issuers per analyst; that is an alternative use, not extra value. Hours saved are not measured in a synthetic demo (EVAL_PROTOCOL.md §1); the pilot measures them.""",
      s8)


def s9(sid):
    cards = [("Governed by Unity Catalog", "An analyst sees only their sector. Sales sees results, but not unpublished scores, reasons or tone. A non-admin identity is denied upstream tables."),
             ("Data checked before anyone reads it", "8 of 8 planted problems caught; 31 of 32 feed-periods reconciled, with the 1 expected break. Bad rows are quarantined with reasons."),
             ("AI checked and traceable", "Every draft claim cites its source. Four judges from a different model family; the evaluation protocol was written before the results."),
             ("Honest about the limits", "No “accurate, sourced draft” claim yet: 294 of 295 numbers match and sourcing is 14 of 15. A person approves every update.")]
    w, g, h = 5.72, 0.22, 1.6
    r = []
    for k, (head, body) in enumerate(cards):
        x, y = X0 + (k % 2) * (w + g), 2.2 + (k // 2) * (h + 0.22)
        r += bar(sid, f"{sid}_b{k}", x, y, w) + box(sid, f"{sid}_c{k}", x, y + 0.06, w, h - 0.06,
                                                    [(head, 19, "ACCENT1", True), (body, 15, "DARK1", False)], bg="LIGHT1", outline="LIGHT2")
    return r


slide("You can trust it because every claim is sourced, governed and checked, and we show where it fell short", "Governance, data quality, AI checks and traceability",
      """[YOUR WORDS] Four reasons to trust it. Governance: Unity Catalog applies a sector row filter and masks from an entitlements table, so an analyst sees only their sector and Sales sees results but not unpublished scores, reasons or tone; a non-admin service principal was denied the upstream tables. Data: 8 of 8 planted problems were caught, and 31 of 32 feed-periods reconciled with the 1 expected break. AI: every claim cites its source, and four judges from a different model family checked the drafts against a protocol written before the results. Limits: we make no "accurate, sourced draft" claim yet; after one iteration 294 of 295 numbers match and sourcing is 14 of 15 (evidence/05). A person approves every update.""",
      s9)


def s10(sid):
    tiles = [("Lakeflow", "Auto Loader ingest, 18 quality rules, quarantine and reconciliation; one job on a file-arrival trigger"),
             ("Unity Catalog", "Entitlements as data, a sector row filter and masks, tags and lineage"),
             ("GenAI and MLflow", "ai_query with a strict JSON schema at temperature 0; MLflow 3 evaluation"),
             ("Lakebase", "Review records, a history trigger, an upsert sync, and Lakehouse Sync back to Unity Catalog"),
             ("Genie", "A governed space over 2 tables, with 15 benchmark questions"),
             ("Databricks App", "A FastAPI workbench; every read runs as the signed-in person")]
    w, g, h = 3.74, 0.22, 1.5
    r = []
    for k, (head, body) in enumerate(tiles):
        x, y = X0 + (k % 3) * (w + g), 2.2 + (k // 3) * (h + 0.2)
        r += bar(sid, f"{sid}_b{k}", x, y, w) + box(sid, f"{sid}_t{k}", x, y + 0.06, w, h - 0.06,
                                                    [(head, 19, "ACCENT1", True), (body, 15, "DARK1", False)], bg="LIGHT1", outline="LIGHT2")
    r += box(sid, f"{sid}_foot", X0, 5.55, CW, 0.5, [("Serverless throughout · deployed as one bundle · synthetic data", 16, "ACCENT5", True)], align="CENTER")
    return r


slide("Six Databricks capabilities on one governed platform", "For the technical buyer",
      """[YOUR WORDS] For the technical buyer, one page. Lakeflow Spark Declarative Pipelines in SQL ingest five feeds with Auto Loader and apply 18 quality rules, with quarantine and reconciliation; one Lakeflow Job runs everything on a file-arrival trigger. Unity Catalog governs it all, with entitlements as data, a row filter and column masks, tags and lineage. GenAI uses ai_query with a strict JSON schema at temperature 0, evaluated with MLflow 3. Lakebase holds the review workflow, and Lakehouse Sync streams its history back to Unity Catalog. Genie answers coverage questions over two governed tables. The Databricks App runs every read as the signed-in person. Everything is serverless and deployed as one bundle. Code: the repository README.""",
      s10)


def s11(sid):
    cols = [("Phases", ["Weeks 1–3: connect the feeds and the coverage list", "The season: a shadow run alongside today's process", "2 weeks after: measure and decide"]),
            ("Success criteria", ["Median time from release to an approved update, against your baseline", "Share of updates published within 24 hours", "Zero unsourced claims in approved updates"]),
            ("What we need from you", ["Access to the vendor feeds and the coverage list", "One sector team of analysts", "A compliance reviewer", "Baseline publishing timestamps"])]
    w, g, y, h = 3.74, 0.22, 2.2, 3.0
    r = []
    for c, (head, items) in enumerate(cols):
        x = X0 + c * (w + g)
        r += bar(sid, f"{sid}_b{c}", x, y, w) + box(sid, f"{sid}_c{c}", x, y + 0.06, w, h - 0.06,
                                                    [(head, 20, "ACCENT1", True)] + [("• " + t, 16, "DARK1", False) for t in items],
                                                    bg="LIGHT1", outline="LIGHT2", space=8)
    return r


slide("Prove it in one sector over one earnings season", "A bounded pilot: one sector, 15 issuers",
      """[YOUR WORDS] Keep the pilot bounded: one sector of 15 issuers over one earnings season. Weeks 1 to 3: connect the vendor feeds and the coverage list. During the season: a shadow run alongside today's process, so nothing is published from the pilot without the normal review. Two weeks after the season: measure and decide. Success means the median time from release to an approved update beats your baseline, the share of updates published within 24 hours rises, and approved updates carry zero unsourced claims. From you: feed access, one sector team, a compliance reviewer, and your baseline publishing timestamps.""",
      s11)

CLOSE_NOTES = """[YOUR WORDS] Close on the decision. Choose the sector, and the next earnings season is the pilot. Next steps: agree the sector and the team, name a compliance reviewer, and share feed access and baseline timestamps, so set-up can start in week 1. Repeat the headline: every issuer that reported overnight had a sourced draft by morning, 15 of 15, on synthetic data."""
TITLE_NOTES = """[YOUR WORDS] Open with the change we deliver: every issuer that reports overnight has a sourced draft by morning, so analysts review instead of gather. Everything you will see runs on synthetic data: the research firm and all 15 issuers are invented and labelled "(synthetic)"."""


def clear(el):
    """deleteText only when the shape has text (the API rejects an empty range)."""
    has = any(te.get("textRun", {}).get("content", "").strip() for te in el.get("shape", {}).get("text", {}).get("textElements", []))
    return [{"deleteText": {"objectId": el["objectId"], "textRange": {"type": "ALL"}}}] if has else []


def main():
    global API, PRES
    PRES = call("POST", f"https://www.googleapis.com/drive/v3/files/{TEMPLATE}/copy?supportsAllDrives=true",
                {"name": "Research Copilot \u2014 business deck (synthetic demo)"})["id"]
    API = f"https://slides.googleapis.com/v1/presentations/{PRES}"
    print(json.dumps({"copied_to": PRES}), flush=True)
    d = call("GET", API)
    slides = d["slides"]
    title_sid, close_sid = slides[0]["objectId"], slides[5]["objectId"]
    assert slides[5]["slideProperties"]["layoutObjectId"] == "g32fee89b7b9_0_39"
    batch([{"deleteObject": {"objectId": s["objectId"]}} for s in slides if s["objectId"] not in (title_sid, close_sid)])

    # Title slide: replace every placeholder's text
    els = {e["shape"]["placeholder"].get("type") + str(e["shape"]["placeholder"].get("index", 0)): e
           for e in slides[0]["pageElements"] if "placeholder" in e.get("shape", {})}
    r = []
    for key, text in [("CENTERED_TITLE0", "Every issuer that reports overnight has a sourced draft by morning"),
                      ("SUBTITLE0", "Research Copilot for the earnings-day issuer update"), ("SUBTITLE1", "Synthetic demo · December 2026")]:
        r += clear(els[key]) + [{"insertText": {"objectId": els[key]["objectId"], "text": text}}]
    els = {k: v["objectId"] for k, v in els.items()}
    r.append({"updateTextStyle": {"objectId": els["CENTERED_TITLE0"], "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": 40, "unit": "PT"}}, "fields": "fontSize"}})
    r.append({"updateTextStyle": {"objectId": els["SUBTITLE0"], "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": 24, "unit": "PT"}}, "fields": "fontSize"}})
    batch(r)

    # Content slides: each inserted directly after a slide on the same (light) master, in order
    for n, s in enumerate(SLIDES, start=2):
        sid = f"deck_s{n:02d}"
        t, sub, body = f"{sid}_title", f"{sid}_sub", f"{sid}_body"
        r = [{"createSlide": {"objectId": sid, "insertionIndex": n - 1, "slideLayoutReference": {"layoutId": LAYOUT_CONTENT},
                              "placeholderIdMappings": [{"layoutPlaceholder": {"type": "TITLE", "index": 0}, "objectId": t},
                                                        {"layoutPlaceholder": {"type": "BODY", "index": 0}, "objectId": body},
                                                        {"layoutPlaceholder": {"type": "BODY", "index": 1}, "objectId": sub}]}},
             {"deleteObject": {"objectId": body}},  # the unused body placeholder is removed, not left empty
             {"insertText": {"objectId": t, "text": s["title"]}},
             {"updateTextStyle": {"objectId": t, "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": 28, "unit": "PT"}}, "fields": "fontSize"}},
             {"updatePageElementTransform": {"objectId": t, "applyMode": "ABSOLUTE",
                                             "transform": {"scaleX": CW * EMU / 3000000, "scaleY": 1.0 * EMU / 3000000, "translateX": int(X0 * EMU),
                                                           "translateY": int(0.42 * EMU), "unit": "EMU"}}},
             {"insertText": {"objectId": sub, "text": s["subtitle"]}},
             {"updateTextStyle": {"objectId": sub, "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": 18, "unit": "PT"}}, "fields": "fontSize"}},
             {"updatePageElementTransform": {"objectId": sub, "applyMode": "ABSOLUTE",
                                             "transform": {"scaleX": CW * EMU / 3000000, "scaleY": 0.5 * EMU / 3000000, "translateX": int(X0 * EMU),
                                                           "translateY": int(1.5 * EMU), "unit": "EMU"}}}]
        batch(r + s["build"](sid))

    # Close: section-break slide (moved last) with the decision and next steps
    d = call("GET", API)
    close = next(x for x in d["slides"] if x["objectId"] == close_sid)
    phe = {e["shape"]["placeholder"]["type"]: e for e in close["pageElements"] if "placeholder" in e.get("shape", {})}
    ph = {k: v["objectId"] for k, v in phe.items()}
    r = [{"updateSlidesPosition": {"slideObjectIds": [close_sid], "insertionIndex": len(d["slides"])}}]
    for key, text, size in [("SUBTITLE", "THE DECISION", 16), ("TITLE", "Choose the sector, and the next earnings season is the pilot", 44)]:
        r += clear(phe[key]) + [{"insertText": {"objectId": ph[key], "text": text}},
              {"updateTextStyle": {"objectId": ph[key], "textRange": {"type": "ALL"}, "style": {"fontSize": {"magnitude": size, "unit": "PT"}}, "fields": "fontSize"}}]
    r.append({"updatePageElementTransform": {"objectId": ph["TITLE"], "applyMode": "ABSOLUTE",
                                             "transform": {"scaleX": 10.0 * EMU / 3000000, "scaleY": 1.7 * EMU / 3000000, "translateX": int(X0 * EMU),
                                                           "translateY": int(2.1 * EMU), "unit": "EMU"}}})
    r += box(close_sid, "deck_close_next", X0 - 0.09, 4.1, 7.2, 1.6,
             [("Next steps", 18, "DARK2", True), ("1. Choose the sector and the analyst team", 18, "LIGHT1", False),
              ("2. Name a compliance reviewer", 18, "LIGHT1", False), ("3. Share feed access and baseline timestamps", 18, "LIGHT1", False)], space=4)
    batch(r)

    # Speaker notes on every slide
    d = call("GET", API)
    notes = [TITLE_NOTES] + [s["notes"] for s in SLIDES] + [CLOSE_NOTES]
    r = []
    for s, text in zip(d["slides"], notes):
        nid = s["slideProperties"]["notesPage"]["notesProperties"]["speakerNotesObjectId"]
        shape = next((e for e in s["slideProperties"]["notesPage"].get("pageElements", []) if e["objectId"] == nid), {})
        if shape.get("shape", {}).get("text"):
            r.append({"deleteText": {"objectId": nid, "textRange": {"type": "ALL"}}})
        r.append({"insertText": {"objectId": nid, "text": text}})
    batch(r)

    # deck/speaker_notes.md
    titles = ["Every issuer that reports overnight has a sourced draft by morning"] + [s["title"] for s in SLIDES] + ["Choose the sector, and the next earnings season is the pilot"]
    md = ["# Business deck — slide titles and speaker notes", "",
          "The speaker notes are drafts marked [YOUR WORDS]. Figures come from evidence/HEADLINES.md, or are labelled with their source or as illustrative assumptions (USE_CASE.md §6). Synthetic data only.", ""]
    for i, (t, n) in enumerate(zip(titles, notes), start=1):
        md += [f"## {i}. {t}", "", n, ""]
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "deck", "speaker_notes.md"), "w").write("\n".join(md))
    print(json.dumps({"slides": len(d["slides"]), "url": f"https://docs.google.com/presentation/d/{PRES}/edit"}))


main()
