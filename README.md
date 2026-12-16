Research Copilot — the earnings-day issuer update
Every issuer that reported overnight had a sourced draft by morning: 15 of 15. From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s.


All figures come from evidence/HEADLINES.md, which is generated from the live workspace. Every "measured" figure was measured on synthetic data.
Who it is for
* Buyer: VP of Capital Markets Research in Banking & Capital Markets.
* Executive sponsor: Head of Capital Markets Research.
* Users: the Research team, meaning equity research analysts who cover 15–20 issuers each.
* Data: entirely synthetic. The research firm (Hollinvarre Capital Research) and all 15 issuers are invented and labeled "(synthetic)". The names were checked against exchange listings and web results (evidence/name_check.md). There are no real companies, customers or people.
The problem, and why now
Writing an issuer update after an earnings release takes an analyst 16 hours over 2 days. They collect financials, read the earnings call transcript, check the news, compare results to consensus, and then write the note. Each analyst can only cover about 15–20 issuers, so adding a sector means hiring more analysts.




* Roughly half of the time an analyst spends on preparing an earnings release is gathering and reading, not thinking. This is based on an industry estimate that analysts spend 30–40% of their time collecting information.
* Coverage only grows by adding analysts, and the firm faces a hiring freeze
* Research-payment rules changed in the UK (joint payments allowed again from 1 August 2024) and the EU (the Listing Act removed the €1bn cap). Both put research quality and timeliness under explicit assessment.
* Clients have an alternative to a late update. In a 2026 survey, about 40% of institutional investors said they trust AI summaries as much as sell-side summaries.
* Research supervision requires every published claim to be supported and reviewed, which rules out "black-box" AI writing.


Sources and the items are in USE_CASE.md §3.
What it delivers
Outcome for the customer
	How it shows up
	Evidence
	Every issuer that reported overnight had a sourced draft by morning: 15 of 15.
	The morning queue in the Research Workbench app; each draft cites its facts, transcript and news
	04, 09
	The issuers that need attention rank first: the top 3 of the morning queue are the 3 planted issuers (ZDRV, ZFNW, ZPRV); calendar order ranks them 4, 5, 6.
	The attention score (named components with points) and its reasons on every row. The explainable score alone produces this ranking
	03, 05
	Every planted data problem was caught: 8 of 8; 31 of 32 feed-periods reconciled, with the 1 expected break.
	Quarantine with reasons, and reconciliation against vendor control totals
	02, 00
	Unpublished research stays inside Research
	Sales sees reported results but RESTRICTED scores, reasons and tone. An analyst sees only their sector. A non-admin identity is denied upstream tables
	06, 10
	Genie answers coverage questions correctly: 15 of 15 benchmark questions match the ground truth.
	"Ask Genie" in the app, run as the signed-in person
	08
	Review and approval are recorded
	Status, owner, notes and edits are stored in Lakebase, with one history row per change; edits survive every refresh
	07
	Value: time to write an issuer update after an earnings release
Value driver
	From the data (this demo)
	Illustrative value at the customer
	Assumption
	Gathering and reading replaced by a sourced first draft
	15 of 15 drafts ready; generating them took 75.5 s of task time
	16 → 6 hours of work per update
	Gathering and reading (about 8 h) is mostly automated, and drafting shrinks from about 4 h to 2 h 
	Analyst capacity freed
	Not measurable in a synthetic demo (EVAL_PROTOCOL.md §1)
	About $2.4M a year of analyst capacity freed (an assumption, not yet verified).
	1,600 updates a year × 10 hours saved each × $150 blended loaded cost an hour
	Same-day publication
	From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s (excludes model time)
	Within 24 hours, instead of about 2 days
	About 6 h of preparation plus 2–4 h of review
	Coverage per analyst
	—
	16 → 22 issuers, about 37% more, with no new hires (an alternative use of the same capacity, not extra value)
	Freed time is reinvested in coverage 
	

Not claimed: analyst hours saved are not measured. Per EVAL_PROTOCOL.md §6, there's also no "accurate, sourced draft" claim yet; see "How AI tools were used" below.
How it works
Raw synthetic vendor files land in a Unity Catalog volume, one folder per quarter, with control-total manifests written last. A file-arrival trigger on the manifests starts one Lakeflow Job. Its steps:


1. Apply the access policies.
2. Refresh a serverless Lakeflow pipeline (bronze → silver with quality rules, quarantine and reconciliation → gold).
3. Run a GenAI step that writes a tone flag and a sourced draft for every reporting issuer.
4. Evaluate the drafts.
5. Sync the drafts into Lakebase review records.
6. Publish the governed review status back to Unity Catalog.


Analysts work in a Databricks App and ask Genie questions. Both run as the signed-in person, so Unity Catalog decides what each person sees.


Stage
	What it does
	Implemented in
	Lakeflow
	Ingests 5 feeds with Auto Loader; 18 quality rules (fail, drop with quarantine, warn); reconciliation; gold results and the explainable score
	src/pipeline/*.sql, resources/pipeline.yml
	Unity Catalog
	Entitlements as data; a sector row filter and masks on unpublished fields, on the people-facing tables only; tags; lineage
	src/governance/, src/pipeline/05_consumption.sql, src/serve/update_status_view.sql
	GenAI
	ai_query with a strict JSON schema at temperature 0: a tone flag plus a sourced draft per issuer; MLflow 3 evaluation with 4 judges from a different model family
	src/ai/, EVAL_PROTOCOL.md
	Lakebase
	Review records (machine-owned and human-owned columns), constraints, a history trigger, an upsert sync, and Lakehouse Sync back to UC
	src/serve/workflow_ddl.sql, src/serve/sync_lakebase.py
	Genie
	A space over 2 governed tables, with definitions, joins, examples and 15 benchmarks
	src/genie/, tools/genie_build_and_test.py
	Databricks App
	Research Workbench: Overview, Morning queue, Issuer review (edit and approve), Ask Genie; user-token reads
	src/app/, resources/app.yml
	

The orchestration is in resources/job.yml. Full design: BUILD_PLAN.md.
Decisions and trade-offs
The full record, with the options considered, is in DECISIONS.md.


1. GenAI only, with an explainable score for the ranking (D-019, D-040). We chose this over a trained model because the tone of the earnings call, a key indicator, can be discerned, sourced drafts can be written. This enables the morning queue to be ranked by transparent rules (surprise against consensus, plus the GenAI tone flag).
2. The earnings-day issuer update as the use case (D-005). We chose it over new-sector coverage or a morning brief because it directly matches the success metric.
3. Planted problems and an answer key (D-011, D-036). We chose 8 planted findings with a recount-from-files check over clean data because we wanted to present typical problems within the scope of a demonstration.
4. Quarantine instead of silent drops (D-024, D-037). We chose to drop bad rows into a quarantine table with reasons over warn-only flags because this would demonstrate a realistic scenario. The manifest break is warn-only so it doesn't stop the demo.
5. Policies on a people-facing copy (D-039). We chose to put the row filter and masks on gold_coverage_results, not on the table the AI reads, because we wanted to demonstrate ABAC entitlements.
6. Entitlements as data (D-039). We chose an entitlements table over account groups because account groups would cause the results would be affected by the user running the job. (and the workspace didn't allow account-group creation).
7. The evaluation protocol written before the results (D-030, D-041, D-042). We chose dated, append-only protocol notes over editing the protocol because we wanted to track protocol changes.
8. One honest iteration (D-042). We chose to stop after one prompt iteration and withhold the "accurate draft" claim over iterating until everything passed because the source ID was embedded in text instead of in its own column.  The latter is a more realistic scenario.
9. A job-task upsert into Lakebase (D-043). We chose an upsert that touches only machine-owned columns over synced tables because tracking analyst changes over time is a realistic scenario
10. Lakehouse Sync for status in UC (D-044). We chose the change feed (Beta) over a nightly snapshot because it simulates real-time changes. (registering the catalog was blocked by permissions).
11. FastAPI over Streamlit (D-046). We chose server-rendered routes over Streamlit because every route can be verified because every page and link easier to test one by one.
12. A file-arrival trigger on the manifests (D-047). We chose to trigger on the files written last in each drop over a schedule because it implies batch runs only.  Evaluating archifacts upon their arrival is a realistic scenario.
How AI tools were used




* Tools: Claude Code as the coding agent, with the Databricks agent skills (databricks aitools install), loaded before each product: pipelines, Unity Catalog, jobs, bundles, Lakebase, AI Functions, MLflow evaluation, Genie and apps. Plus the Databricks CLI and SDK.
* Workflow: FEBAR_CONTEXT.md set the rules. The AI proposed options with a recommendation at every design point, the builder decided (DECISIONS.md), and every attempt and failure is in BUILD_LOG.md. The builder ran every commit.
* Practices that kept the AI honest:
   * The evaluation protocol was committed before any 2026Q3 result, and changes are dated notes.
   * Planted findings were recounted from the files and tables against an answer key.
   * The judges come from a different model family, and they weren't weakened to raise pass rates.
   * Drafts are generated once, so reruns can't silently change the evidence.
   * All evidence is regenerated from the live workspace by tools/generate_evidence.py, with emails, IDs and the host redacted.
* One iteration, before and after (evidence/05, BUILD_LOG.md):
   * Before: the frozen v1 prompt passed every protocol measure on 2026Q3. A manual review then found a tone reason citing a fact key that doesn't exist, which the sourcing check didn't cover. We made that check stricter with a dated note, and v1 then scores 14 of 15 on sourcing.
   * After: the v2 prompt fixed that defect (0 IDs in tone reasons), but showed two new failures. One draft repeated a transcript figure to flag a mismatch with the gold data (294 of 295 numbers match). One tone quote wasn't verbatim (sourcing 14 of 15).
   * Result: we stopped at one iteration, as planned, and make no "accurate, sourced draft" claim. The repeated figure also exposed an unplanned inconsistency in the synthetic transcript, now logged.
Repository layout and how to run it
FEBAR_CONTEXT.md  USE_CASE.md  BUILD_PLAN.md  EVAL_PROTOCOL.md  DECISIONS.md  BUILD_LOG.md
databricks.yml                bundle variables (catalog, schema, warehouse, models, app name); target dev, no host
resources/                    volume, pipeline, job (orchestration), generate_data and access_test jobs, app
src/data/                     synthetic source generator, prompts and spec
src/pipeline/                 Lakeflow SQL: bronze, silver plus quarantine, reconciliation, gold, consumption
src/governance/               entitlements, policy functions, tags, access test
src/ai/                       GenAI tone and drafts, prompts, MLflow evaluation
src/serve/                    Lakebase DDL and sync, governed status view
src/genie/                    benchmarks, ground truth, exported space definition
src/app/                      Research Workbench (FastAPI)
tools/                        evidence generator, smoke tests, setup and grant scripts
evidence/                     generated proof for every stage; start at evidence/README.md

Prerequisites:


* A Databricks workspace with serverless compute, a serverless SQL warehouse, Foundation Model APIs, and a Lakebase Autoscaling project research-workbench.
* The catalog capm_research_copilot_catalog with schema research.
* A service principal sp-research-reader. Put its application ID in .databricks/bundle/dev/variable-overrides.json as reader_sp_app_id; that file is git-ignored.


Run it, in order (<p> = your CLI profile):


databricks bundle validate --strict -t dev --profile <p>
databricks bundle deploy -t dev --profile <p>
databricks bundle run generate_data -t dev --params mode=generate --profile <p>   # synthetic files; 2026Q3 held back
databricks bundle run research_copilot_daily -t dev --profile <p>                  # policies, pipeline, AI, eval, Lakebase, status view
tools/setup_lakebase_cdc.sh <p>                                                     # one-time: Lakehouse Sync of review status to UC
python3 -I tools/genie_build_and_test.py --profile <p> build                        # Genie space (then: test)
databricks bundle run research_workbench -t dev --profile <p>                       # start the app
tools/grant_app_access.sh <p>                                                       # least-privilege grants for the app's service principal
databricks bundle run generate_data -t dev --params mode=release --profile <p>    # live demo: land 2026Q3; the job starts on file arrival
.venv/bin/python tools/generate_evidence.py --profile <p>                           # regenerate evidence/ from the live workspace
