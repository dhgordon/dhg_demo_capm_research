# Business deck — slide titles and speaker notes

The speaker notes are drafts marked [YOUR WORDS]. Figures come from evidence/HEADLINES.md, or are labelled with their source or as illustrative assumptions (USE_CASE.md §6). Synthetic data only.

## 1. Every issuer that reports overnight has a sourced draft by morning

[YOUR WORDS] Open with the change we deliver: every issuer that reports overnight has a sourced draft by morning, so analysts review instead of gather. Everything you will see runs on synthetic data: the research firm and all 15 issuers are invented and labelled "(synthetic)".

## 2. 15 of 15 drafts by morning, the full refresh in 10 minutes, and every planted data problem caught

[YOUR WORDS] Lead with the outcome. Every issuer that reported overnight had a sourced draft by morning: 15 of 15. From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s (this run reused the drafts, so it excludes model time; generating the 15 drafts took 75.5 s of task time). Every planted data problem was caught: 8 of 8; 31 of 32 feed-periods reconciled, with the 1 expected break. Genie answers coverage questions correctly: 15 of 15 benchmark questions match the ground truth. All of this is synthetic data, measured live. The ask is a one-sector pilot over one earnings season. Sources: evidence/HEADLINES.md H1, H2, H3, H5.

## 3. An issuer update takes 2 days, and clients won't wait

[YOUR WORDS] The pain in one number: about 16 hours of analyst and associate work per update, over about 2 days. That number is an illustrative assumption for a firm like this, not a measurement. Most of it is gathering and reading: one industry estimate (Capco Institute Journal 61, 2025) puts the time sell-side analysts spend manually collecting and analyzing research at up to 30–40%. Why now: the UK (from 1 August 2024) and the EU Listing Act changed research-payment rules, and both require explicit assessment of research quality and its value. Clients have an alternative to a late update: in Brunswick's 2026 survey, 44% of institutional investors said they trust AI summaries of financial content as much as sell-side summaries. And coverage only grows by adding analysts, during a hiring freeze (assumption). Sources: USE_CASE.md §2 and §3.

## 4. Analysts stop gathering and start reviewing

[YOUR WORDS] Walk the four steps. Gathering: today an associate copies financials and consensus from a vendor terminal into spreadsheets; tomorrow the data lands and is cleaned before the analyst starts. Triage: today issuers are worked in calendar order; tomorrow a morning queue ranks them by transparent rules (surprise against consensus and guidance, plus a GenAI flag for cautious call tone). Drafting: today the analyst writes from a blank page; tomorrow they start from a sourced draft, edit it and approve it. Oversight: today the Head of Research asks associates for status; tomorrow they ask Genie. Source: USE_CASE.md §5.

## 5. One flow from vendor file to analyst approval; people step in only to review and approve

[YOUR WORDS] One connected flow. Raw vendor files land in a governed volume, one folder per quarter, with control-total manifests written last. Their arrival starts one Lakeflow Job: the pipeline cleans and reconciles, an explainable score ranks the issuers, and GenAI writes a tone flag and a sourced draft for each. Only the last two steps need a person: the analyst reviews and edits in the app, then approves, and the approval is recorded with who and when. The measured run: from the data landing to a refreshed queue, governed tables and review records in 10 min 12 s, excluding model time because the drafts were reused (evidence/HEADLINES.md H2).

## 6. What you're about to see: four stops in about 15 minutes

[YOUR WORDS] Set up the demo so they know what to look for. Stop 1: the 2026Q3 drop lands and the job starts by itself; watch the quarantine and the reconciliation (31 of 32 feed-periods reconcile, with the 1 expected break). Stop 2: the morning queue; the top 3 are the 3 planted issuers, ZDRV, ZFNW and ZPRV, where calendar order would rank them 4, 5 and 6 (H4). Stop 3: an issuer's sourced draft; every claim cites its fact, transcript or news item, and approving writes a history row in Lakebase. Stop 4: Ask Genie as the Head of Research, then show that a Sales reader sees unpublished fields masked. All data is synthetic.

## 7. Each leader's own KPI moves

[YOUR WORDS] Each leader sees their own KPI. For the Head of Capital Markets Research: the share of issuer updates published within 24 hours, and the cost per covered issuer. For the Research team: the median time from release to an approved update, and issuers covered per analyst. The demo measured readiness (15 of 15 drafts by morning) and pipeline time (10 min 12 s, excluding model time). It cannot measure hours or cost on synthetic data, so the pilot measures them from the app's timestamps. The 30% to 80% and 16 to 22 figures are illustrative assumptions from USE_CASE.md §6, not results.

## 8. About $2.4M a year of analyst capacity, with every assumption on the slide

[YOUR WORDS] Be explicit that this is illustrative. About $2.4M a year of analyst capacity freed (an assumption, not yet verified): 1,600 updates a year, times 10 hours saved each, times $150 blended loaded cost an hour (USE_CASE.md §6, evidence/HEADLINES.md H6). The 10 hours come from 16 hours down to 6: gathering and reading are mostly automated, and drafting halves with a sourced first draft. The firm can take the same capacity as coverage instead, 16 to 22 issuers per analyst; that is an alternative use, not extra value. Hours saved are not measured in a synthetic demo (EVAL_PROTOCOL.md §1); the pilot measures them.

## 9. You can trust it because every claim is sourced, governed and checked, and we show where it fell short

[YOUR WORDS] Four reasons to trust it. Governance: Unity Catalog applies a sector row filter and masks from an entitlements table, so an analyst sees only their sector and Sales sees results but not unpublished scores, reasons or tone; a non-admin service principal was denied the upstream tables. Data: 8 of 8 planted problems were caught, and 31 of 32 feed-periods reconciled with the 1 expected break. AI: every claim cites its source, and four judges from a different model family checked the drafts against a protocol written before the results. Limits: we make no "accurate, sourced draft" claim yet; after one iteration 294 of 295 numbers match and sourcing is 14 of 15 (evidence/05). A person approves every update.

## 10. Six Databricks capabilities on one governed platform

[YOUR WORDS] For the technical buyer, one page. Lakeflow Spark Declarative Pipelines in SQL ingest five feeds with Auto Loader and apply 18 quality rules, with quarantine and reconciliation; one Lakeflow Job runs everything on a file-arrival trigger. Unity Catalog governs it all, with entitlements as data, a row filter and column masks, tags and lineage. GenAI uses ai_query with a strict JSON schema at temperature 0, evaluated with MLflow 3. Lakebase holds the review workflow, and Lakehouse Sync streams its history back to Unity Catalog. Genie answers coverage questions over two governed tables. The Databricks App runs every read as the signed-in person. Everything is serverless and deployed as one bundle. Code: the repository README.

## 11. Prove it in one sector over one earnings season

[YOUR WORDS] Keep the pilot bounded: one sector of 15 issuers over one earnings season. Weeks 1 to 3: connect the vendor feeds and the coverage list. During the season: a shadow run alongside today's process, so nothing is published from the pilot without the normal review. Two weeks after the season: measure and decide. Success means the median time from release to an approved update beats your baseline, the share of updates published within 24 hours rises, and approved updates carry zero unsourced claims. From you: feed access, one sector team, a compliance reviewer, and your baseline publishing timestamps.

## 12. Choose the sector, and the next earnings season is the pilot

[YOUR WORDS] Close on the decision. Choose the sector, and the next earnings season is the pilot. Next steps: agree the sector and the team, name a compliance reviewer, and share feed access and baseline timestamps, so set-up can start in week 1. Repeat the headline: every issuer that reported overnight had a sourced draft by morning, 15 of 15, on synthetic data.
