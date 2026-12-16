# FE Bar role-play — run sheet

[YOUR WORDS] Every script line below is a draft for you to rewrite in your own words. The labels, numbers and records were checked against the live app and workspace on 2026-12-16. Figures are from [evidence/HEADLINES.md](../evidence/HEADLINES.md), or labelled as illustrative assumptions (USE_CASE.md §6) or with their public source. Everything is synthetic data.

**The session:** 20 to 30 minutes with two AI personas. Present for about 17 minutes, then leave the rest for questions.
- **Business stakeholder ("Business"):** funds the decision. Think of them as the Head of Capital Markets Research. They care about updates out within 24 hours, coverage and cost per issuer.
- **Technical stakeholder ("Technical"):** must live with the solution. They care about governance, operations, integration, and whether the AI can be trusted.

**Scored on:** demo set-up, tell-show-tell, value communication, reading the room and professionalism.

---

## 1. Timing (about 17 minutes presenting)

| Mark | Slide or stop | Minutes | Cut first if behind |
|---|---|---|---|
| 0:00 | Opening script, then slide 1 | 1:30 | Shorten the recap |
| 1:30 | Slide 2: the answer up front | 1:30 | — |
| 3:00 | Slide 3: the problem and why now | 1:15 | Drop the why-now bullets 2 and 4 |
| 4:15 | Slide 4: today versus tomorrow | 0:45 | Point at Drafting only |
| 5:00 | Slide 5: one flow | 1:00 | — |
| 6:00 | Slide 6: demo set-up (Tell) | 0:45 | — |
| 6:45 | **Demo stop 1:** data lands (completed run) | 1:00 | Say it from slide 6 and skip |
| 7:45 | **Demo stop 2:** morning queue | 1:30 | — |
| 9:15 | **Demo stop 3:** issuer review of ZDRV | 2:30 | Skip the transcript click |
| 11:45 | **Demo stop 4:** Ask Genie | 1:15 | Skip the Sales-view switch |
| 13:00 | Slide 7: each leader's KPI | 0:45 | Merge into slide 8 |
| 13:45 | Slide 8: the value case | 1:15 | — |
| 15:00 | Slide 9: trust | 0:45 | Business only: one sentence |
| 15:45 | Slide 10: the platform | 0:30 | Business only: skip |
| 16:15 | Slide 11: the pilot | 0:45 | — |
| 17:00 | Slide 12: close and the ask | 0:30 | Never cut |
| 17:30 | Questions | to the end | — |

**Your own time check:** if you're not on slide 7 by 13:30, use the short close (section 11) at slide 11.

---

## 2. Opening script (0:00–1:30)

[YOUR WORDS]
1. **Recap the discovery pains.** "When we spoke, you told us three things. An issuer update after earnings takes about two days, most of it gathering and reading, not thinking. Coverage only grows when you add analysts, and headcount is frozen. And clients now have AI summaries if your update is late."
2. **State the goal.** "Today's goal is to show you that every issuer that reports overnight can have a sourced draft by morning, governed the way your compliance team needs, and to agree whether a one-sector pilot is worth running."
3. **Agree the agenda.** "About 15 minutes: the answer up front, a short demo with four stops, the value case with every assumption shown, and a bounded pilot. Then the rest of the time is yours."
4. **Ask what they want covered.** "Before I start, is there anything you need to see or hear today for this to be worth your time?"
5. **PAUSE.** Wait for the answer, then adapt:
   - **Business asks about cost or value:** say "I'll make sure we land on that" and give slide 8 more time.
   - **Technical asks about governance, integration or operations:** say "I'll show it in the demo and go deeper after" and use the technical variant (section 8).
   - **"Just show us":** go to slide 6 and the demo, and come back to slides 2–5 afterwards.
   - **Repeat their words back:** "So the key thing for you is …" Then write it down and close on it.

---

## 3. Spoken script per slide

Each slide uses the same block:
- **Say:** two to four sentences, ending with what it means for them.
- **Point:** where to point.
- **Lead:** the line that leads to the next slide.
- **Ready:** short answers to have ready.

These blocks are also the deck's speaker notes (tools/update_deck_notes.py copies them).

### Slide 1 — Every issuer that reports overnight has a sourced draft by morning
**Say:** This is about one moment: the morning after earnings. Today an update takes about two days. We'll show every reporting issuer with a sourced draft by morning, so your analysts review instead of gather. For you, that means updates out the same day.
**Point:** The title.
**Lead:** "Let me give you the answer first."
**Ready:**
- *Is this real data?* No. It's entirely synthetic: an invented firm and 15 invented issuers, each labelled "(synthetic)".
- *Is this a product?* It's a working prototype built on the Databricks platform, not a packaged product.

### Slide 2 — 15 of 15 drafts by morning, the full refresh in 10 minutes, and every planted data problem caught
**Say:** Every issuer that reported overnight had a sourced draft by morning: 15 of 15. From the data landing to a refreshed queue, governed tables and review records took 10 minutes 12 seconds, excluding model time. Every planted data problem was caught, 8 of 8, and Genie answered all 15 benchmark questions correctly. For you, it means the morning starts with review, not collection. **Ask the room:** "Which of these four matters most to you?"
**Point:** Each number, left to right, then the ask bar.
**Lead:** "Here's why that matters now."
**Ready:**
- *Why exclude model time?* That run reused the drafts. Generating all 15 took 75.5 seconds of task time.
- *Who planted the problems?* We did, to test the pipeline. The answer key and the recount are in evidence 00 and 02.
- *What is the ask?* A one-sector pilot over one earnings season (slide 11).

### Slide 3 — An issuer update takes 2 days, and clients won't wait
**Say:** An update takes about 16 hours of analyst and associate work over about 2 days. That's our illustrative assumption for a firm like yours, and one industry estimate puts collection and analysis at up to 30–40% of an analyst's time. Meanwhile, payment rules assess research quality, and 44% of institutional investors trust AI summaries as much as sell-side ones (Brunswick, 2026). For you, a late update is a lost read. **Ask the room:** "How close is 16 hours to what you see?"
**Point:** The 16 hours, then the four reasons.
**Lead:** "So what changes for the analyst?"
**Ready:**
- *Where does 16 hours come from?* It's an assumption for a firm like this (USE_CASE.md §2). The pilot replaces it with your publishing timestamps.
- *Do the rules require timeliness?* No. UK and EU rules require assessment of research quality and its value, not delivery speed. Timeliness is a commercial point.
- *Source for 30–40%?* Capco Institute Journal 61 (2025).

### Slide 4 — Analysts stop gathering and start reviewing
**Say:** Four steps change. Gathering lands and is cleaned automatically, and triage becomes a ranked queue. Drafting starts from a sourced draft instead of a blank page, and oversight becomes a plain-language question. For you, the analyst's time moves from collecting to judging.
**Point:** The Drafting row.
**Lead:** "Here's how it flows end to end."
**Ready:**
- *Does the AI publish?* No. A person approves every update; nothing publishes automatically.
- *Does it change estimates or ratings?* No, that's out of scope. The analyst decides.

### Slide 5 — One flow from vendor file to analyst approval; people step in only to review and approve
**Say:** Vendor files land, and one Lakeflow Job cleans, reconciles, scores and drafts them, starting by itself when the files arrive. A person steps in for only two steps, review and approve, and both are recorded with who and when. For you, people spend their time where judgement matters.
**Point:** Boxes 1–4 (automated), then the red boxes 5 and 6 (a person).
**Lead:** "Let me show you. Here's what to watch for."
**Ready:**
- *What starts the job?* A file-arrival trigger on the manifests, which are written last in every drop.
- *What if two drops arrive together?* The job queues. One run at a time (max concurrent runs 1).

### Slide 6 — What you're about to see: four stops in about 15 minutes
**Say:** Four stops: the data landing, the morning queue, one issuer's review, and Genie. Watch three things: the issuers that need attention rank first, every claim in the draft points to its source, and each person sees only what they're entitled to. For you, that's speed, trust and control in one screen.
**Point:** The "Watch for" lines.
**Lead:** "Stop 1: the overnight drop."
**Ready:**
- *Is it live?* Stops 2–4 are live. Stop 1 is the completed run from the landing, because the full job takes about 10 minutes.

### Slide 7 — Each leader's own KPI moves
**Say:** For you as Head of Research, it's the share of updates published within 24 hours, and cost per covered issuer. For the analysts, it's the median time from release to an approved update, and issuers per analyst. The demo measured readiness and pipeline time; the pilot measures the rest from the app's own timestamps. For you, it's your KPI, measured, not modelled.
**Point:** One KPI per column, then the "Pilot:" lines.
**Lead:** "Here's what that could be worth."
**Ready:**
- *Where do 30% → 80% come from?* They're illustrative assumptions (USE_CASE.md §6), not results.
- *How will you measure?* From the draft-ready, edit and approval timestamps that Lakebase stores per review.

### Slide 8 — About $2.4M a year of analyst capacity, with every assumption on the slide
**Say:** About $2.4M a year of analyst capacity freed. That's an assumption, not yet verified: 1,600 updates a year, times 10 hours saved each, times $150 an hour. Or take it as coverage: 16 to 22 issuers per analyst with no new hires, which is an alternative use of the same capacity, not extra value. For you, the pilot turns this into a measured number. **Ask the room:** "Which assumption would you change first?"
**Point:** $2.4M, then each assumption row.
**Lead:** "Why should you trust any of this?"
**Ready:**
- *Is $2.4M a saving?* It's capacity, not cash, unless you choose to reduce cost.
- *Why 10 hours?* 16 hours down to 6: gathering and reading are mostly automated, and drafting halves.
- *Hours measured?* No. They're not measurable in a synthetic demo; the pilot measures them.

### Slide 9 — You can trust it because every claim is sourced, governed and checked, and we show where it fell short
**Say:** Unity Catalog decides what each person sees, and the data is checked before anyone reads it: 8 of 8 planted problems caught. Every claim carries a source, and judges from a different model family checked the drafts. We also show the limits: 294 of 295 numbers match and sourcing is 14 of 15, so we make no "accurate draft" claim yet, and a person approves every update. For you, trust is shown, not asserted.
**Point:** The "Honest about the limits" card.
**Lead:** "Here's the platform underneath."
**Ready:**
- *What failed?* One draft repeated a transcript figure that disagreed with the gold data, and one tone quote wasn't verbatim (evidence 05).
- *Why not iterate until it passes?* That would tune the prompt to the test quarter. We stopped at one iteration, as the protocol said.

### Slide 10 — Six Databricks capabilities on one governed platform
**Say:** Six capabilities on one platform: Lakeflow, Unity Catalog, GenAI with MLflow evaluation, Lakebase, Genie and the app. Everything is serverless and deployed as one bundle. For you, there's one place to govern, run and audit.
**Point:** Unity Catalog, then the footer.
**Lead:** "So how do we prove it with your data?"
**Ready:**
- *Can we see the code?* Yes. The repository has the code, and every stage has text evidence regenerated from the live workspace.
- *Which model?* A GPT-family model for drafting, and a Claude-family model as judge, so the judge is from a different family.

### Slide 11 — Prove it in one sector over one earnings season
**Say:** One sector, 15 issuers, one earnings season. Weeks 1–3 connect your feeds, then we shadow-run alongside today's process and measure two weeks after the season. Success means the median time to an approved update beats your baseline, more updates go out within 24 hours, and approved updates carry zero unsourced claims. For you, it's a bounded decision with your own numbers. **Ask the room:** "Which sector would you start with?"
**Point:** Success criteria, then "What we need from you".
**Lead:** "So here's what I'm asking for."
**Ready:**
- *Why shadow?* Nothing changes for clients until the numbers are in.
- *Who does the work?* We do the set-up. You give us one sector team, a compliance reviewer, feed access and baseline timestamps.

### Slide 12 — Choose the sector, and the next earnings season is the pilot
**Say:** Every issuer that reported overnight had a sourced draft by morning: 15 of 15. The value case is about $2.4M of capacity, as an assumption we'll measure. My ask: choose the sector today, and let's hold a 45-minute scoping session on [DATE — your choice, for example Tuesday 12 January 2027] with the sector lead and a compliance reviewer. **PAUSE** and wait for the answer.
**Point:** The three next steps.
**Lead:** "What questions do you have?"
**Ready:**
- *Not ready to choose?* "What would you need to see to choose?" Then agree that as the next step, with a date.

---

## 4. Demo set-up (Tell, on slide 6)

**The four stops:**
1. Data lands.
2. The morning queue.
3. One issuer's review: ZDRV, Dravmont Semiconductor.
4. Ask Genie.

**Watch for:**
- The issuers that need attention rank first. Calendar order would put them 4th, 5th and 6th.
- Every claim in the draft points to its source (a fact, the transcript or a news item).
- Each person sees only what they're entitled to (Sales sees unpublished fields masked).

---

## 5. Demo sequence (one real record end to end: ZDRV, 2026Q3)

Signed in as **P1 Head of Capital Markets Research** (shown top right).

### Stop 1 — Data lands (completed run; about 1 minute)
**TELL before:** "Overnight, the 2026Q3 vendor drop landed. The manifests arrive last, and their arrival started the job."

**Clicks:**
1. Open the app's **Overview** tab ("This morning at a glance — 2026Q3").
2. Point at **The journey**:
   - Step 1: "666 rows across 32 feed-periods".
   - Step 2: "7 rows quarantined · 1 reconciliation break(s)".
   - Step 4: "15 drafts".
3. Point at **Data quality overnight**:
   - "31 / 32 feed-periods reconciled to vendor control totals".
   - The note "Break: fundamentals 2026Q3: manifest says 15, landed 17" (the 2 duplicate rows).
   - The "Quarantine by rule" line: R12 ×4, R4 ×2 and R5 ×1 (the order can vary).
4. Optional, for Technical: open the job run in the workspace and show 7 tasks, all succeeded, trigger FILE_ARRIVAL.

**TELL after:** "Before an analyst opened anything, bad rows were caught and the totals were checked against the vendor. That's the associate's copy-and-paste step, about two to three hours per issuer at a firm like yours [illustrative], gone from the time it takes to write the update."

### Stop 2 — Morning queue (about 1.5 minutes)
**TELL before:** "Now the analyst's first question: which issuer do I work on first?"

**Clicks:**
1. Click **Morning queue** ("Morning queue — 2026Q3").
2. Point at rows 1–3 and their **Attention score**:
   - 1 Dravmont Semiconductor (ZDRV): **34.9 (incl. +5 tone)**.
   - 2 Fenwarrow Bank (ZFNW): **31.0 (incl. +3 tone)**.
   - 3 Pruvelle Beauty (ZPRV): **19.5 (incl. +3 tone)**.
3. Point at the **Why** column for ZDRV: "EPS miss 12.7%; revenue -4.2% vs consensus; guidance -8.0% vs consensus; gross margin -310 bps q/q".
4. Point at **Call tone**: negative, cautious, cautious.
5. Say: "In calendar order these three report 4th, 5th and 6th, after ZORB, ZOSW and ZVRN."

**TELL after:** "The analyst starts on the issuer that missed, cut guidance and sounded negative, and can see why it's first. Triage takes seconds, not a morning of reading."

### Stop 3 — Issuer review of ZDRV (about 2.5 minutes)
**TELL before:** "Let's open the top one and take it to approval."

**Clicks:**
1. Click **Dravmont Semiconductor**. The header reads "ZDRV · Semiconductors · 2026Q3 · reported 2026-10-29".
2. **Results vs consensus:**
   - Revenue **$1,840.0M** against consensus **$1,920.0M**: **-4.2%**.
   - Diluted EPS **$0.62** against consensus **$0.71**: **-12.7%**.
   - Guidance **-8.0%**.
   - Attention score **29.9**. Say: "the queue added +5 for tone."
3. **Call tone:** **negative**, with the quote "This was a disappointing quarter, and our results came in below what we had expected and below what the investment community had anticipated."
4. **AI draft:** read the first sentence of the summary ("Dravmont Semiconductor reported a disappointing 2026Q3, with revenue of $1,840.0 million and diluted EPS of $0.62, both below consensus …").
5. Click the source link **F.eps_diluted** next to "Diluted EPS was $0.62 versus consensus of $0.71". The page jumps to the facts row it came from.
6. Under **Key themes**, point at "Inventory correction was the main driver of the miss". Click **T.ZDRV_2026Q3**, then **Show transcript**. Point at the news items too, for example **N-000018** "Dravmont issues weak guidance, sees inventory correction persisting".
7. In **Review**:
   - Set Status to **in review**, Owner to **Semiconductors analyst**, and Notes to "Check the Q4 guide against channel inventory". Click **Save**.
   - Point at the green "Saved to Lakebase" message and the new **History** rows: status, owner_role and analyst_notes, each with time and actor.
8. Set Status to **approved** and click **Save**. Point at "approved … by" in the Review line and the new history row.

**TELL after:** "From a blank page to an approved, sourced update in a few minutes of review. Every edit and the approval are recorded with who and when. Drafting from a blank page, about 5 to 9 hours today [illustrative], becomes review, and these timestamps are how the pilot measures it."

### Stop 4 — Ask Genie (about 1.25 minutes)
**TELL before:** "Now the Head of Research's question, without asking an associate."

**Clicks:**
1. Click **Ask Genie**.
2. Click the starter "Which misses don't have an approved update yet?", then **Ask**. Wait 10–30 seconds.
3. Expected result: **ZFNW (Fenwarrow Bank)**, because ZDRV was just approved in stop 3.
   - The approval reaches Unity Catalog through Lakehouse Sync in about 24 seconds.
   - If ZDRV still shows, say: "the approval is still syncing; it takes about half a minute."
4. Open **SQL Genie ran** for Technical.
5. Optional: show the Sales view (recorded).
   - The admin switch is `tools/set_entitlement.py --principal me --persona P3`, then reload.
   - The header shows "P3 Sales reader … unpublished fields hidden", and the Attention score, Why and Call tone show RESTRICTED or hidden.
   - Then switch back to P1.

**TELL after:** "The oversight question is answered in seconds, from the same governed data, and Genie runs as you, so it sees only what you're entitled to. Status no longer costs anyone time."

---

## 6. Close (on slide 12)

**Value recap per persona:**
- **Business:** "Updates out the same day, with every issuer drafted by morning (15 of 15). About $2.4M a year of capacity is the assumption, and the pilot measures it against your own publishing timestamps."
- **Technical:** "One governed platform. Unity Catalog decides who sees what, data is checked before anyone reads it, every claim is sourced and judged, and every change is recorded. One bundle and one job to run."

**Direct ask:** "Choose the sector today, and let's hold a 45-minute scoping session on [DATE] with your sector lead and a compliance reviewer. I'll send the success criteria and the data request by the end of the week."

---

## 7. Answer bank

Answer first, detail second. Each answer is marked:
- **[Platform]:** enforced by Databricks (Unity Catalog, the database, the job).
- **[App]:** enforced by the app's code.

Each answer also gives its evidence, and what that evidence doesn't show.

| Topic | Answer (two sentences) | Enforced by | Evidence | What it doesn't show |
|---|---|---|---|---|
| **Success criteria** | Four targets: a draft for 100% of reporting issuers by 7 a.m.; the median time from release to an approved update below your baseline; 80% or more of updates published within 24 hours, against about 30% today [illustrative]; and zero unsourced claims in approved updates. Each is measured from the app's draft-ready, edit and approval timestamps and your publishing timestamps. | [App] timestamps written by [Platform] Lakebase triggers | HEADLINES H1; USE_CASE.md §6; evidence 07 | Your baseline: the 30% is an assumption |
| **Cost** | We haven't priced it in this demo, and I won't guess a number. The cost drivers are serverless job and pipeline minutes (about 10 minutes per drop), model tokens per draft (75.5 seconds of task time for 15 drafts), Lakebase and the app, and we size them in scoping from your volumes (about 1,600 updates a year) using the billing system tables. | — | HEADLINES H2; evidence 09 | No dollar figure; no load test at full coverage |
| **Disagrees with the manual process** | The sector analyst owns the update and resolves any disagreement before approval: they edit the update text, set "changes requested" or add a note, and only P1, or P2 in their own sector, can approve. In the pilot's shadow run, the compliance reviewer compares each approved draft with the manual note within the 24-hour window, and every difference is logged as a review note and counted. | Approval rule [App]; the history row for every change [Platform] (a database trigger; the app can't rewrite history) | evidence 07; evidence 05 (ZFNW: a transcript figure that disagreed with gold was caught) | The shadow-run comparison hasn't been run yet |
| **Trusting the AI** | Don't trust it blindly: every claim carries a source ID that links to the fact, transcript or news item, and a person approves every update. Judges from a different model family checked the drafts against a protocol written before the results: 294 of 295 numbers match, and sourcing is 14 of 15, so we make no "accurate draft" claim yet. | Strict JSON schema in `ai_query` [Platform]; approval [App] | evidence 04, 05; EVAL_PROTOCOL.md | Accuracy on real data; a single quarter of synthetic data |
| **Late or corrupted file** | A late file just starts the job later: the job runs when the manifest lands, and drops queue one at a time. A corrupted file is caught: rows that break a rule are quarantined with the reason (7 overnight: R12 ×4, R4 ×2, R5 ×1), totals are reconciled against the vendor manifest (1 break flagged: fundamentals 2026Q3, manifest says 15, landed 17), and unexpected columns are rescued instead of dropped. | [Platform] Lakeflow expectations, Auto Loader, the job trigger and queue | evidence 01, 02, 09 | A missing manifest (the job wouldn't start, and no alert is configured); recovery from a partial drop |
| **Security** | Unity Catalog enforces who sees what: a sector row filter and masks on unpublished fields, and the app and Genie run as the signed-in person. A non-admin identity was denied the upstream tables, and the app's own service principal can read only the entitlements table and can't edit or delete history. | Filter, masks, user-token reads and grants [Platform]; the Lakebase entitlement check on edits [App] | evidence 06, 10 | Your identity provider and groups (entitlements are a table here) |
| **Integration** | Files land in a Unity Catalog volume, so your vendor exports or Lakeflow Connect feed the same pipeline. Review status streams back to Unity Catalog for BI. Publishing to your research system is out of scope; the approved text is in Lakebase, ready for an API or export. | [Platform] | README; USE_CASE.md §9 | No connection to real vendors or a publishing system |
| **Operations** | One bundle deploys everything, and one job runs it, started by file arrival, with one run at a time and safe reruns: drafts are generated once, and the tables rebuild without duplicates. Failures show in the job run with the task and error, as in the logged evaluate_drafts failure that we fixed. | [Platform] | evidence 09; BUILD_LOG.md | Alerting, on-call and SLAs; not configured |

---

## 8. Technical persona variant: where to go deeper

Offer: "Do you want to go deeper on any of these?" Spend up to 8 minutes in total, and stop when they nod.

| Area | Show | Time |
|---|---|---|
| Governance | `src/governance/governance.sql` (filter and masks from the entitlements table), then evidence 06 (the 4 access-test phases and SHOW GRANTS) | 2–3 min |
| Data quality | `src/pipeline/02_silver.sql` (expectations and quarantine), then evidence 02 (the quarantine and reconciliation tables) | 2 min |
| AI evaluation | EVAL_PROTOCOL.md (the dated notes), then evidence 05 (M1–M7, v1 against v2) | 2–3 min |
| Lakebase and sync | `src/serve/workflow_ddl.sql` (constraints, the history trigger), then evidence 07 (the edit survives a rerun) | 1–2 min |
| Operations | `resources/job.yml` (7 tasks, the file-arrival trigger, the queue), then evidence 09 | 1 min |

---

## 9. Pre-flight checklist (the morning of the session)

- [ ] **Fresh drafts within 24 hours of the session.** Otherwise the Overview's "late" card shows 15, because lateness counts 24 hours from draft-ready. Run the approved reset: `generate_data mode=generate`, a pipeline full refresh, and delete the Lakebase rows. Then run `mode=release` and let the job finish. (Needs your approval on the day; it changes the evidence.)
- [ ] **No new data landed since the evidence was generated.** Check that HEADLINES.md still matches. After a reset and release, rerun `tools/generate_evidence.py` and check that the headline values are unchanged.
- [ ] **App warmed up.** Open Overview, Morning queue, ZDRV and Ask Genie once each, and ask one Genie question. Check that the app status is ACTIVE.
- [ ] **Starting persona set:** your entitlement row is **P1** (header: "P1 Head of Capital Markets Research").
- [ ] **Demo record reset:** ZDRV is status **new**, with no owner, no notes and no edited text. ZFNW is not approved.
- [ ] **A recording open for every live demo stop** (2, 3, 4 and the Sales view), each in its own tab at the start.
- [ ] **Every appendix link tested:** the repository, evidence/HEADLINES.md, evidence 02, 05, 06 and 07, and the deck PDF.
- [ ] **Timer visible.** The short-close trigger time is set (see section 11).

---

## 10. Demo route

| Stop | Live or recorded | Fallback |
|---|---|---|
| 1 Data lands | **Completed run**, shown live on Overview (the job takes about 10 minutes) | Recording, or evidence 01, 02 and 09 |
| 2 Morning queue | **Live** | Recording; or evidence 03 (queue order) |
| 3 Issuer review (ZDRV) | **Live** | Recording; or evidence 07 (edit, history, survives a rerun) |
| 4 Ask Genie | **Live** (10–30 s per answer) | Recording; or evidence 08 (15 of 15) |
| Sales view (P3) | **Recorded** (switching persona live is an admin action) | Evidence 06 and 10 |

---

## 11. Short close (if the session ends early)

**Triggers:**
1. A persona starts to wrap up ("We're nearly out of time", "Thanks, this was useful").
2. Your set time passes without the ask: **minute 18 if slide 12 hasn't been shown**.

**Script (four sentences):**
- "Every issuer that reported overnight had a sourced draft by morning, 15 of 15."
- "At a firm like yours that's about $2.4M a year of analyst capacity, as an assumption the pilot will measure."
- "The next step is bounded: one sector, 15 issuers, one earnings season, shadow-run alongside today's process."
- "Can we choose the sector and hold the scoping session on [DATE]?"

---

## 12. Claims likely to be probed

| Claim (exact wording) | Evidence | What it doesn't cover |
|---|---|---|
| "Every issuer that reported overnight had a sourced draft by morning: 15 of 15." | HEADLINES H1; evidence 04, 09 | Draft quality (see "no accurate-draft claim"); real volumes |
| "From the data landing to a refreshed queue, governed tables and review records in 10 min 12 s." Always add "excluding model time". | HEADLINES H2; evidence 09 (run 136880250426137); drafting took 75.5 s of task time (evidence 05) | A run with fresh drafts end to end; scale beyond 15 issuers |
| "Every planted data problem was caught: 8 of 8; 31 of 32 feed-periods reconciled, with the 1 expected break." | HEADLINES H3; evidence 00, 02 | Problems we didn't plant |
| "The top 3 of the morning queue are the 3 planted issuers (ZDRV, ZFNW, ZPRV); calendar order ranks them 4, 5, 6." | HEADLINES H4; evidence 03, 05 | That the tone flag adds ranking value: the score alone produces this top 3 |
| "Genie answers coverage questions correctly: 15 of 15 benchmark questions match the ground truth." | HEADLINES H5; evidence 08 | Questions outside the 15 benchmarks; personas other than P1 |
| "About $2.4M a year of analyst capacity freed (an assumption, not yet verified)." | HEADLINES H6; USE_CASE.md §6 | Any measured hours or cost |
| "Every claim carries a source; sourcing is 14 of 15 and 294 of 295 numbers match." | evidence 05 | Accuracy on real data; it's one quarter |
| "Sales sees reported results but not unpublished scores, reasons or tone; a non-admin identity is denied upstream tables." | evidence 06, 10 | Groups from your identity provider |

---

## Appendix — Running the demo from the Databricks workspace UI

These are the UI steps, in order. The job, pipeline and app names were checked against the bundle; the menu labels may differ slightly in the UI.

### A. Reset to a clean state (45–60 minutes before the session)

This must happen within 24 hours of the session, or the Overview's "late" card shows 15. It changes the evidence, so run it only after you've approved it on the day.

1. **Pause the trigger.** In **Jobs & Pipelines**, open **[dev] Research Copilot - daily** and click **Pause** under **Schedules & Triggers**. Otherwise the reset's own files start the job.
2. **Put 2026Q3 back into holdback.**
   - Open **[dev] Research Copilot - synthetic source exports** and choose **Run now with different parameters**.
   - Set `mode` = `generate` and run it. Wait for **Succeeded**.
3. **Rebuild the pipeline from scratch.** Open **[dev] Research Copilot - pipeline**, use the arrow next to **Start** to choose **Full refresh all**, and confirm. Wait for **Completed** (about 4 minutes).
4. **Clear the Lakebase review records.** In Lakebase, open project **research-workbench**, branch **production**, then **SQL Editor**, and run:
   ```sql
   DELETE FROM workflow.review_events;
   DELETE FROM workflow.update_reviews;
   ```
5. **Check your persona.** In the workspace **SQL Editor** (serverless warehouse), run the query below. It should return `P1 | ALL | true`; if not, use the "switch back" update in section C.
   ```sql
   SELECT persona, allowed_sector, can_see_unpublished
   FROM capm_research_copilot_catalog.research.entitlements WHERE principal = current_user();
   ```
6. **Do a clean run of 2026Q2.** On **[dev] Research Copilot - daily**, click **Run now** and wait until all 7 tasks succeed (about 10 minutes). The app now shows 2026Q2.
7. **Resume the trigger.** Click **Resume** under **Schedules & Triggers**.

### B. Land the overnight drop (at least 20 minutes before the session)

1. **Release 2026Q3.** Open **[dev] Research Copilot - synthetic source exports**, choose **Run now with different parameters**, set `mode` = `release`, and run it. Data is copied first and manifests last.
2. **Watch the job start by itself.** On **[dev] Research Copilot - daily**, open the **Runs** tab.
   - A new run appears with trigger **File arrival**. Wait until all 7 tasks are green (about 10 minutes).
   - The drafts are reused, so this run is the 10 min 12 s path, and the "late" count starts at 0.
3. **Keep this run open in a tab** for stop 1.

### C. Run the demo

**Warm-up (5 minutes before):**
1. Open **Compute → Apps → research-wb-david-gordon** and check it shows **Running**. Open its URL.
2. Click **Overview**, **Morning queue**, **Dravmont Semiconductor** and **Ask Genie** once each, and ask one Genie question.
3. Check the header reads **P1 Head of Capital Markets Research**.
4. Open the recordings, one tab per stop.

**Stops 1–4:** follow section 5. The ZDRV clicks, labels and expected values are there.

**Sales view (optional, better recorded):**
1. In the workspace SQL Editor, switch to P3:
   ```sql
   UPDATE capm_research_copilot_catalog.research.entitlements SET persona = 'P3', can_see_unpublished = false WHERE principal = current_user();
   ```
2. Reload the app. The header shows "P3 Sales reader … unpublished fields hidden".
3. Switch back to P1:
   ```sql
   UPDATE capm_research_copilot_catalog.research.entitlements SET persona = 'P1', can_see_unpublished = true WHERE principal = current_user();
   ```

### D. Afterwards (to repeat the demo)

Put ZDRV back to new in the Lakebase SQL Editor. The history keeps the extra rows, which is expected.

```sql
UPDATE workflow.update_reviews
SET status = 'new', owner_role = NULL, analyst_notes = NULL, edited_text = NULL, approved_at = NULL, approved_by = NULL
WHERE ticker = 'ZDRV' AND fiscal_quarter = '2026Q3';
```

After a reset and release, the committed evidence describes the earlier runs. Rerun `.venv/bin/python -I tools/generate_evidence.py --profile <p>` (CLI) and check that the HEADLINES values are unchanged.
