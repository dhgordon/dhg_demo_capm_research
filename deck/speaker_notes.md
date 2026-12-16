# Business deck — slide titles and speaker notes

The speaker notes are the per-slide script from deck/roleplay-run-sheet.md (Say, Point, Lead, Ready), drafts marked [YOUR WORDS]. Figures come from evidence/HEADLINES.md, or are labelled with their source or as illustrative assumptions (USE_CASE.md §6). Synthetic data only.

## 1. Every issuer that reports overnight has a sourced draft by morning

[YOUR WORDS]
Say: This is about one moment: the morning after earnings. Today an update takes about two days. We'll show every reporting issuer with a sourced draft by morning, so your analysts review instead of gather. For you, that means updates out the same day.
Point: The title.
Lead: "Let me give you the answer first."
Ready:
- Is this real data? No. It's entirely synthetic: an invented firm and 15 invented issuers, each labelled "(synthetic)".
- Is this a product? It's a working prototype built on the Databricks platform, not a packaged product.

## 2. 15 of 15 drafts by morning, the full refresh in 10 minutes, and every planted data problem caught

[YOUR WORDS]
Say: Every issuer that reported overnight had a sourced draft by morning: 15 of 15. From the data landing to a refreshed queue, governed tables and review records took 10 minutes 12 seconds, excluding model time. Every planted data problem was caught, 8 of 8, and Genie answered all 15 benchmark questions correctly. For you, it means the morning starts with review, not collection. Ask the room: "Which of these four matters most to you?"
Point: Each number, left to right, then the ask bar.
Lead: "Here's why that matters now."
Ready:
- Why exclude model time? That run reused the drafts. Generating all 15 took 75.5 seconds of task time.
- Who planted the problems? We did, to test the pipeline. The answer key and the recount are in evidence 00 and 02.
- What is the ask? A one-sector pilot over one earnings season (slide 11).

## 3. An issuer update takes 2 days, and clients won't wait

[YOUR WORDS]
Say: An update takes about 16 hours of analyst and associate work over about 2 days. That's our illustrative assumption for a firm like yours, and one industry estimate puts collection and analysis at up to 30–40% of an analyst's time. Meanwhile, payment rules assess research quality, and 44% of institutional investors trust AI summaries as much as sell-side ones (Brunswick, 2026). For you, a late update is a lost read. Ask the room: "How close is 16 hours to what you see?"
Point: The 16 hours, then the four reasons.
Lead: "So what changes for the analyst?"
Ready:
- Where does 16 hours come from? It's an assumption for a firm like this (USE_CASE.md §2). The pilot replaces it with your publishing timestamps.
- Do the rules require timeliness? No. UK and EU rules require assessment of research quality and its value, not delivery speed. Timeliness is a commercial point.
- Source for 30–40%? Capco Institute Journal 61 (2025).

## 4. Analysts stop gathering and start reviewing

[YOUR WORDS]
Say: Four steps change. Gathering lands and is cleaned automatically, and triage becomes a ranked queue. Drafting starts from a sourced draft instead of a blank page, and oversight becomes a plain-language question. For you, the analyst's time moves from collecting to judging.
Point: The Drafting row.
Lead: "Here's how it flows end to end."
Ready:
- Does the AI publish? No. A person approves every update; nothing publishes automatically.
- Does it change estimates or ratings? No, that's out of scope. The analyst decides.

## 5. One flow from vendor file to analyst approval; people step in only to review and approve

[YOUR WORDS]
Say: Vendor files land, and one Lakeflow Job cleans, reconciles, scores and drafts them, starting by itself when the files arrive. A person steps in for only two steps, review and approve, and both are recorded with who and when. For you, people spend their time where judgement matters.
Point: Boxes 1–4 (automated), then the red boxes 5 and 6 (a person).
Lead: "Let me show you. Here's what to watch for."
Ready:
- What starts the job? A file-arrival trigger on the manifests, which are written last in every drop.
- What if two drops arrive together? The job queues. One run at a time (max concurrent runs 1).

## 6. What you're about to see: four stops in about 15 minutes

[YOUR WORDS]
Say: Four stops: the data landing, the morning queue, one issuer's review, and Genie. Watch three things: the issuers that need attention rank first, every claim in the draft points to its source, and each person sees only what they're entitled to. For you, that's speed, trust and control in one screen.
Point: The "Watch for" lines.
Lead: "Stop 1: the overnight drop."
Ready:
- Is it live? Stops 2–4 are live. Stop 1 is the completed run from the landing, because the full job takes about 10 minutes.

## 7. Each leader's own KPI moves

[YOUR WORDS]
Say: For you as Head of Research, it's the share of updates published within 24 hours, and cost per covered issuer. For the analysts, it's the median time from release to an approved update, and issuers per analyst. The demo measured readiness and pipeline time; the pilot measures the rest from the app's own timestamps. For you, it's your KPI, measured, not modelled.
Point: One KPI per column, then the "Pilot:" lines.
Lead: "Here's what that could be worth."
Ready:
- Where do 30% → 80% come from? They're illustrative assumptions (USE_CASE.md §6), not results.
- How will you measure? From the draft-ready, edit and approval timestamps that Lakebase stores per review.

## 8. About $2.4M a year of analyst capacity, with every assumption on the slide

[YOUR WORDS]
Say: About $2.4M a year of analyst capacity freed. That's an assumption, not yet verified: 1,600 updates a year, times 10 hours saved each, times $150 an hour. Or take it as coverage: 16 to 22 issuers per analyst with no new hires, which is an alternative use of the same capacity, not extra value. For you, the pilot turns this into a measured number. Ask the room: "Which assumption would you change first?"
Point: $2.4M, then each assumption row.
Lead: "Why should you trust any of this?"
Ready:
- Is $2.4M a saving? It's capacity, not cash, unless you choose to reduce cost.
- Why 10 hours? 16 hours down to 6: gathering and reading are mostly automated, and drafting halves.
- Hours measured? No. They're not measurable in a synthetic demo; the pilot measures them.

## 9. You can trust it because every claim is sourced, governed and checked, and we show where it fell short

[YOUR WORDS]
Say: Unity Catalog decides what each person sees, and the data is checked before anyone reads it: 8 of 8 planted problems caught. Every claim carries a source, and judges from a different model family checked the drafts. We also show the limits: 294 of 295 numbers match and sourcing is 14 of 15, so we make no "accurate draft" claim yet, and a person approves every update. For you, trust is shown, not asserted.
Point: The "Honest about the limits" card.
Lead: "Here's the platform underneath."
Ready:
- What failed? One draft repeated a transcript figure that disagreed with the gold data, and one tone quote wasn't verbatim (evidence 05).
- Why not iterate until it passes? That would tune the prompt to the test quarter. We stopped at one iteration, as the protocol said.

## 10. Six Databricks capabilities on one governed platform

[YOUR WORDS]
Say: Six capabilities on one platform: Lakeflow, Unity Catalog, GenAI with MLflow evaluation, Lakebase, Genie and the app. Everything is serverless and deployed as one bundle. For you, there's one place to govern, run and audit.
Point: Unity Catalog, then the footer.
Lead: "So how do we prove it with your data?"
Ready:
- Can we see the code? Yes. The repository has the code, and every stage has text evidence regenerated from the live workspace.
- Which model? A GPT-family model for drafting, and a Claude-family model as judge, so the judge is from a different family.

## 11. Prove it in one sector over one earnings season

[YOUR WORDS]
Say: One sector, 15 issuers, one earnings season. Weeks 1–3 connect your feeds, then we shadow-run alongside today's process and measure two weeks after the season. Success means the median time to an approved update beats your baseline, more updates go out within 24 hours, and approved updates carry zero unsourced claims. For you, it's a bounded decision with your own numbers. Ask the room: "Which sector would you start with?"
Point: Success criteria, then "What we need from you".
Lead: "So here's what I'm asking for."
Ready:
- Why shadow? Nothing changes for clients until the numbers are in.
- Who does the work? We do the set-up. You give us one sector team, a compliance reviewer, feed access and baseline timestamps.

## 12. Choose the sector, and the next earnings season is the pilot

[YOUR WORDS]
Say: Every issuer that reported overnight had a sourced draft by morning: 15 of 15. The value case is about $2.4M of capacity, as an assumption we'll measure. My ask: choose the sector today, and let's hold a 45-minute scoping session on [DATE — your choice, for example Tuesday 12 January 2027] with the sector lead and a compliance reviewer. PAUSE and wait for the answer.
Point: The three next steps.
Lead: "What questions do you have?"
Ready:
- Not ready to choose? "What would you need to see to choose?" Then agree that as the next step, with a date.
