# Decisions

Every decision made during the build: the decision, the options considered, and why.

> [YOUR WORDS] Claude drafted these entries from our conversation. Rewrite the "Why" in your own words.

---

## D-001 — Rules for working with the AI: FEBAR_CONTEXT.md

- **Date:** 2026-12-15
- **Decision:** Adopt FEBAR_CONTEXT.md as the rules every AI session must follow. CLAUDE.md points to it.
- **Options considered:** (a) a single context file plus a pointer file; (b) instructions repeated in each prompt.
- **Why:** [YOUR WORDS]

## D-002 — Where the code is hosted

- **Date:** 2026-12-15
- **Decision:** A public repository on a personal GitHub account.
- **Options considered:**
  - (a) A private repository on the enterprise-managed account. Allowed, but only works if it's connected through the submission form.
  - (b) An internal repository in a company organization. Blocked: the account doesn't have permission to create repositories there.
  - (c) A public repository on a personal account.
- **Why:** [YOUR WORDS]

## D-003 — Workspace, CLI profile and Unity Catalog location

- **Date:** 2026-12-15
- **Decision:** Use the dedicated serverless demo workspace through its existing local CLI profile. The profile name is kept out of the repo. Everything goes in `capm_research_copilot_catalog.research`.
- **Options considered:**
  - (a) Use the existing CLI profile for the demo workspace.
  - (b) Create a new profile with a shorter name.
- **Why:** [YOUR WORDS]

## D-004 — Commit author identity and who makes the commits

- **Date:** 2026-12-15
- **Decision:** Commits are authored as the personal GitHub account with its private noreply email. The builder runs `git commit` and `git push` personally. The AI tool stages the changes and proposes the commit message.
- **Options considered:**
  - (a) Personal account with the noreply email, or (b) the work email, which would be public.
  - (c) The AI tool commits, which adds a co-author trailer that names an internal tool; (d) the builder commits; (e) commit locally only and wait before pushing.
- **Why:** [YOUR WORDS]

## D-005 — Use case framing

- **Date:** 2026-12-15
- **Decision:** Framing A, the earnings-day issuer update. When an issuer reports, the system flags surprises and drafts a sourced update for the analyst to review and approve.
- **Options considered:**
  - (A) Earnings-day issuer update. Matches the success metric directly.
  - (B) New sector coverage. A strong headcount message, but it measures initiation time rather than update time.
  - (C) Morning research brief. Fits the metric weakly and spreads thinly across issuers.
- **Why:** [YOUR WORDS]

## D-006 — Personas

- **Date:** 2026-12-15
- **Decision:** Two personas: the equity research analyst (primary user) and the Head of Capital Markets Research (sponsor). The supervisor/compliance reviewer persona is dropped. Approvals are still recorded, but no separate reviewer role is shown in the demo.
- **Options considered:**
  - (a) Three personas, including a supervisor or compliance reviewer. A stronger audit-trail story, but more to build and present.
  - (b) Two personas, without the supervisor. A simpler demo.
- **Why:** [YOUR WORDS]

## D-007 — No "add a new sector" closing scene

- **Date:** 2026-12-15
- **Decision:** The demo has no live coverage-expansion scene. It stays focused on the earnings-day issuer update. The headcount point is spoken rather than shown.
- **Options considered:**
  - (a) Add a 2-minute "add a new sector" scene with a pre-run fallback. Shows the headcount saving, but is one more moment to build and rehearse.
  - (b) Skip it. A simpler demo with one focused storyline.
- **Why:** [YOUR WORDS]

## D-008 — Fictional names: style and clash rule

- **Date:** 2026-12-15
- **Decision:** Option C for style: invented names with a visible "(synthetic)" label and made-up 4-letter Z tickers. Strict rule for clashes: reject any name used by an active company, brand or trademark anywhere.
- **Options considered:**
  - Style: (A) obviously synthetic codes; (B) realistic invented names; (C) invented names with a label and Z tickers.
  - Clash rule: (A) strict; (B) moderate, which rejects only clashes in financial services, the demo's sectors or listed companies.
- **Why:** [YOUR WORDS]
- **Evidence:** evidence/name_check.md (16 of 28 candidates accepted).

## D-009 — Coverage universe

- **Date:** 2026-12-15
- **Decision:** 15 fictional issuers in 3 sectors of 5: semiconductors, regional banks, specialty retail.
- **Options considered:**
  - (A) 15 issuers in 3 sectors of 5.
  - (B) 12 issuers in 3 sectors of 4.
  - (C) 9 issuers in 3 sectors of 3.
- **Why:** [YOUR WORDS]

## D-010 — Firm and issuer names

- **Date:** 2026-12-15
- **Decision:** Approved the proposed assignment as it is. The firm is Hollinvarre Capital Research (synthetic), and the 15 issuers are listed in USE_CASE.md section 3b and evidence/name_check.md.
- **Options considered:**
  - (a) Approve the proposed assignment.
  - (b) Swap some names.
  - (c) Change the suffixes.
- **Why:** [YOUR WORDS]

## D-011 — How much to plant in the data

- **Date:** 2026-12-15
- **Decision:** Option A, focused. Plant 3 story signals (one per sector) and 3 kinds of data-quality problems: duplicate rows, a missing EPS value, and a ticker not in the coverage list. The exact issuers and numbers are approved separately.
- **Options considered:**
  - (A) Focused: 3 signals and 3 kinds of problems.
  - (B) Rich: 6 signals and 5 kinds of problems.
  - (C) Minimal: 1 signal and 1 kind of problem.
- **Why:** [YOUR WORDS]

## D-012 — Exact planted signals and data problems

- **Date:** 2026-12-15
- **Decision:** Approved the proposal as it is. The data covers 8 quarters (Q4 2024–Q3 2026; the range was corrected from a mislabeled "Q4 2025–Q3 2026", see D-017), and the demo opens on Q3 2026.
  - Story signals: S1 Dravmont (EPS miss and guidance cut), S2 Fenwarrow (jump in credit losses), S3 Pruvelle (beat with a cautious call).
  - Data problems: Q1 duplicates, Q2 missing EPS for ZTSR in Q2 2026, Q3 4 news rows tagged ZXQV.
  - Exact values are in src/data/SPEC.md.
- **Options considered:**
  - (1) Approve as proposed.
  - (2) Change some numbers or issuers.
  - (3) Use a different signal type for a sector.
- **Why:** [YOUR WORDS]

## D-013 — B1: Raw datasets and file formats

- **Date:** 2026-12-15
- **Decision:** Option B, Core 5. issuers.csv, financials.csv, consensus.csv, one text transcript per issuer per quarter, and news.json, all in the UC volume `raw_landing`.
- **Options considered:**
  - (A) Core 4, with actuals and consensus in one file.
  - (B) Core 5, with consensus separate.
  - (C) Core 5 plus daily prices.
- **Why:** [YOUR WORDS]

## D-014 — B2: How the synthetic data is generated

- **Date:** 2026-12-15
- **Decision:** Option B. Seeded Python generates the numbers. A Foundation Model writes the transcripts and news from prompts containing the exact planted facts. It runs as a serverless workspace job and ends with acceptance checks and a JSON summary.
- **Options considered:**
  - (A) Fully templated text, as a workspace job.
  - (B) Seeded numbers plus LLM-written text, as a workspace job.
  - (C) Generate locally and upload.
- **Why:** [YOUR WORDS]

## D-015 — B2b: Model for the synthetic text

- **Date:** 2026-12-15
- **Decision:** `databricks-claude-opus-5-5` writes the synthetic transcripts and news.
- **Options considered:**
  - (A) A large model, `databricks-claude-opus-5-5`.
  - (B) A small, fast model, `databricks-gpt-5-4-mini`.
  - (C) A model from a different family than the drafting model, decided in B5.
- **Why:** [YOUR WORDS]

## D-016 — Dataset schemas

- **Date:** 2026-12-15
- **Decision:** Approved the schemas in src/data/SPEC.md §5 with two changes:
  - News uses JSON Lines (`news.jsonl`).
  - Full transcripts are written only for the latest 2 quarters (2026Q2, 2026Q3), 30 files. The 6 older quarters get short summary files instead.
- **Options considered:**
  - (1) Approve as proposed, with full transcripts for all 8 quarters.
  - (2) Approve with changes.
- **Why:** [YOUR WORDS]

## D-017 — Quarter range correction

- **Date:** 2026-12-15
- **Decision:** Keep 8 quarters and correct the range to 2024Q4–2026Q3. All counts stay the same: 120 financials and consensus rows, and 30 full transcripts plus 90 summaries.
- **Options considered:**
  - (A) 8 quarters, 2024Q4–2026Q3.
  - (B) 4 quarters, 2025Q4–2026Q3, which halves the counts.
- **Why:** [YOUR WORDS]

## D-018 — Bundle skeleton and workspace host

- **Date:** 2026-12-15
- **Decision:** Approved the skeleton: `databricks.yml` with the variables catalog, schema, warehouse_id and text_model, and one `dev` target, plus the `raw_landing` volume. The workspace host is kept out of the repo and supplied through the CLI profile.
- **Options considered:**
  - (a) Commit the workspace URL in `databricks.yml`.
  - (b) Keep the host out of the repo.
- **Why:** [YOUR WORDS]
- **Evidence:** evidence/bundle_deploy.md

## D-019 — No ML model: GenAI only, with rule-based ranking

- **Date:** 2026-12-15
- **Decision:** Drop the ML ranking model. GenAI judges call tone and writes the sourced drafts. The morning queue is ranked by transparent rules (surprise against consensus, plus the GenAI tone flag). This meets the FE Bar's "ML or GenAI" requirement through GenAI.
- **Options considered:**
  - (a) Drop ML and rely on GenAI, with rule-based ranking.
  - (b) Keep ML with a real job, such as predicting which updates need the most analyst time.
- **Why:** [YOUR WORDS]

## D-020 — Use case approved

- **Date:** 2026-12-15
- **Decision:** Approved USE_CASE.md as written, including discovery assumptions Q1–Q8, the value case, the sourced "why now" pressures and the peak-fortnight opening. The 5 [CHECK] items are to be confirmed in their sources before the deck.
- **Options considered:**
  - (1) Approve as is.
  - (2) Approve with changes.
- **Why:** [YOUR WORDS]

## D-021 — Report dates: weekdays only; planted issuers report the same evening

- **Date:** 2026-12-15
- **Decision:** All report dates fall on weekdays. ZDRV, ZFNW and ZPRV report Q3 2026 on Thursday 2026-10-29, so the demo opens on Friday 2026-10-30 with all three in the queue. The text is regenerated so the transcripts' call dates match.
- **Options considered:**
  - (a) Fix the dates and regenerate.
  - (b) Keep the generated dates, which leaves 4 weekend reports and the three planted issuers on different days.
- **Why:** [YOUR WORDS]

---

# Build design decisions (2026-12-15) — the builder chose "all recommended"

## D-022 — Ingestion
- **Decision:** Raw files in the UC volume `raw_landing`, read with Auto Loader in a Lakeflow pipeline.
- **Alternatives:** Another source, such as Lakeflow Connect from a database.
- **Why:** [REWRITE IN YOUR WORDS] It matches the data already generated (D-013) and fits the FE Bar time budget.

## D-023 — One source per dataset
- **Decision:** One source per dataset, as generated.
- **Alternatives:** Add a second source (an internal coverage list with its own issuer ID, mapped to the vendor ticker).
- **Why:** [REWRITE IN YOUR WORDS] It keeps the build within 4–8 hours. The second source is a possible extension.

## D-024 — Data-quality actions
- **Decision:**
  - **Drop and count:** exact duplicates.
  - **Quarantine:** missing EPS, and tickers not in the coverage list. Rows go to `quarantine_records` and are kept out of silver.
  - **Warn:** consensus with fewer than 5 estimates, or a reporting issuer with no transcript.
  - **Fail the update:** a schema mismatch, or an empty issuers file.
- **Alternatives:** Warn only, with a quality-flag column and filtering in gold.
- **Why:** [REWRITE IN YOUR WORDS]

## D-025 — Governance personas
- **Decision:**
  - `research_analysts` see all tables, including unapproved drafts.
  - `research_readers` (sales) see gold financials and only *approved* updates, through a row filter.
- **Alternatives:** One analyst group with table-level grants only.
- **Why:** [REWRITE IN YOUR WORDS] Unpublished research must not reach sales before publication.

## D-026 — Identity for the access test
- **Decision:** A service principal, `sp-research-reader`, in `research_readers`. The test is a job with `run_as` set to that service principal, running queries that must succeed or be denied.
- **Alternatives:** A second human test user.
- **Why:** [REWRITE IN YOUR WORDS] There is no second user in the workspace, no tokens are handled locally, and no person's name appears in the evidence.

## D-027 — Lakebase pattern
- **Decision:** A hybrid.
  - Synced tables from gold (queue, drafts) for reads.
  - App-owned Postgres tables for reviews, edits, approvals and timestamps.
  - The workflow tables are exposed to Unity Catalog so Genie can report timeliness.
- **Alternatives:** A job task that upserts drafts into Lakebase and preserves human edits.
- **Why:** [REWRITE IN YOUR WORDS]

## D-028 — The intelligent step
- **Decision:** An explainable rule score plus `ai_query` for tone flags and sourced drafts. No trained model. This confirms D-019.
- **Alternatives:** A trained model as well.
- **Why:** [REWRITE IN YOUR WORDS]

## D-029 — Evaluating the AI output
- **Decision:**
  - Automatic checks: every number matches gold, the planted signals are mentioned, and every claim has a source.
  - MLflow GenAI judges for groundedness and relevance, on all 15 Q3 drafts.
- **Alternatives:** A human review rubric only.
- **Why:** [REWRITE IN YOUR WORDS]

## D-030 — Evaluation protocol
- **Decision:** EVAL_PROTOCOL.md (2026-12-15), with baselines, held-out data, measures, a timing rule and no-claim conditions, written before any results exist.
- **Alternatives:** A lighter protocol with automatic checks only and no baseline.
- **Why:** [REWRITE IN YOUR WORDS]

## D-031 — App framework and screens
- **Decision:** Python Streamlit as a Databricks App, with 4 screens: the morning queue, the issuer page (draft, sources, edit, approve), Ask Genie, and coverage status.
- **Alternatives:** Node/React (AppKit), or FastAPI with React.
- **Why:** [REWRITE IN YOUR WORDS] It fits the 4–8 hour budget.

## D-032 — Trigger
- **Decision:** A file-arrival trigger on `raw_landing`, with manual runs for the demo.
- **Alternatives:** A nightly schedule at 05:00.
- **Why:** [REWRITE IN YOUR WORDS] It matches "data lands, and drafts are ready by 7 a.m."

## D-033 — Build plan approved, with the recommendations on the open points
- **Date:** 2026-12-15
- **Decision:** BUILD_PLAN.md approved, with:
  - (1) A registered Lakebase catalog plus the view `research.v_update_status`. This is a documented exception to "everything in `capm_research_copilot_catalog.research`": only the Lakebase review tables live in that separate catalog.
  - (2) A drafting model from a different provider family than the synthetic-text model, tested before use.
  - (3) Three jobs, with the access test as its own job because it runs as the service principal.
- **Alternatives:** (1) a sync task copying review rows into `research.update_status`; (2) the same model as the text generator; (3) folding the access test into another job.
- **Why:** [REWRITE IN YOUR WORDS]

## D-034 — Generator revision: volume, file name, column style (K1–K3)
- **Date:** 2026-12-15
- **Decision:**
  - (K1) Keep the volume `raw_landing`. The prompt's `landing` is the same role under a different name.
  - (K2) Rename the generator to `src/data/generate.py`.
  - (K3) Revise D-016 to source-system column names, with different field names for the same thing (fundamentals `TICKER`, estimates `symbol`, news `tkr`).
- **Alternatives:** (K1) create `landing` and drop `raw_landing`; (K2) keep `generate_data.py`; (K3) keep clean snake_case names.
- **Why:** [REWRITE IN YOUR WORDS]

## D-035 — Source files and per-period layout, with the demo quarter held back
- **Date:** 2026-12-15
- **Decision:**
  - Five feeds: coverage (internal), fundamentals and estimates (two vendors), transcripts and news.
  - One folder per fiscal quarter (`period=YYYYQn`), with a control-total manifest per feed and period, written last.
  - 2024Q4–2026Q2 land up front. **2026Q3 is held back** in `_holdback/` and released live during the demo.
- **Alternatives:** single files per dataset (the original D-013 layout), with no holdback.
- **Why:** [REWRITE IN YOUR WORDS]

## D-036 — Messiness and planted findings F1–F8
- **Date:** 2026-12-15
- **Decision:** Plant F1–F8 (answer key in evidence/00_answer_key.md) in addition to the story signals S1–S3:
  - F1: 2 duplicates.
  - F2: 1 manifest mismatch.
  - F3: 1 missing EPS value.
  - F4: 4 unknown-ticker news items.
  - F5: 6 trailing-space tickers.
  - F6: 3 late news items.
  - F7: 3 thin-consensus rows.
  - F8: 4 missing guidance values.
  All selections are fixed lists or seeded, so the counts are stable.
- **Alternatives:** the original 3 planted problems only (D-011).
- **Why:** [REWRITE IN YOUR WORDS]

## D-037 — Pipeline quality rules R1–R18
- **Date:** 2026-12-15
- **Decision:** All recommended actions.
  - **FAIL:** R1 and R2 (coverage list), and R3 (unexpected columns in bronze).
  - **DROP and quarantine:** R4 duplicates, R5 missing EPS, R6 and R9 ticker not in coverage, R7 bad date or revenue, R11 missing estimates, R12 unknown news ticker, R14 empty news, R15 bad transcript header.
  - **WARN:** R8 missing guidance, R10 fewer than 5 estimates, R13 late news, R16 manifest count, R17 landed = loaded + quarantined, R18 transcript available.
- **Alternatives:** per rule, drop, warn or fail. In particular, R16 FAIL would stop the demo on the planted manifest break.
- **Why:** [REWRITE IN YOUR WORDS]

## D-038 — Release 2026Q3 now to test the full path
- **Date:** 2026-12-15
- **Decision:** Option A. Release the held-back 2026Q3 and run the pipeline, so every planted finding is evidenced now. Before the live demo, reset with `generate_data mode=generate` plus a pipeline full refresh, approved at that time.
- **Alternatives:** (B) keep 2026Q3 held back until the demo, which leaves the evidence incomplete.
- **Why:** [REWRITE IN YOUR WORDS]

## D-039 — Governance personas and rules (revises D-025)
- **Date:** 2026-12-15
- **Decision:**
  - **Personas:** P1 Head of Capital Markets Research (all sectors, unpublished fields visible); P2 Sector analyst (own sector only, unpublished visible); P3 Sales reader (all sectors, unpublished masked); P4 Platform admin and pipeline owner (reads the source gold tables).
  - **Rules:** a sector row filter, plus masks on the unpublished fields (`rule_score`, `score_reasons`, and later the drafts). They sit on the people-facing copy `gold_coverage_results`, never on tables the pipeline or AI read.
  - **Entitlements are stored as data** in `research.entitlements`, instead of the two groups planned in D-025, because account-level groups need account admin rights.
- **Alternatives:** the D-025 groups; dynamic views; policies directly on `gold_earnings_surprise`, which would make AI results depend on who ran the job.
- **Why:** [REWRITE IN YOUR WORDS]

## D-040 — Intelligent step: option A, with the models
- **Date:** 2026-12-15
- **Decision:**
  - The explainable score with named point components is stored on every gold row.
  - For every issuer reporting that night, `ai_query` produces a tone flag (with a verbatim quote) and a sourced draft (strict JSON schema, temperature 0, `failOnError => false`).
  - The rank comes from the score plus one named tone component (cautious 3 points, negative 5 points).
  - **Generator:** `databricks-gpt-5-4` (GPT family; it supports temperature 0 with strict JSON in batch).
  - **Judge:** `databricks-claude-opus-5-5`, a different family from the generator.
  - Four Guidelines judges: grounded, no invented data, actionable next step, hedged inference.
- **Alternatives:** (B) the top 5 only, which would have needed a protocol change; (C) a trained model, with no labels to train on. Some endpoints were rejected: `gpt-5-5`, `gemini-3-8-flash` and other newer endpoints reject temperature, and one endpoint isn't available for batch inference.
- **Why:** [REWRITE IN YOUR WORDS]

## D-041 — EVAL_PROTOCOL M6 clarification (dated note added before any 2026Q3 result)
- **Date:** 2026-12-15
- **Decision:** Option A. M6 = the binary grounded judge with a pass rate of at least 0.9, with failing drafts listed by name. Relevance is not measured; the other three judges are reported alongside.
- **Alternatives:** (B) add a numeric groundedness judge and a relevance judge, for six judges.
- **Why:** [REWRITE IN YOUR WORDS]

## D-042 — One honest iteration: prompt v2 plus a stricter M5
- **Date:** 2026-12-15
- **Decision:** After the frozen v1 run passed every measure, a manual review found an invalid source ID in a tone reason. The builder approved:
  - prompt v2, where the tone task has its own rules and no IDs in text;
  - a stricter M5, which checks every ID written anywhere in the text (dated protocol note added before the v2 result).
  - **Outcome:** the targeted defect is fixed, but v2 shows 2 new failures (ZFNW M4: a transcript figure repeated to flag a mismatch; ZQND M5: a non-verbatim tone quote). No "accurate, sourced draft" claim (protocol §6). The iteration stops at one, as instructed.
- **Alternatives:** keep v1 and report the original pass; iterate until everything passes, which would overfit the evaluation quarter.
- **Why:** [REWRITE IN YOUR WORDS]

## D-043 — Lakebase workflow records and refresh pattern
- **Date:** 2026-12-15
- **Decision:**
  - One review per `ticker × fiscal_quarter` in `workflow.update_reviews`. Machine-owned columns are refreshed from gold; human-owned columns are written by the app; `draft_ready_at` and the default `due_at` (report date + 1 day, 17:00) are set on insert.
  - Append-only `workflow.review_events`, written by a trigger with one row per changed field.
  - Constraints: a unique key, the allowed statuses, and an approval that records who and when.
  - Refresh is a **job-task upsert** (`sync_lakebase`, psycopg, SDK OAuth credential). This revises D-027's synced-table idea.
  - The existing Autoscaling project `research-workbench` is reused.
- **Alternatives:** a synced table plus a separate app table (D-027).
- **Why:** [REWRITE IN YOUR WORDS]

## D-044 — Review status into Unity Catalog with Lakehouse Sync (CDC, Beta), replacing the D-033 catalog registration
- **Date:** 2026-12-15
- **Decision:** Option A. Lakehouse Sync streams the Lakebase `workflow` schema's change history into `capm_research_copilot_catalog.research_workflow`. The view `research.v_update_status` holds the latest row per review, without draft text or notes, for Genie. The tables need REPLICA IDENTITY FULL. Measured latency was about 24 seconds.
- **Alternatives:** (B) a Delta snapshot export in the sync task, which isn't live. The D-033 plan (registering a catalog) is blocked, because there's no CREATE CATALOG on the metastore.
- **Why:** [REWRITE IN YOUR WORDS]

## D-045 — Genie agent: questions, tables, definitions
- **Date:** 2026-12-15
- **Decision:**
  - All 15 proposed benchmark questions.
  - Tables: `gold_coverage_results`, plus `v_update_status` rebuilt as a **governed** view (sector filter; tone and queue rank masked).
  - Definitions: miss < -3%, beat > +3%, otherwise in line; **late = not approved within 24 hours of the draft being ready**.
  - 4 reviews approved so Q12 and Q13 have data.
  - Text instructions, 4 example SQL pairs, 1 join and 5 starter questions. The space is exported to `src/genie/space.json`.
- **Alternatives:** include the ungoverned queue and signals tables; define "late" against `due_at` (blocked by the demo-clock mismatch).
- **Why:** [REWRITE IN YOUR WORDS]

## D-046 — Databricks App: screens, framework, style (revises D-031)
- **Date:** 2026-12-15
- **Decision:**
  - **Screens:** Overview, Morning queue, Issuer review and Ask Genie, as approved.
  - **Framework:** FastAPI with uvicorn and server-rendered HTML (Jinja), instead of D-031's Streamlit, so every route can be checked.
  - **Style:** plain and functional (one stylesheet, neutral layout, status badges).
  - **Identity:** user authorization (`sql`, `dashboards.genie`) for all UC and Genie reads. The app's service principal is used only for the entitlement lookup and Lakebase, where the app applies the entitlement: sector scope, unpublished visibility, and approval by P1 or by P2 within their own sector.
  - **Queue rank:** rule score plus tone points, as in D-040.
- **Alternatives:** Streamlit (D-031); a CSS framework; your own design.
- **Why:** [REWRITE IN YOUR WORDS]

## D-047 — Orchestration: one job, triggered when a drop is complete
- **Date:** 2026-12-15
- **Decision:**
  - **One Lakeflow Job,** `research_copilot_daily` (`resources/job.yml`), with 7 dependent tasks, `max_concurrent_runs: 1` and a queue.
  - **Trigger:** file arrival on `raw_landing/_manifests/`, because manifests are written last in every drop.
  - **Generate and evaluate once:** the AI task generates once per issuer × quarter × prompt version (`regenerate` forces new drafts), and evaluation runs once per quarter × prompt version, on the protocol's 2026Q3 only (`force_eval` forces a rerun). This keeps reruns safe and stops the evidence drifting.
  - **Clean-state reset (approved):** `generate_data mode=generate`, a pipeline full refresh, and deleting the Lakebase test reviews.
- **Alternatives:** a schedule; manual runs only.
- **Why:** [REWRITE IN YOUR WORDS]

## D-048 — One evidence generator from the live workspace
- **Date:** 2026-12-15
- **Decision:** `tools/generate_evidence.py` (Databricks SDK, the statement execution API, and psycopg with an OAuth credential) regenerates evidence 00b–10, HEADLINES and the README from the live workspace. It follows the prompt's numbering (01 pipeline, 02 data quality, 03 business results); the superseded old 01, 02, 03 and bundle_deploy files are removed. It makes small reversible live checks: switching personas and restoring P1 (06, 10), and one analyst note plus a sync-only run (07).
- **Alternatives:** keep the per-stage scripts and their earlier outputs.
- **Why:** [REWRITE IN YOUR WORDS]

## D-049 — Headline figures
- **Date:** 2026-12-15
- **Decision:** six headlines, in this order: coverage (15 of 15 drafts), time (10 min 12 s from data landing to refreshed state, excluding model time), quality (8 of 8 planted problems; 31 of 32 reconciled), AI triage (top 3 = the planted issuers; the score alone achieves it), Genie (15 of 15), and money ($2.4M a year, **not yet verified**). They're computed live into evidence/HEADLINES.md. The wording was drafted by the AI.
- **Alternatives:** the AI-quality figure (15 of 15 grounded; 294 of 295 numbers) was left out, because the protocol withholds the "accurate, sourced draft" claim.
- **Why:** [REWRITE IN YOUR WORDS]

## D-050 — Business deck: outline, numbers and pilot
- **Date:** 2026-12-16
- **Decision:**
  - **Outline:** the 12 proposed slides and action titles, approved as is (title; the answer up front; problem and why now; today versus tomorrow; one flow; the demo set-up; each leader's KPIs; the value case; trust; the platform; a bounded pilot; close).
  - **Numbers (option a):** headline figures come from evidence/HEADLINES.md. Other numbers are allowed only with their label on the slide: the 16-hour baseline and the USE_CASE.md §6 value drivers as illustrative assumptions, the checked public figures with their source (Capco 2025; Brunswick 2026), and the evaluation results from evidence/05 (294 of 295; 14 of 15).
  - **Pilot:** one sector of 15 issuers over one earnings season, in three phases: weeks 1–3 connect the feeds and the coverage list; a shadow run during the season; measure and decide 2 weeks after.
  - **Build:** a copy of the corporate template ("TEMPLATE Databricks Corporate Slide 2025"), built by tools/build_deck.py with the template's layouts, DM Sans and theme colours; PDF in deck/, slide text and speaker notes in deck/speaker_notes.md.
- **Alternatives:** (b) add the extra numbers to HEADLINES.md through the evidence generator first; (c) HEADLINES figures only, with the other points in words.
- **Why:** [REWRITE IN YOUR WORDS]
