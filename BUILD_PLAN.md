# Build Plan

> **Status: approved with recommendations (D-033). Source layout revised by D-034–D-036 (see src/data/SPEC.md §5).** Design decisions D-013–D-032 are recorded in DECISIONS.md. Implementation budget: about 7.5 hours (§6). The data generation (B2) is already built and run (D-014–D-017, D-021). Its schema is in src/data/SPEC.md.

Everything lives in `capm_research_copilot_catalog.research` (below, `research.` is short for that) and is deployed with one Declarative Automation Bundle.

## 1. Data flow

```
 generate_data job (manual, done)                                    [B2]
        │ writes
        ▼
 /Volumes/…/research/raw_landing/{coverage,fundamentals,estimates,transcripts,news,_manifests}/period=YYYYQn/
        (2026Q3 held back in _holdback/; job generate_data mode=release copies it in live, D-035)
        │ file-arrival trigger (D-032) starts job research_copilot_daily
        ▼
 ┌──────────── Lakeflow pipeline research_pipeline (SQL, serverless) ────────────┐
 │ Auto Loader → bronze_issuers, bronze_financials, bronze_consensus,            │
 │               bronze_transcripts, bronze_news   (+ _source_file, _load_time)  │
 │      │ expectations (D-024): drop dups / quarantine / warn / fail            │
 │      ▼                                   └──► quarantine_records             │
 │ silver_issuers, silver_financials, silver_consensus,                          │
 │ silver_transcripts, silver_news                                               │
 │      ▼                                                                        │
 │ gold_earnings_surprise   (actuals vs consensus, rule score + reasons)         │
 └───────────────────────────────────────────────────────────────────────────────┘
        │ read by
        ▼
 job task ai_signals_and_drafts (ai_query, D-028)
   reads gold_earnings_surprise + silver_transcripts + silver_news
   writes gold_issuer_signals (tone flag + quote)  →  gold_update_drafts (sourced draft)
        │
        ▼
 job task evaluate_drafts  →  research.eval_results (+ evidence/05_ai_evaluation.md)
        │
        ▼
 gold_coverage_queue (view: surprise + signals + draft status, ranked)
        │ Lakebase synced tables (D-027)
        ▼
 Lakebase research_app DB:  queue_synced, drafts_synced   (read)
                            update_reviews, review_events (app writes: edits, approvals, timestamps)
        │ exposed back to UC as view research.v_update_status
        ▼
 Genie space "Research coverage"  reads gold_* + v_update_status
        ▼
 Databricks App "research-workbench" (Streamlit, D-031)
   reads Lakebase (queue, drafts) · writes Lakebase (reviews) · embeds Genie
```

**Why no stage can be removed:** the app reads the drafts, which come from the AI, which reads gold, which comes from the pipeline. Genie reads the review status that only the app writes, through Lakebase. Unity Catalog's row filter controls what readers see of the drafts.

## 2. Stages

### 2.1 Lakeflow (ingest and quality)
- **Story:** replaces the associate's copy-and-paste. Bad vendor rows are caught before an analyst sees them.
- **In:** files in `raw_landing`. **Out:** `research.bronze_*`, `research.silver_*`, `research.quarantine_records`, `research.gold_earnings_surprise`.
- **Features:** Lakeflow Spark Declarative Pipelines (SQL, serverless), Auto Loader (`read_files` streaming), expectations (`ON VIOLATION DROP ROW` for quarantine paths, warn-only expectations, `FAIL UPDATE` for schema or empty-file failures), and materialized views for gold.
- **Verify:** after the run, count the rows in each table, and check that `quarantine_records` holds exactly the 4 unknown-ticker rows and the 1 missing-EPS row, and that silver financials has no duplicates (120 rows). Rerun the pipeline and confirm the counts don't change.
- **Evidence:** `evidence/01_pipeline_run.md` and `evidence/02_data_quality.md` (expectation metrics from the event log, plus the count queries). **Built (D-037):** bronze streaming tables; silver, quarantine, reconciliation and gold as materialized views, so every rerun is fully idempotent.

### 2.2 Unity Catalog (governance) — built (D-039), evidence/06_governance.md
> **As built:** entitlements table plus policy functions (governance.sql, run before the pipeline). The people-facing MV `gold_coverage_results` carries the sector row filter and masks. Tags follow the workspace tag policy. Groups were replaced by entitlement rows. The access test ran as `sp-research-reader` in four phases. The text below is the original plan.

- **Story:** unpublished research can't reach sales, and every number in a draft traces back to a source file.
- **In and out:** grants and policies on the tables above; groups `research_analysts` and `research_readers`; service principal `sp-research-reader`.
- **Features:**
  - Groups and grants.
  - Row filter function `research.f_approved_only`, on `gold_update_drafts` and `gold_coverage_queue`: readers see only approved rows.
  - Tags `synthetic=true` and `classification=unpublished_research` on drafts.
  - Table comments for Genie.
  - Lineage, from system tables.
- **Verify:** job `access_test`, which runs as `sp-research-reader` (D-026), runs 4 queries:
  1. Gold financials succeed.
  2. Drafts return only approved rows.
  3. Silver is denied.
  4. Quarantine is denied.
  It also runs one lineage query from source file to draft.
- **Evidence:** `evidence/06_governance.md` (access test and lineage).

### 2.3 GenAI (the intelligent step) — built (D-040–D-042), evidence/04_ai_output.md and 05_ai_evaluation.md
> **As built:** score components stored in gold; job task `ai_signals_and_drafts` (databricks-gpt-5-4, strict JSON, temperature 0) writes `gold_issuer_signals`, `gold_update_drafts` and `ai_inputs`, plus the view `gold_coverage_queue`; job task `evaluate_drafts` (MLflow 3, 4 Guidelines judges on databricks-claude-opus-5-5) writes `eval_results` and `eval_judgments`. The text below is the original plan.

- **Story:** reads the transcript and news for tone, and writes the first draft with a source for every claim.
- **In:** `gold_earnings_surprise`, `silver_transcripts`, `silver_news` (timing rule: EVAL_PROTOCOL.md §4).
- **Out:**
  - `research.gold_issuer_signals`: one row per issuer and quarter, with tone, evidence quote and reason.
  - `research.gold_update_drafts`: one row per issuer and quarter, with draft JSON (sections plus source references), model, prompt version, input IDs and `generated_at`.
- **Features:** `ai_query` with structured JSON output in SQL; a `MERGE` keyed on issuer and quarter so reruns don't duplicate; the model as a bundle variable `draft_model`.
- **Rule score** (in `gold_earnings_surprise`): |EPS surprise|, |revenue surprise|, the gap between guidance and consensus, plus sector flags (margin change, credit-provision change, inventory growth). The reasons are kept as text.
- **Verify:** task `evaluate_drafts` runs EVAL_PROTOCOL.md M1–M6: the automatic checks plus `mlflow.genai.evaluate` judges.
- **Evidence:** `evidence/05_ai_evaluation.md`, `evidence/04_ai_output.md` (the three planted drafts in full).

### 2.4 Lakebase (operational serving) — built (D-043), evidence/07_lakebase.md
> **As built:** `workflow.update_reviews` plus `workflow.review_events` (trigger), refreshed by the job task `sync_lakebase` (upsert of machine columns only). Synced tables were not used. Exposed to UC through Lakehouse Sync (CDC, Beta) and the view `research.v_update_status` (D-044), because the catalog registration failed (no CREATE CATALOG). The text below is the original plan.

- **Story:** the live workflow (draft, in review, approved), and the system of record for who approved what and when.
- **In:** synced from `gold_coverage_queue` and `gold_update_drafts`.
- **Out (written by the app):** `update_reviews`, one row per issuer and quarter, with status, edited text and timestamps `draft_ready_at`, `first_edit_at`, `approved_at`; and `review_events`, an append-only audit log.
- **Features:** a Lakebase Autoscaling project (`research-workbench`, already created), synced tables (triggered), Postgres tables, and exposure back into Unity Catalog through the view `research.v_update_status`.
- **Verify:** compare row counts in the synced tables with gold. A scripted approve of one draft through the app's data layer changes the status in Postgres, the change shows in `v_update_status`, and Genie returns it.
- **Evidence:** `evidence/07_lakebase.md`.

### 2.5 Genie agent — built (D-045), evidence/08_genie.md
> **As built:** space "Research Coverage (synthetic)" over `gold_coverage_results` plus the governed `v_update_status`; 15 benchmarks, 15/15 matching via the Conversation API. The text below is the original plan.

- **Story:** the Head of Research asks across coverage, including whether updates are on time.
- **In:** `gold_earnings_surprise`, `gold_issuer_signals`, `gold_coverage_queue`, `v_update_status`.
- **Features:** a Genie space with table comments, instructions (definitions of surprise, "late", sectors), 5 example SQL queries and trusted questions.
- **Verify:** 6 benchmark questions through the Conversation API. For example: "Which issuers missed EPS consensus by more than 5% in 2026Q3?", "Which misses have no approved update?", "Median time from release to approved update?" Each generated SQL and answer is compared with the expected answer.
- **Evidence:** `evidence/08_genie.md`.

### 2.6 Databricks App — built (D-046), evidence/10_app.md
> **As built:** FastAPI with uvicorn (not Streamlit); user-token reads; Lakebase writes through the app service principal with app-enforced rules. The text below is the original plan.

- **Story:** one screen for the analyst's morning.
- **Screens:**
  1. **Morning queue:** ranked, with score reasons and status.
  2. **Issuer page:** KPIs, the sourced draft with clickable sources, edit, approve.
  3. **Ask Genie.**
  4. **Coverage status:** time to approval, and late updates.
- **Features:** Databricks Apps (Streamlit), with app resources for the SQL warehouse, the Lakebase database and the Genie space, and the app service principal with least-privilege grants.
- **Verify:** check the app's deploy status, look for errors in the app logs, then do a scripted run of the click-path. Confirm the resulting Lakebase rows.
- **Evidence:** `evidence/10_app.md` (deploy output, a log excerpt, before and after rows).

## 3. Tables

| Layer | Table | Grain (one row per…) | One line |
|---|---|---|---|
| Bronze | `bronze_coverage` | issuer, per load | Raw coverage list plus `_source_file`, `_ingested_at` |
| Bronze | `bronze_fundamentals` | delivered row | Raw actuals, duplicates and missing EPS included |
| Bronze | `bronze_estimates` | delivered row | Raw consensus estimates |
| Bronze | `bronze_transcripts` | file | Path, full text, `_load_time` |
| Bronze | `bronze_news` | delivered item | Raw news, unknown tickers included |
| Silver | `silver_coverage` | ticker | Clean coverage list |
| Silver | `silver_fundamentals` | ticker × quarter | Deduplicated, valid tickers and EPS only |
| Silver | `silver_estimates` | ticker × quarter | Typed estimates |
| Silver | `silver_transcripts` | ticker × quarter | Parsed header (type, call date) plus body |
| Silver | `silver_news` | news_id | Valid tickers only |
| Bronze | `bronze_manifests` | manifest file | Vendor control totals per feed and period |
| Silver | `quarantine_records` | rejected record × rule | Feed, period, key, rule ID, reason, raw record, source file, load time |
| Silver | `recon_manifest` | feed × period | Control count and amount vs landed, loaded and quarantined: RECONCILED or BREAK |
| Gold | `gold_earnings_surprise` | ticker × quarter | Actuals vs consensus, surprises, guidance gap, rule score and reasons |
| Gold | `gold_issuer_signals` | ticker × quarter | GenAI tone flag, evidence quote, reason |
| Gold | `gold_update_drafts` | ticker × quarter | Sourced draft, model, prompt version, input IDs |
| Gold | `gold_coverage_results` | ticker × quarter | People-facing results, with sector row filter and masks on unpublished fields (D-039) |
| Gov | `entitlements` | principal | Persona, allowed sector, can see unpublished (access as data) |
| Gold | `gold_coverage_queue` | ticker (latest quarter) | Ranked morning queue (a view) |
| Gold | `v_update_status` | ticker × quarter | View over the Lakebase review state, for Genie |
| Ops | `eval_results` | evaluation run × measure | M1–M7 results |

## 4. Bundle layout

```
databricks.yml                 variables: catalog, schema, warehouse_id, text_model, draft_model,
                               lakebase_project, genie_space_id; target dev (no host, D-018)
resources/
  raw_landing.volume.yml       volume (exists)
  generate_data.job.yml        job 1: synthetic data, manual (exists)
  pipeline.yml                 Lakeflow pipeline research_pipeline (SQL, serverless; built)
  research_copilot_daily.job.yml   job 2: orchestration (§5)
  access_test.job.yml          job 3: run_as sp-research-reader (D-026)
  research_workbench.app.yml   Databricks App (Streamlit)
src/
  data/       generator (done)          pipeline/   bronze/silver/gold SQL
  governance/ grants, row filter, tags  ai/         signals + drafts SQL, evaluate_drafts.py
  serve/      Lakebase DDL, sync, UC view   genie/  space config + benchmark questions
  app/        Streamlit app
tools/        evidence collectors (read run outputs, write evidence/*.md with redaction)
```

**Note:** this is **three jobs**, not one or two, because the access test must run under a different identity (`run_as`). It's kept as a separate small job.

## 5. Orchestration: job `research_copilot_daily` — built (D-047), evidence/09_orchestration.md
> **As built:** `resources/job.yml`; trigger is file arrival on `raw_landing/_manifests/` (written last per drop); queue enabled; tasks `apply_policies` → `refresh_pipeline` → `apply_tags` + `ai_signals_and_drafts` → `evaluate_drafts` + `sync_lakebase` → `publish_status_view`. The table below is the original plan.


- **Trigger:** file arrival on `/Volumes/capm_research_copilot_catalog/research/raw_landing/` (D-032). Manual runs are also allowed.
- **Compute:** serverless, `performance_target: STANDARD`.

| Order | Task | Type | Depends on |
|---|---|---|---|
| 1 | `apply_policies` | sql_task: governance.sql (entitlements table, policy functions) | — |
| 2 | `refresh_pipeline` | pipeline_task (research_pipeline, including the governed consumption MV) | 1 |
| 2b | `apply_tags` | sql_task: grants_and_tags.sql | 2 |
| 3 | `ai_signals_and_drafts` | sql_task (ai_query + MERGE) | 1 |
| 4 | `evaluate_drafts` | python task (MLflow) | 3 |
| 5 | `sync_lakebase` | python task (trigger synced tables, create workflow tables if missing) | 3 |
| 6 | `run_summary` | python task (prints JSON: counts, quarantine, eval pass/fail, timings) | 2, 4, 5 |

## 6. Time plan (about 7.5 hours)

| Stage | Work | Hours |
|---|---|---|
| Lakeflow | Pipeline SQL, expectations, quarantine, verification | 1.5 |
| Unity Catalog | Groups, service principal, grants, row filter, tags, access_test job, lineage query | 0.75 |
| GenAI | Signals and drafts SQL, prompts, evaluate_drafts | 1.75 |
| Lakebase | Synced tables, workflow tables, UC view | 1.0 |
| Genie | Space, instructions, benchmark | 0.5 |
| App | 4 Streamlit screens, deploy, smoke test | 1.5 |
| Orchestration and evidence | Daily job, trigger, evidence collectors | 0.5 |
| **Total** | | **7.5** |

## 7. Resolved points (D-033)

1. **Lakebase back to Unity Catalog:** exposing the review tables to UC needs either a registered Lakebase catalog (a separate UC catalog, which the context file's "everything in `research`" rule doesn't cover), or a small sync task copying review rows into `research.update_status`. **Approved:** the registered Lakebase catalog plus the view `research.v_update_status`, as a documented exception to "everything in `research`".
2. **`draft_model`:** per the earlier option C, use a different model family from the one that wrote the synthetic text, so the drafts aren't judged on text in their own style. **Approved:** a model from a different provider family, tested before use, chosen when the AI stage is built.
3. **Approved:** three jobs (see §4).
