"""Research Workbench — Databricks App (D-046). FastAPI + server-rendered HTML.

Identity model (D-039, D-043, D-046):
- Gold data and Genie: queried with the SIGNED-IN USER's token (x-forwarded-access-token), so Unity Catalog row
  filters, masks and grants apply per person.
- Lakebase workflow records: the app's own service principal connects (OAuth database credential); the app applies
  the person's entitlement row (sector scope, unpublished visibility, approval rights) to those rows.
- Entitlement lookup: the app service principal reads research.entitlements for the signed-in user's email.
"""
import json
import os
import time
from contextlib import contextmanager
from datetime import datetime, timezone

import psycopg
import requests
from databricks import sql
from databricks.sdk import WorkspaceClient
from databricks.sdk.core import Config
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

CFG = Config()
WH = os.environ["DATABRICKS_WAREHOUSE_ID"]
SPACE = os.environ["GENIE_SPACE_ID"]
EP = os.environ["LAKEBASE_ENDPOINT"]
T = f"{os.environ.get('UC_CATALOG', 'capm_research_copilot_catalog')}.{os.environ.get('UC_SCHEMA', 'research')}"
HOST = CFG.host.replace("https://", "").rstrip("/")
HERE = os.path.dirname(os.path.abspath(__file__))

app = FastAPI(title="Research Workbench")
app.mount("/static", StaticFiles(directory=os.path.join(HERE, "static")), name="static")
tpl = Jinja2Templates(directory=os.path.join(HERE, "templates"))
w_sp = WorkspaceClient(config=CFG)


# ------------------------------------------------------------------ identity and data access
def user_token(req):
    return req.headers.get("x-forwarded-access-token")


def user_email(req):
    return req.headers.get("x-forwarded-email") or req.headers.get("x-forwarded-preferred-username") or "unknown"


def uc_query(token, statement, params=None):
    """One SQL warehouse connection per request, with the given token (user or app). Returns (rows, error)."""
    kw = {"access_token": token} if token else {"credentials_provider": lambda: CFG.authenticate}
    try:
        with sql.connect(server_hostname=HOST, http_path=f"/sql/1.0/warehouses/{WH}", **kw) as c, c.cursor() as cur:
            cur.execute(statement, params or {})
            cols = [d[0] for d in cur.description]
            return [dict(zip(cols, r)) for r in cur.fetchall()], None
    except Exception as e:  # noqa: BLE001 — show a plain message, never table contents
        msg = str(e)
        return [], "INSUFFICIENT_PERMISSIONS" if "INSUFFICIENT_PERMISSIONS" in msg or "PERMISSION" in msg else msg.split("\n")[0][:160]


_cred = {"token": None, "at": 0}


@contextmanager
def lakebase():
    """App service principal -> Lakebase, with an OAuth database credential refreshed every 45 minutes."""
    if not _cred["token"] or time.time() - _cred["at"] > 45 * 60:
        _cred["token"] = w_sp.postgres.generate_database_credential(endpoint=EP).token
        _cred["at"] = time.time()
    host = os.environ.get("PGHOST") or w_sp.postgres.get_endpoint(name=EP).status.hosts.host
    conn = psycopg.connect(host=host, dbname=os.environ.get("PGDATABASE", "databricks_postgres"),
                           user=os.environ.get("PGUSER") or CFG.client_id, password=_cred["token"],
                           sslmode="require", connect_timeout=15)
    try:
        yield conn
    finally:
        conn.close()


def entitlement(email):
    rows, err = uc_query(None, f"SELECT persona, allowed_sector, can_see_unpublished FROM {T}.entitlements WHERE principal = :p",
                         {"p": email})
    if rows:
        e = rows[0]
    else:
        e = {"persona": None, "allowed_sector": None, "can_see_unpublished": False}
    e["label"] = {"P1": "Head of Capital Markets Research", "P2": "Sector analyst", "P3": "Sales reader"}.get(e["persona"], "No entitlement")
    e["sees_sector"] = lambda s: e["allowed_sector"] == "ALL" or e["allowed_sector"] == s
    e["can_edit"] = lambda s: e["persona"] in ("P1", "P2") and e["sees_sector"](s)
    e["can_approve"] = e["can_edit"]
    return e


def ctx(req, **kw):
    email = user_email(req)
    ent = entitlement(email)
    return {"request": req, "email": email, "ent": ent, "now": datetime.now(timezone.utc), **kw}


def latest_quarter(token):
    rows, _ = uc_query(token, f"SELECT max(fiscal_quarter) AS q FROM {T}.gold_coverage_results")
    return rows[0]["q"] if rows and rows[0]["q"] else "2026Q3"


# ------------------------------------------------------------------ routes
@app.get("/health")
def health():
    return JSONResponse({"status": "ok"})


@app.get("/", response_class=HTMLResponse)
def overview(req: Request):
    tok = user_token(req)
    pipe, pipe_err = uc_query(tok, f"""
        SELECT (SELECT count(*) FROM {T}.recon_manifest) AS feed_periods,
               (SELECT count_if(status = 'RECONCILED') FROM {T}.recon_manifest) AS reconciled,
               (SELECT count_if(status = 'BREAK') FROM {T}.recon_manifest) AS breaks,
               (SELECT concat_ws('; ', collect_list(concat(feed, ' ', period, ': ', break_reason))) FROM {T}.recon_manifest WHERE status = 'BREAK') AS break_detail,
               (SELECT sum(landed_count) FROM {T}.recon_manifest) AS rows_landed,
               (SELECT count(*) FROM {T}.quarantine_records) AS quarantined,
               (SELECT concat_ws('; ', collect_list(concat(rule_id, ' x', n))) FROM (SELECT rule_id, count(*) n FROM {T}.quarantine_records GROUP BY 1)) AS quarantine_by_rule""")
    biz, biz_err = uc_query(tok, f"""
        WITH r AS (SELECT * FROM {T}.gold_coverage_results WHERE fiscal_quarter = (SELECT max(fiscal_quarter) FROM {T}.gold_coverage_results)),
             s AS (SELECT * FROM {T}.v_update_status WHERE fiscal_quarter = (SELECT max(fiscal_quarter) FROM {T}.gold_coverage_results))
        SELECT (SELECT max(fiscal_quarter) FROM r) AS quarter, (SELECT count(*) FROM r) AS reported,
               (SELECT count_if(eps_surprise_pct < -3) FROM r) AS misses, (SELECT count_if(eps_surprise_pct > 3) FROM r) AS beats,
               (SELECT count(*) FROM s) AS drafts, (SELECT count_if(status = 'approved') FROM s) AS approved,
               (SELECT count_if(status = 'in_review') FROM s) AS in_review, (SELECT count_if(is_late) FROM s) AS late,
               (SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY review_minutes) FROM s WHERE status = 'approved') AS median_review_minutes""")
    return tpl.TemplateResponse(req, "overview.html", ctx(req, pipe=pipe[0] if pipe else None, pipe_err=pipe_err,
                                                         biz=biz[0] if biz else None, biz_err=biz_err))


@app.get("/queue", response_class=HTMLResponse)
def queue(req: Request):
    tok = user_token(req)
    c = ctx(req)
    q = latest_quarter(tok)
    gold, err = uc_query(tok, f"""SELECT ticker, issuer_name, sector, report_date, eps_surprise_pct, revenue_surprise_pct, guidance_gap_pct,
                                         rule_score, score_reasons FROM {T}.gold_coverage_results WHERE fiscal_quarter = :q""", {"q": q})
    with lakebase() as conn, conn.cursor() as cur:
        cur.execute("""SELECT ticker, tone, status, owner_role, due_at, approved_at FROM workflow.update_reviews WHERE fiscal_quarter = %s""", (q,))
        wf = {r[0]: dict(zip(["ticker", "tone", "status", "owner_role", "due_at", "approved_at"], r)) for r in cur.fetchall()}
    rows = []
    for g in gold:  # UC already limited the rows to the user's sectors; the app applies the same rule to Lakebase fields
        w = wf.get(g["ticker"], {})
        tone = w.get("tone") if c["ent"]["can_see_unpublished"] else "RESTRICTED"
        tone_pts = {"negative": 5.0, "cautious": 3.0}.get(tone, 0.0)  # named tone component (D-040), only when visible
        score = None if g["rule_score"] is None else round(float(g["rule_score"]) + tone_pts, 1)
        rows.append(g | {"tone": tone, "tone_pts": tone_pts, "queue_score": score, "status": w.get("status"),
                         "owner_role": w.get("owner_role"), "due_at": w.get("due_at")})
    rows.sort(key=lambda r: (-(r["queue_score"] if r["queue_score"] is not None else -1), r["ticker"]))
    return tpl.TemplateResponse(req, "queue.html", c | {"rows": rows, "quarter": q, "err": err})


@app.get("/issuer/{ticker}", response_class=HTMLResponse)
def issuer(req: Request, ticker: str, saved: str = ""):
    tok = user_token(req)
    c = ctx(req)
    q = latest_quarter(tok)
    facts, err = uc_query(tok, f"SELECT * FROM {T}.gold_coverage_results WHERE ticker = :t AND fiscal_quarter = :q", {"t": ticker, "q": q})
    if not facts:
        return tpl.TemplateResponse(req, "issuer.html", c | {"ticker": ticker, "f": None, "err": err or "Not available for your role.", "quarter": q})
    f = facts[0]
    ev, ev_err = uc_query(tok, f"""SELECT 'transcript' AS kind, concat('T.', ticker, '_', fiscal_quarter) AS id, body AS text, call_date AS at
                                     FROM {T}.silver_transcripts WHERE ticker = :t AND fiscal_quarter = :q AND transcript_type = 'full'
                                   UNION ALL
                                   SELECT 'news', news_id, concat(headline, '. ', body), published_at FROM {T}.silver_news
                                     WHERE ticker = :t AND fiscal_quarter = :q ORDER BY 1 DESC, 4 DESC""", {"t": ticker, "q": q})
    with lakebase() as conn, conn.cursor() as cur:
        cur.execute("""SELECT status, owner_role, analyst_notes, edited_text, due_at, draft_ready_at, first_edit_at, approved_at, approved_by,
                              tone, tone_quote, draft_json, draft_prompt_version, draft_model, queue_rank
                       FROM workflow.update_reviews WHERE ticker = %s AND fiscal_quarter = %s""", (ticker, q))
        r = cur.fetchone()
        rev = dict(zip(["status", "owner_role", "analyst_notes", "edited_text", "due_at", "draft_ready_at", "first_edit_at", "approved_at",
                        "approved_by", "tone", "tone_quote", "draft_json", "draft_prompt_version", "draft_model", "queue_rank"], r)) if r else None
        cur.execute("""SELECT at, event_type, field, old_value, new_value, actor FROM workflow.review_events
                       WHERE ticker = %s AND fiscal_quarter = %s ORDER BY event_id DESC LIMIT 25""", (ticker, q))
        hist = [dict(zip(["at", "event_type", "field", "old_value", "new_value", "actor"], h)) for h in cur.fetchall()]
    show_unpub = c["ent"]["can_see_unpublished"] and c["ent"]["sees_sector"](f["sector"])
    draft = (rev["draft_json"] if isinstance(rev["draft_json"], dict) else json.loads(rev["draft_json"])) if rev and show_unpub and rev["draft_json"] else None
    return tpl.TemplateResponse(req, "issuer.html", c | {"ticker": ticker, "f": f, "rev": rev, "hist": hist, "draft": draft,
                                                         "show_unpub": show_unpub, "evidence": ev, "ev_err": ev_err, "quarter": q,
                                                         "saved": saved, "err": None,
                                                         "can_edit": c["ent"]["can_edit"](f["sector"])})


@app.post("/issuer/{ticker}")
def save_issuer(req: Request, ticker: str, status: str = Form(...), owner_role: str = Form(""),
                analyst_notes: str = Form(""), edited_text: str = Form("")):
    tok = user_token(req)
    c = ctx(req)
    q = latest_quarter(tok)
    facts, _ = uc_query(tok, f"SELECT sector FROM {T}.gold_coverage_results WHERE ticker = :t AND fiscal_quarter = :q", {"t": ticker, "q": q})
    if not facts or not c["ent"]["can_edit"](facts[0]["sector"]):
        return HTMLResponse("Not permitted for your role.", status_code=403)
    if status == "approved" and not c["ent"]["can_approve"](facts[0]["sector"]):
        return HTMLResponse("Approval is not permitted for your role.", status_code=403)
    with lakebase() as conn:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute("SELECT set_config('app.actor', %s, true)", (c["email"],))
            cur.execute("""UPDATE workflow.update_reviews SET status = %s, owner_role = nullif(%s, ''), analyst_notes = nullif(%s, ''),
                             edited_text = nullif(%s, ''),
                             approved_at = CASE WHEN %s = 'approved' THEN coalesce(approved_at, now()) ELSE NULL END,
                             approved_by = CASE WHEN %s = 'approved' THEN coalesce(approved_by, %s) ELSE NULL END
                           WHERE ticker = %s AND fiscal_quarter = %s""",
                        (status, owner_role, analyst_notes, edited_text, status, status, c["email"], ticker, q))
    return RedirectResponse(f"/issuer/{ticker}?saved=1", status_code=303)


@app.get("/genie", response_class=HTMLResponse)
def genie_page(req: Request):
    c = ctx(req)
    return tpl.TemplateResponse(req, "genie.html", c | {"question": "", "answer": None, "starters": starters(user_token(req))})


def starters(tok):
    try:
        r = requests.get(f"https://{HOST}/api/2.0/genie/spaces/{SPACE}", headers={"Authorization": f"Bearer {tok}"},
                         params={"include_serialized_space": "true"}, timeout=20)
        s = json.loads(r.json().get("serialized_space", "{}"))
        return [x["question"][0] for x in s.get("config", {}).get("sample_questions", [])]
    except Exception:  # noqa: BLE001
        return []


@app.post("/genie", response_class=HTMLResponse)
def genie_ask(req: Request, question: str = Form(...)):
    tok = user_token(req)
    c = ctx(req)
    h = {"Authorization": f"Bearer {tok}"}
    base = f"https://{HOST}/api/2.0/genie/spaces/{SPACE}"
    ans = {"status": None, "text": None, "sql": None, "columns": [], "rows": [], "error": None}
    try:
        s = requests.post(f"{base}/start-conversation", headers=h, json={"content": question}, timeout=30).json()
        cid, mid = s["conversation_id"], s["message_id"]
        for _ in range(45):
            m = requests.get(f"{base}/conversations/{cid}/messages/{mid}", headers=h, timeout=30).json()
            if m.get("status") in ("COMPLETED", "FAILED", "CANCELLED"):
                break
            time.sleep(2)
        ans["status"] = m.get("status")
        ans["error"] = (m.get("error") or {}).get("error")
        for att in m.get("attachments") or []:
            if att.get("text"):
                ans["text"] = att["text"].get("content")
            if att.get("query"):
                ans["sql"] = att["query"].get("query")
                qr = requests.get(f"{base}/conversations/{cid}/messages/{mid}/attachments/{att['attachment_id']}/query-result",
                                  headers=h, timeout=30).json().get("statement_response", {})
                ans["columns"] = [x["name"] for x in qr.get("manifest", {}).get("schema", {}).get("columns", [])]
                ans["rows"] = qr.get("result", {}).get("data_array", []) or []
    except Exception as e:  # noqa: BLE001
        ans["error"] = str(e)[:200]
    return tpl.TemplateResponse(req, "genie.html", c | {"question": question, "answer": ans, "starters": starters(tok)})
