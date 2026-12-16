# Evidence 09 — Orchestrated job run

Generated 2026-12-16 01:26:52 UTC by tools/generate_evidence.py from the live workspace.

Proves the whole journey runs as one Lakeflow Job. It shows the recent runs with their trigger type, and for the final successful run every task's state, duration and exit value (the summary each Python task prints, or the pipeline update state), followed by a cross-check of the numbers across gold, Lakebase and Unity Catalog.

## Recent runs

| run_id | trigger | scope | result | started (UTC) | duration (s) |
|---|---|---|---|---|---|
| 906480283420927 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-16 01:23:14 | 182 |
| 176819885218059 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-16 01:19:21 | 162 |
| 794765884011859 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-16 01:14:13 | 277 |
| 49643549521025 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-16 01:03:14 | 305 |
| 136880250426137 | FILE_ARRIVAL | all tasks | SUCCESS | 2026-12-15 23:23:13 | 612 |
| 955507889490111 | ONE_TIME | all tasks | SUCCESS | 2026-12-15 23:08:14 | 670 |
| 18563718475963 | ONE_TIME | all tasks | FAILED | 2026-12-15 22:56:12 | 648 |
| 698259743451997 | ONE_TIME | all tasks | FAILED | 2026-12-15 22:44:19 | 702 |
| 260450404922883 | ONE_TIME | only: publish_status_view | SUCCESS | 2026-12-15 19:53:22 | 3 |
| 1011851910551185 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-15 19:39:05 | 323 |
| 645122145010321 | ONE_TIME | only: sync_lakebase | SUCCESS | 2026-12-15 19:33:32 | 282 |
| 692311230344295 | ONE_TIME | only: ai_signals_and_drafts, evaluate_drafts | SUCCESS | 2026-12-15 19:24:39 | 360 |
| 357886851426590 | ONE_TIME | only: evaluate_drafts | SUCCESS | 2026-12-15 19:17:49 | 406 |
| 562417480966553 | ONE_TIME | only: ai_signals_and_drafts, evaluate_drafts | SUCCESS | 2026-12-15 19:01:59 | 482 |
| 456003979435623 | ONE_TIME | only: ai_signals_and_drafts, evaluate_drafts | SUCCESS | 2026-12-15 18:22:43 | 617 |
| 769304912068596 | ONE_TIME | only: ai_signals_and_drafts, evaluate_drafts | SUCCESS | 2026-12-15 18:14:21 | 450 |
| 594968984868609 | ONE_TIME | only: evaluate_drafts | SUCCESS | 2026-12-15 18:05:23 | 451 |
| 392384851560475 | ONE_TIME | only: ai_signals_and_drafts | SUCCESS | 2026-12-15 17:57:41 | 433 |
| 239175499943352 | ONE_TIME | all tasks | FAILED | 2026-12-15 17:42:20 | 872 |
| 912287786483591 | ONE_TIME | all tasks | SUCCESS | 2026-12-15 16:50:08 | 205 |
| 569004057095169 | ONE_TIME | all tasks | FAILED | 2026-12-15 16:49:41 | 5 |

## Final successful run `136880250426137` (trigger FILE_ARRIVAL)

| Task | Result | Duration (s) | Exit value |
|---|---|---|---|
| `apply_policies` | SUCCESS | 6 | `(SQL file task; no printed summary)` |
| `refresh_pipeline` | SUCCESS | 234 | `pipeline update d493c162: COMPLETED` |
| `ai_signals_and_drafts` | SUCCESS | 342 | `{"task": "ai_signals_and_drafts", "quarter": "2026Q3", "model": "databricks-gpt-5-4", "prompt_version": "v2", "generated": 0, "reused_existing": 15, "tone_errors": 0, "draft_errors": 0, "tones": {}, "seconds": 179.0}` |
| `apply_tags` | SUCCESS | 4 | `(SQL file task; no printed summary)` |
| `evaluate_drafts` | SUCCESS | 24 | `{"task": "evaluate_drafts", "skipped": "2026Q3 v2 already evaluated (results are append-only; use --force to re-evaluate)"}` |
| `sync_lakebase` | SUCCESS | 25 | `{"task": "sync_lakebase", "source_rows": 15, "inserted": 15, "updated": 0, "reviews_by_status": {"new": 29}, "events_by_type": {"created": 29}}` |
| `publish_status_view` | SUCCESS | 3 | `(SQL file task; no printed summary)` |

File-arrival runs among the recent runs: [136880250426137].

## Cross-check of numbers (2026Q3)

| number | gold (UC) | Lakebase | UC view of Lakebase |
|---|---|---|---|
| issuers reported / reviews | 15 | 15 | 15 |
| EPS misses | 2 |  |  |
| EPS beats | 1 |  |  |
| drafts (v2) | 15 | 15 |  |
| top 3 of the queue | ZDRV, ZFNW, ZPRV | ZDRV, ZFNW, ZPRV |  |

Genie and app values for the same numbers are in 08 and 10.
