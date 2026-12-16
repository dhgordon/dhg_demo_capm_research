# Evidence 07 — Lakebase workflow records, history and the edit test

Generated 2026-12-16 01:23:12 UTC by tools/generate_evidence.py from the live workspace.

Proves the operational workflow lives in Lakebase (Autoscaling Postgres). It shows counts by status and a sample, then runs a live test: a human edit to one review, a rerun of the Lakebase sync task on its own, and proof that the edit survived and the history has one row per change.

## Reviews by quarter and status

| fiscal_quarter | status | reviews |
|---|---|---|
| 2026Q2 | new | 14 |
| 2026Q3 | new | 15 |

## Sample (top of the 2026Q3 queue)

| ticker | fiscal_quarter | queue_rank | tone | draft_prompt_version | status | due_at |
|---|---|---|---|---|---|---|
| ZDRV | 2026Q3 | 1 | negative | v2 | new | 2026-10-30 17:00:00+00:00 |
| ZFNW | 2026Q3 | 2 | cautious | v2 | new | 2026-10-30 17:00:00+00:00 |
| ZPRV | 2026Q3 | 3 | cautious | v2 | new | 2026-10-30 17:00:00+00:00 |
| ZQRL | 2026Q3 | 4 | cautious | v2 | new | 2026-11-07 17:00:00+00:00 |
| ZVRN | 2026Q3 | 5 | positive | v2 | new | 2026-10-29 17:00:00+00:00 |

## Edit-survives-refresh test (live)

1. **Human edit:** one analyst note on ZORB 2026Q3 (actor `evidence test (analyst)`).

| ticker | status | analyst_notes | machine_refreshed_at |
|---|---|---|---|
| ZORB | new | Evidence test 2026-12-16 01:23:12 UTC: confirm the photonics order book before publishing. | 2026-12-16 01:21:59.293844+00:00 |

2. **Rerun of the sync task alone:** job run 906480283420927, result SUCCESS (the other tasks are DISABLED in an `only` run). Exit value:

`{"task": "sync_lakebase", "source_rows": 15, "inserted": 0, "updated": 15, "reviews_by_status": {"new": 29}, "events_by_type": {"created": 29, "note": 4}}`

3. **After the refresh:** the note is unchanged, and `machine_refreshed_at` moved forward.

| ticker | status | analyst_notes | machine_refreshed_at |
|---|---|---|---|
| ZORB | new | Evidence test 2026-12-16 01:23:12 UTC: confirm the photonics order book before publishing. | 2026-12-16 01:26:13.224649+00:00 |

## History for ZORB 2026Q3 (one row per change)

| event_id | event_type | field | new_value | actor | at |
|---|---|---|---|---|---|
| 59 | created |  |  | sync_lakebase | 2026-12-15 23:33:19.335386+00:00 |
| 66 | note | analyst_notes | Evidence test 2026-12-16 01:03:12 UTC: confirm the photonics | evidence test (analyst) | 2026-12-16 01:03:13.934867+00:00 |
| 67 | note | analyst_notes | Evidence test 2026-12-16 01:14:10 UTC: confirm the photonics | evidence test (analyst) | 2026-12-16 01:14:12.750175+00:00 |
| 68 | note | analyst_notes | Evidence test 2026-12-16 01:19:18 UTC: confirm the photonics | evidence test (analyst) | 2026-12-16 01:19:20.663633+00:00 |
| 69 | note | analyst_notes | Evidence test 2026-12-16 01:23:12 UTC: confirm the photonics | evidence test (analyst) | 2026-12-16 01:23:14.171479+00:00 |

## Events by type

| event_type | events |
|---|---|
| created | 29 |
| note | 4 |

## Constraints and grants in the database

| constraint_name | definition |
|---|---|
| update_reviews_approval_recorded | CHECK (((status <> 'approved'::text) OR ((approved_at IS NOT NULL) AND (approved_by IS NOT NULL)))) |
| update_reviews_key | UNIQUE (ticker, fiscal_quarter) |
| update_reviews_status | CHECK ((status = ANY (ARRAY['new'::text, 'in_review'::text, 'changes_requested'::text, 'approved'::text]))) |

| grantee | table_name | privileges |
|---|---|---|
| <app-service-principal> | review_events | INSERT, SELECT |
| <app-service-principal> | update_reviews | INSERT, SELECT, UPDATE |
| databricks_gateway | review_events | SELECT |
| databricks_gateway | update_reviews | SELECT |
| databricks_reader_16407 | review_events | SELECT |
| databricks_reader_16407 | update_reviews | SELECT |
| databricks_superuser | review_events | DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE |
| databricks_superuser | update_reviews | DELETE, INSERT, REFERENCES, SELECT, TRIGGER, TRUNCATE, UPDATE |

## The same status in Unity Catalog (Lakehouse Sync, change feed)

| fiscal_quarter | status | reviews |
|---|---|---|
| 2026Q2 | new | 14 |
| 2026Q3 | new | 15 |
