# Evidence 07 — Lakebase (Autoscaling Postgres) workflow records

- **Date:** 2026-12-15. Design: D-043.
- **Project:** `research-workbench` (Autoscaling), branch `production`, endpoint `primary`, database `databricks_postgres`, schema `workflow`.
- **Code:**
  - `src/serve/workflow_ddl.sql`: tables, constraints and history triggers.
  - `src/serve/sync_lakebase.py`: the daily-job task `sync_lakebase`.
- **Auth:** an OAuth database credential from the SDK (`w.postgres.generate_database_credential`), used as the password with `sslmode=require`, one per run. There's no static password.
- **Pattern:** `INSERT … ON CONFLICT (ticker, fiscal_quarter) DO UPDATE SET` touches machine-owned columns only, so human-owned columns are never in the update list. A trigger writes one `review_events` row per changed field, with the actor taken from `SET LOCAL app.actor`.

## Project check
```
branch   projects/research-workbench/branches/production READY
endpoint projects/research-workbench/branches/production/endpoints/primary ACTIVE
```

## First sync (all 15 2026Q3 issuers)
```
RUN_SUMMARY {"task": "sync_lakebase", "source_rows": 15, "inserted": 15, "updated": 0, "reviews_by_status": {"new": 15}, "events_by_type": {"created": 15}}
```

## Sample rows (`databricks psql --project research-workbench`), before any edit
```
 ticker | fiscal_quarter | queue_rank |   tone   | draft_prompt_version |         due_at         
--------+----------------+------------+----------+----------------------+------------------------
 ZDRV   | 2026Q3         |          1 | negative | v2                   | 2026-10-30 17:00:00+00
 ZFNW   | 2026Q3         |          2 | cautious | v2                   | 2026-10-30 17:00:00+00
 ZPRV   | 2026Q3         |          3 | cautious | v2                   | 2026-10-30 17:00:00+00
 ZQRL   | 2026Q3         |          4 | cautious | v2                   | 2026-11-07 17:00:00+00
(4 rows)

```

## Edit-survives-refresh test

**1. A manual edit, acting as an analyst** (`SET LOCAL app.actor = 'analyst P2 (manual test)'`). ZDRV's status, owner, notes and edited text were changed. The constraints were also tested:
```
UPDATE 1
COMMIT
--- constraint: invalid status
ERROR:  new row for relation "update_reviews" violates check constraint "update_reviews_status"
--- constraint: approved without approver
ERROR:  new row for relation "update_reviews" violates check constraint "update_reviews_approval_recorded"
--- after edit, before refresh
--------+-----------+------------------------------------+------------------------------------------+------------------------------------------+--------------------+-------------------------------
 ZDRV   | in_review | P2 Sector analyst (Semiconductors) | Confirm the inventory-correction length  | Dravmont missed on EPS (0.62 vs 0.71) an | t                  | 2026-12-15 19:38:09.690701+00
(1 row)

```

**2. Rerun the sync:**
```
RUN_SUMMARY {"task": "sync_lakebase", "source_rows": 15, "inserted": 0, "updated": 15, "reviews_by_status": {"in_review": 1, "new": 14}, "events_by_type": {"created": 15, "edit": 2, "note": 1, "status_change": 1}}
```

**3. After the refresh:**
```
--- after refresh
--------+-----------+------------------------------------+------------------------------------------+------------------------------------------+--------------------+-------------------------------+----------------------
 ZDRV   | in_review | P2 Sector analyst (Semiconductors) | Confirm the inventory-correction length  | Dravmont missed on EPS (0.62 vs 0.71) an | t                  | 2026-12-15 19:44:24.872472+00 | v2
(1 row)

--- counts by status
-----------+-------
 in_review |     1
 new       |    14
(2 rows)

--- history for ZDRV
 event_id |  event_type   |     field     | old_value |                   new_value                   |          actor           
----------+---------------+---------------+-----------+-----------------------------------------------+--------------------------
        1 | created       |               |           |                                               | sync_lakebase
       16 | status_change | status        | new       | in_review                                     | analyst P2 (manual test)
       17 | edit          | owner_role    |           | P2 Sector analyst (Semiconductors)            | analyst P2 (manual test)
       18 | note          | analyst_notes |           | Confirm the inventory-correction length with  | analyst P2 (manual test)
       19 | edit          | edited_text   |           | Dravmont missed on EPS (0.62 vs 0.71) and cut | analyst P2 (manual test)
(5 rows)

--- events by type
 created       |    15
 edit          |     2
 note          |     1
 status_change |     1
(4 rows)

```

**Result:**
- ZDRV's human-owned columns (status `in_review`, owner, notes, edited text, first-edit time) are unchanged after the refresh.
- The machine column `machine_refreshed_at` moved from 19:38 to 19:44, proving the row was refreshed.
- History has exactly one row per change: 1 `created` (sync), 1 `status_change`, 2 `edit` and 1 `note` (analyst).
- The refresh changed no machine-owned value, so it added no `machine_refresh` events. A new draft version would add one.
- The two rejected updates (invalid status; approved without approver) left no history, because their transactions rolled back.

## Who enforces what (for the role-play)
- **Unity Catalog (platform), on Delta:** which tables an identity can read, the sector row filter, and the masks on unpublished fields (evidence 06).
- **Lakebase / Postgres (platform):** who can connect and which tables they can write (grants to the app's service principal, added in the app stage), the allowed status values, that an approval records who and when, and that every change is logged (constraints and trigger).
- **The app, on Lakebase rows:** which reviews a signed-in person sees or edits, and who may approve. The app connects as its own service principal, so it applies the person's entitlement row itself.
- **Caveat:** an admin connecting to Lakebase directly bypasses the app's row rules.

echo

echo "## Review status in Unity Catalog for Genie (D-044: Lakehouse Sync, CDC Beta)"

echo

echo "- **Why:** the D-033 plan (registering the database as a UC catalog) failed, because the user lacks CREATE CATALOG on the metastore."

echo "- **Setup:** \`tools/setup_lakebase_cdc.sh\` streams the \`workflow\` schema's changes to \`capm_research_copilot_catalog.research_workflow.lb_*_history\`. The view \`research.v_update_status\` (\`src/serve/update_status_view.sql\`, daily-job task \`publish_status_view\`) takes the latest row per review, without draft text or notes."

echo "- **First attempt:** both tables were SKIPPED (\"Does not have REPLICA IDENTITY FULL\"). I set it in the DDL and recreated the config; both are now STREAMING."

echo

echo '```'

databricks postgres list-cdf-statuses projects/research-workbench/branches/production/databases/databricks-postgres/cdf-configs/workflow_to_uc --profile $P -o json

python3 -c "import json,sys; [print(x['postgres_table'], x['state']) for x in json.load(sys.stdin)]"

echo '```'

echo

echo "**Latency test:** \`UPDATE … SET status = 'in_review'\` on ZFNW in Lakebase was committed at 14:52:27. \`v_update_status\` showed \`in_review\` at 14:52:51, **about 24 seconds** later."

echo

echo "**Status in UC (\`SELECT status, count(*) FROM research.v_update_status GROUP BY 1\`):**"

echo

python3 -I tools/run_sql.py --profile $P "SELECT status, count(*) AS reviews FROM capm_research_copilot_catalog.research.v_update_status GROUP BY 1 ORDER BY 1"

echo

echo "**Known limit (flagged for the Genie stage):** report dates are on the demo calendar (2026-10-29), but review timestamps are real time (2026-12-15). So \`review_minutes\` (draft ready to approval) is meaningful, while comparisons with \`due_at\` aren't, until the demo-reset step aligns the clock."

## Review status in Unity Catalog for Genie (D-044: Lakehouse Sync, CDC Beta)

- **Why:** the D-033 plan (registering the database as a UC catalog) failed, because the user lacks CREATE CATALOG on the metastore.
- **Setup:** `tools/setup_lakebase_cdc.sh` streams the `workflow` schema's changes to `capm_research_copilot_catalog.research_workflow.lb_*_history`. The view `research.v_update_status` (`src/serve/update_status_view.sql`, daily-job task `publish_status_view`) takes the latest row per review, without draft text or notes.
- **First attempt:** both tables were SKIPPED ("Does not have REPLICA IDENTITY FULL"). I set it in the DDL and recreated the config; both are now STREAMING.

```
update_reviews CDF_STATE_STREAMING
review_events CDF_STATE_STREAMING
```

**Latency test:** `UPDATE … SET status = 'in_review'` on ZFNW in Lakebase was committed at 14:52:27. `v_update_status` showed `in_review` at 14:52:51, **about 24 seconds** later.

**Status in UC (`SELECT status, count(*) FROM research.v_update_status GROUP BY 1`):**

| status | reviews |
|---|---|
| in_review | 2 |
| new | 13 |

(2 rows)

**Known limit (flagged for the Genie stage):** report dates are on the demo calendar (2026-10-29), but review timestamps are real time (2026-12-15). So `review_minutes` (draft ready to approval) is meaningful, while comparisons with `due_at` aren't, until the demo-reset step aligns the clock.
