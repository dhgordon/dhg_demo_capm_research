# Evidence 10 — Databricks App: Research Workbench

- **Date:** 2026-12-15. Decisions: D-046 (4 screens, FastAPI with uvicorn, plain style).
- **Code:** `src/app/` (app.py, app.yaml, requirements.txt, templates/, static/) and `resources/app.yml`. Deployed with `databricks bundle deploy`, then `databricks bundle run research_workbench`.
- **Resources (app.yaml `valueFrom`, no hard-coded IDs):** SQL warehouse `sql-warehouse` (CAN_USE), Genie space `genie-space` (CAN_RUN), Lakebase `database` (postgres resource, CAN_CONNECT_AND_CREATE). Port 8000, the platform default.
- **User authorization:** `user_api_scopes: [sql, dashboards.genie]`. Every SQL warehouse and Genie call uses the signed-in user's `x-forwarded-access-token`, so the Unity Catalog row filter, masks and grants apply per person. One connection per request, parameterized queries; each page runs at most 2 SQL queries plus 1–2 Lakebase queries, with no queries in a loop.
- **App service principal** (`tools/grant_app_access.sh`): reads `research.entitlements` only, for the persona lookup. In Lakebase it has `SELECT, INSERT, UPDATE` on `update_reviews` and `SELECT, INSERT` on `review_events`, with no UPDATE or DELETE on history. It authenticates with an OAuth database credential, refreshed every 45 minutes.
- **Where data comes from:** every screen says so under its heading and in each panel title.
- **App identities** are shown as `<user>`, `<app-url>` and `<app-sp>`.

## Screens
| Route | Screen | Purpose |
|---|---|---|
| `/` | Overview | What landed overnight, what the quality rules caught, and how far the morning's updates have got, each number labeled by the stage that produced it |
| `/queue` | Morning queue | Which reported issuers to work on first, and why (attention score = rule score + tone points) |
| `/issuer/{ticker}` | Issuer review | Read the sourced AI draft against the facts and evidence; edit, assign and approve, with every change recorded |
| `/genie` | Ask Genie | Ask about coverage in plain English; see the answer, the table and the SQL, run as you |

## Route checks (`tools/app_smoke_test.sh`, as the signed-in CLI user; the token is never printed)
```
200 15 bytes  GET /health
200 3164 bytes  GET /
200 6931 bytes  GET /queue
200 19136 bytes  GET /issuer/ZDRV
200 17531 bytes  GET /issuer/ZQND
200 1887 bytes  GET /genie
200 2926 bytes  GET /static/style.css
200 2720 bytes  POST /genie
```

## The same screen as different personas: Morning queue
My entitlement row was switched with `tools/set_entitlement.py` and the page reloaded each time. Unity Catalog applies the row filter and masks through my token; the app applies the same entitlement to Lakebase fields such as tone.

### Morning queue as P1
Signed in as: <user> · P1 Head of Capital Markets Research · sectors: ALL
| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | 34.9 (incl. +5 tone) | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q | negative | approved | 30 Oct 17:00 |
| 2 | Fenwarrow Bank ZFNW | Regional banks | -16.4% | -0.9% | +0.7% | 31.0 (incl. +3 tone) | EPS miss 16.4%; credit provisions +161.1% q/q | cautious | in review | 30 Oct 17:00 |
| 3 | Pruvelle Beauty ZPRV | Specialty retail | +10.0% | +0.5% | -1.0% | 19.5 (incl. +3 tone) | EPS beat 10.0%; inventory +22.0% y/y | cautious | approved | 30 Oct 17:00 |
| 4 | Quorlane Apparel ZQRL | Specialty retail | -1.1% | +1.0% | +1.0% | 6.1 (incl. +3 tone) |  | cautious | new | 07 Nov 17:00 |
| 5 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | 3.9 |  | positive | new | 29 Oct 17:00 |
| 6 | Drossmere Bancshares ZDRS | Regional banks | -1.0% | +1.2% | -1.4% | 3.6 |  | neutral | new | 31 Oct 17:00 |
| 7 | Carrowmede Bancorp ZCRW | Regional banks | +0.7% | -1.4% | -1.3% | 3.4 |  | neutral | new | 06 Nov 17:00 |
| 8 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | 2.7 |  | neutral | new | 05 Nov 17:00 |
| 9 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | 2.5 |  | neutral | approved | 24 Oct 17:00 |
| 10 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | 2.2 |  | neutral | new | 04 Nov 17:00 |
| 11 | Marlowfen Outfitters ZMRF | Specialty retail | +0.0% | -0.8% | -1.3% | 2.1 |  | neutral | new | 03 Nov 17:00 |
| 12 | Yarrowcleft Outdoor ZYRW | Specialty retail | +0.0% | -0.6% | -1.3% | 1.9 |  | neutral | new | 07 Nov 17:00 |
| 13 | Brinnoway Savings ZBRN | Regional banks | +0.0% | +0.5% | -0.6% | 1.1 |  | neutral | approved | 07 Nov 17:00 |
| 14 | Tibbercraft Home ZTBC | Specialty retail | +0.0% | -0.5% | -0.6% | 1.1 |  | neutral | new | 10 Nov 17:00 |
| 15 | Ostrewick Financial ZOSW | Regional banks | +0.0% | -0.3% | -0.5% | 0.8 |  | neutral | new | 28 Oct 17:00 |

### Morning queue as P2
Signed in as: <user> · P2 Sector analyst · sectors: Semiconductors
| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | 34.9 (incl. +5 tone) | EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q | negative | approved | 30 Oct 17:00 |
| 2 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | 3.9 |  | positive | new | 29 Oct 17:00 |
| 3 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | 2.7 |  | neutral | new | 05 Nov 17:00 |
| 4 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | 2.5 |  | neutral | approved | 24 Oct 17:00 |
| 5 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | 2.2 |  | neutral | new | 04 Nov 17:00 |

### Morning queue as P3
Signed in as: <user> · P3 Sales reader · sectors: ALL · unpublished fields hidden
| # | Issuer | Sector | EPS vs cons. | Revenue vs cons. | Guidance vs cons. | Attention score | Why | Call tone | Status | Due |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Brinnoway Savings ZBRN | Regional banks | +0.0% | +0.5% | -0.6% | hidden | RESTRICTED | RESTRICTED | approved | 07 Nov 17:00 |
| 2 | Carrowmede Bancorp ZCRW | Regional banks | +0.7% | -1.4% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 06 Nov 17:00 |
| 3 | Drossmere Bancshares ZDRS | Regional banks | -1.0% | +1.2% | -1.4% | hidden | RESTRICTED | RESTRICTED | new | 31 Oct 17:00 |
| 4 | Dravmont Semiconductor ZDRV | Semiconductors | -12.7% | -4.2% | -8.0% | hidden | RESTRICTED | RESTRICTED | approved | 30 Oct 17:00 |
| 5 | Fenwarrow Bank ZFNW | Regional banks | -16.4% | -0.9% | +0.7% | hidden | RESTRICTED | RESTRICTED | in review | 30 Oct 17:00 |
| 6 | Marlowfen Outfitters ZMRF | Specialty retail | +0.0% | -0.8% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 03 Nov 17:00 |
| 7 | Orrisbay Photonics ZORB | Semiconductors | +1.0% | -1.3% | -0.2% | hidden | RESTRICTED | RESTRICTED | approved | 24 Oct 17:00 |
| 8 | Ostrewick Financial ZOSW | Regional banks | +0.0% | -0.3% | -0.5% | hidden | RESTRICTED | RESTRICTED | new | 28 Oct 17:00 |
| 9 | Pruvelle Beauty ZPRV | Specialty retail | +10.0% | +0.5% | -1.0% | hidden | RESTRICTED | RESTRICTED | approved | 30 Oct 17:00 |
| 10 | Quendrill Microdevices ZQND | Semiconductors | +0.0% | -1.2% | -1.0% | hidden | RESTRICTED | RESTRICTED | new | 04 Nov 17:00 |
| 11 | Quorlane Apparel ZQRL | Specialty retail | -1.1% | +1.0% | +1.0% | hidden | RESTRICTED | RESTRICTED | new | 07 Nov 17:00 |
| 12 | Tibbercraft Home ZTBC | Specialty retail | +0.0% | -0.5% | -0.6% | hidden | RESTRICTED | RESTRICTED | new | 10 Nov 17:00 |
| 13 | Tessaroy Systems ZTSR | Semiconductors | +0.0% | -1.4% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 05 Nov 17:00 |
| 14 | Varnoch Silicon ZVRN | Semiconductors | +1.8% | +1.1% | +1.0% | hidden | RESTRICTED | RESTRICTED | new | 29 Oct 17:00 |
| 15 | Yarrowcleft Outdoor ZYRW | Specialty retail | +0.0% | -0.6% | -1.3% | hidden | RESTRICTED | RESTRICTED | new | 07 Nov 17:00 |

Note shown: The attention score is unpublished research and is hidden for your role, so this list is in alphabetical order, not a ranking.


**Differences:**
- **P1:** all 15 issuers, ranked, with reasons and tone.
- **P2:** only the 5 semiconductor issuers (Unity Catalog row filter).
- **P3:** all 15, with score, reasons and tone hidden. The list is alphabetical, and the screen says it's not a ranking. This addresses the Genie P3 finding in evidence 08.

## Record edit: appears in Lakebase and the history
**Before** (from the latency test in evidence 07): ZFNW `in_review`, owner "P1 Head of Research", no notes or edited text. The pre-save snapshot query itself failed, because of a shell variable bug on my side; this is logged in BUILD_LOG.

**The save through the app, as P1:** `POST /issuer/ZFNW` with status `changes_requested`, notes and edited text. Response: `HTTP 303` (redirect back to the issuer page).
```
### After the save (Lakebase)
 ticker |      status       |     owner_role      |                       notes                        |                       edited                       | first_edit_stamped 
--------+-------------------+---------------------+----------------------------------------------------+----------------------------------------------------+--------------------
 ZFNW   | changes_requested | P1 Head of Research | Add the office-loan reserve coverage ratio before  | Fenwarrow missed on EPS as credit provisions jumpe | t
(1 row)

### History rows for ZFNW in the last 10 minutes
  event_type   |     field     | old_value |                   new_value                   |      actor       
---------------+---------------+-----------+-----------------------------------------------+------------------
 status_change | status        | in_review | changes_requested                             | <signed-in user>
 note          | analyst_notes |           | Add the office-loan reserve coverage ratio be | <signed-in user>
 edit          | edited_text   |           | Fenwarrow missed on EPS as credit provisions  | <signed-in user>
(3 rows)

```

**Result:** the human-owned columns are updated, and `first_edit_at` is stamped by the database. There's one history row per changed field (3), with the actor recorded as the signed-in user. The owner didn't change, so it has no history row.

## App-enforced workflow rules (on Lakebase rows)
```
P3 tries to approve ZFNW: HTTP 403 — Not permitted for your role.

### Issuer page ZDRV as P3 (visible text, abridged)
Attention score hidden for your role
Read-only for your role.
Signed in as: <user> · P3 Sales reader · sectors: ALL · unpublished fields hidden
The draft is unpublished research and isn't shown for your role.

P2 (Semiconductors) tries to approve ZFNW (a bank): HTTP 403 — Not permitted for your role.
(restored P1)
```

ZFNW's status stayed `changes_requested` after both refused attempts.

**Note:** as P3, my own user still sees the transcript and news panels. A persona switch changes the entitlement row, which drives the row filter, masks and app rules, but not table grants, and I own the catalog. A real sales identity has no grant on those tables (proven for `sp-research-reader` in evidence 06). Earnings transcripts and news are public material, not unpublished research.

## Lakebase privileges of the app's service principal
```
   table_name   |       privileges       
----------------+------------------------
 review_events  | INSERT, SELECT
 update_reviews | INSERT, SELECT, UPDATE
(2 rows)

```

## App logs
`databricks apps logs <app>` filtered for error, traceback or exception: **no matching lines** after the deploys and every test above.
