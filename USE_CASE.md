# Use Case — Earnings-Day Issuer Update

> **Status: approved (D-020).** The framing (D-005), personas (D-006), scope (D-007), fictional names (D-008–D-010) and GenAI-only AI (D-019) are decided. On 2026-12-16 the builder checked the market and regulatory claims in §2 and §3 against their sources and reworded them to match (see the note at the end of §3). One [CHECK] remains, on FINRA Rule 2241.
> Markers: **[ASSUMPTION]** means invented for a realistic customer. **[CHECK]** means a market or regulatory claim to verify before it goes in the deck. **[YOUR WORDS]** means a narrative to rewrite in your own words.

**Customer (fictional):** Hollinvarre Capital Research (synthetic), the equity research arm of a mid-size broker-dealer. It covers about 400 issuers in 12 sectors across the US and Europe, with 25 analysts and 15 associates. **[ASSUMPTION]**
**Buyer:** VP of Capital Markets Research · **Executive sponsor:** Head of Capital Markets Research · **Domain owner:** Research
**Success metric:** time it takes to write an issuer update after an earnings release.

**The moment the demo opens on [YOUR WORDS]:** the busiest earnings fortnight of the year. About 120 of the firm's 400 issuers report in 5 trading days **[ASSUMPTION]**. Overnight, three covered issuers reported: a semiconductor maker that missed and cut guidance, a regional bank whose credit losses jumped, and a retailer that beat but sounded cautious. By 7 a.m. the analyst has a ranked queue and three sourced drafts. In today's process, those three updates would still be in progress two days later.

---

## 1. One-line outcome

[YOUR WORDS] Cut the time to write an issuer update after earnings from about **16 hours of work over 2 days to about 6 hours, published within 24 hours**. The same team can then cover about **37% more issuers (16 to 22 per analyst) without adding headcount**. **[ASSUMPTION]**

## 2. The problem in the customer's words

[YOUR WORDS]

> "Every earnings season my analysts spend most of their time collecting and reading, not thinking. An issuer update takes about two days to get out the door. In peak weeks, with over a hundred issuers reporting, updates queue behind each other and we publish after our competitors. The only way I've had to add coverage is to add people, and this year I can't."

**Quantified pain:** a median of **16 analyst and associate hours per update**. Roughly half of that is gathering and reading. That's consistent with an industry study estimating that sell-side analysts spend **up to 30–40% of their time manually collecting and analyzing company and industry research** ([Capco Institute Journal 61, 2025](https://www.capco.com/-/media/CapcoMedia/CAPCO/Capco-Institute/Journal-61/PDFs/Capco-Institute-Journal-61-Value-Dynamics_2025.ashx#page=44)). Earnings-day work is the most gathering-heavy part of the job. Across about 1,600 updates a year at a blended loaded cost of about $150 an hour, that's **about $3.8M a year spent preparing updates**, roughly half of it gathering and reading. **[ASSUMPTION]**

## 3. Why now

1. **Research payment rules have changed, and quality is now assessed explicitly.** The UK has allowed research to be paid for jointly with execution again since 1 August 2024 ([FCA instrument 2024/29](https://api-handbook.fca.org.uk/files/instrument/2024/FCA_2024_29.pdf#page=1)), and the EU Listing Act removed the €1 billion market-cap limit on joint payments ([Directive (EU) 2024/2811](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024L2811)). Both come with safeguards, including documented payment policies and explicit assessment of research quality and its value or usefulness, so brokers compete for research budgets on quality. Neither regime explicitly requires firms to assess research-delivery timeliness.
2. **Clients now have an alternative to a late update.** In Brunswick's 2026 institutional investor survey, 44% said they trust AI summaries of financial content as much as sell-side-written summaries ([Axios on the Brunswick survey, Feb 2026](https://www.axios.com/2026/02/05/institutional-investors-ai-investment-research-brunswick)). If the firm's update arrives two days after the release, clients may already have read an AI summary instead.
3. **Hiring freeze with growing coverage demand.** The firm has a headcount freeze and a cost target for the coming year, while sales asks for more coverage in growth sectors. **[ASSUMPTION]**

Constraint that shapes the solution: in the US, FINRA Rule 2241 requires firms to have written supervisory procedures covering research reports, and firms review notes before publication **[CHECK: confirm against the rule text on finra.org]**. Research rules require firms to control how claims are sourced and substantiated. They don't prohibit AI drafting, but published research must remain traceable, supportable and subject to appropriate controls.

> **Note, 2026-12-16:** the builder checked the claims above against their sources and reworded them to match the README. Changes: the analyst-time estimate is "up to 30–40%" of sell-side analysts' time; the survey figure is 44% (Brunswick, 2026), not about 40%; the payment rules require assessment of research quality and its value or usefulness, not timeliness; research rules don't prohibit AI drafting but require traceable, supportable, controlled research (replacing "rules out black-box AI writing").

## 4. Personas

| | Head of Capital Markets Research (executive sponsor) | Equity research analyst (Research, primary user) |
|---|---|---|
| **What they report upwards** | Tells the executive committee: coverage breadth (issuers covered), timeliness (share of updates published within 24 hours), client rankings, and cost per covered issuer. **[ASSUMPTION]** | Reports to the Head of Research on updates published within 24 hours, coverage, and client readership. **[ASSUMPTION]** |
| **How they work today** | Learns about bottlenecks after the fact. Asks associates for ad hoc cross-coverage views, which take days. | Covers 15–20 issuers. On earnings day, pulls numbers from a vendor terminal into Excel, reads the transcript and news, updates the model, writes, then waits for review. **[ASSUMPTION]** |
| **KPI they own** | Share of issuer updates published within 24 hours of release. Cost per covered issuer. | Median time from release to published update. Issuers covered per analyst. |
| **What they need from the solution** | A plain-language view across coverage: who reported, who missed, which updates are late. | A ranked queue of issuers that need attention, plus a sourced draft they can edit and approve quickly. |

## 5. Today versus tomorrow

| | Today | Tomorrow |
|---|---|---|
| **Gathering** | An associate copies financials and consensus from a vendor terminal into Excel, taking 2–3 hours per issuer. | Results, consensus, transcripts and news land automatically and are cleaned before the analyst starts. |
| **Triage** | Analysts work through reporting issuers in calendar order, and big surprises can wait in the queue. | A morning queue ranks issuers by transparent rules: how far results and guidance differ from consensus, plus a GenAI flag for cautious call tone. |
| **Drafting** | The analyst reads everything and writes from a blank page, taking 5–9 hours. | The analyst starts from a sourced draft (summary, results versus consensus, themes with transcript quotes, risks) and edits it in about 1–2 hours. |
| **Oversight** | The Head of Research asks associates for status, and answers take days. | The Head of Research asks Genie, "Which issuers missed consensus and still have no approved update?", and gets an answer in seconds. |

## 6. Value hypothesis: time to write an issuer update after an earnings release

All numbers are illustrative and every assumption is shown next to its number. **[ASSUMPTION]** applies to the whole table.

| Value driver | Current baseline | Expected change | Assumption | Illustrative value |
|---|---|---|---|---|
| Work hours per update | 16 hours (analyst plus associate) | −10 hours, to 6 hours | Gathering and reading (about 8 hours) are mostly automated, and drafting shrinks from about 4 hours to about 2 with a sourced first draft | 1,600 updates × 10 hours = **16,000 hours a year** freed |
| Value of freed time | $150 per hour, blended loaded cost | — | $350k analyst and $180k associate, about 1,900 hours a year, weighted by who does which step | 16,000 × $150 ≈ **$2.4M a year** of capacity |
| Elapsed time, release to publication | About 2 days | Within 24 hours (about 8–10 hours elapsed) | About 6 hours of preparation, plus 2–4 hours of review that still happens | Share published within 24 hours rises from about 30% to 80% or more |
| Coverage per analyst | 16 issuers | +6, to 22 issuers | Freed time is used for coverage instead of cost reduction (this is an alternative use of the $2.4M, not extra value) | 25 analysts × 6 = **+150 issuers** without new hires (about 9 avoided hires at 16 issuers each) |
| Unsourced claims in drafts | Not measured | 0 | Every AI statement links to a source table row or transcript passage | Faster compliance review, fewer rework loops |

How the pilot proves it: over one earnings season and one sector (15 issuers), measure the median time from release to approved update (the app records timestamps for draft ready, edits and approval) and compare it with the baseline from the firm's publishing timestamps.

## 7. The data

**A customer like this has these sources** (yearly volumes for about 400 issuers): **[ASSUMPTION]**

| Source system | Tables | Rows (approx., per year) | What's messy about it |
|---|---|---|---|
| Market-data vendor feed (fundamentals) | Reported quarterly financials | About 1,600 issuer-quarters, plus restatements | Duplicate deliveries, restated figures arriving as new rows, missing fields on preliminary releases |
| Market-data vendor feed (estimates) | Consensus snapshots | About 100,000 (daily snapshots) | Snapshot timing differs from release time, and the number of contributing estimates changes |
| Transcript provider | Earnings-call transcripts | About 1,600 documents | Transcripts arrive hours after the call, and the speaker format varies |
| News feed | News items tagged to issuers | About 50,000 | Tagging errors, including items tagged with identifiers outside the coverage list |
| Internal research management | Coverage list, analyst assignments, published notes | About 400 issuers, about 6,000 notes | Uses an internal issuer ID that doesn't match the vendor identifiers |

**The demo uses synthetic data shaped the same way** (src/data/SPEC.md): one slice of 15 issuers in 3 sectors over 8 quarters. It has 120 financials rows (plus 2 planted duplicates and 1 missing EPS value), 120 consensus rows, 30 full transcripts plus 90 summaries, and 304 news items (4 tagged with an unknown ticker). Three issuers carry planted earnings stories: an EPS miss with a guidance cut, a jump in credit losses, and a beat with a cautious call.

## 8. How the six stages serve the story

| Stage | What it does for Research |
|---|---|
| **Lakeflow** | Ingests the vendor files, transcripts and news as they arrive, removes duplicates and catches bad rows before an analyst sees them. Replaces the associate's copy-and-paste step. |
| **Unity Catalog** | Governs every table and document, limits access to the research group, and shows lineage from source file to published update, which supports supervisory review. |
| **GenAI** (D-019: no ML model) | Reads each transcript and the news to judge call tone, then drafts the update with a source for every claim. Replaces most of the reading and blank-page writing. The morning queue's ranking uses transparent rules (EPS, revenue and guidance surprise against consensus, plus the GenAI tone flag), so analysts can see why an issuer is at the top. |
| **Lakebase** | Stores drafts, analyst edits, approvals and timestamps as the live workflow behind the app. This is the system of record for "who approved what, when", and the source of the time-to-update metric. |
| **Genie** | Lets the Head of Research and analysts ask questions across coverage in plain language, including workflow status ("Which misses have no approved update yet?"). |
| **Databricks App** | Gives the analyst one screen for the work: the morning queue, the issuer page with the sourced draft, edit, and approve. |

## 9. What we will NOT build

- Real market data, real issuers or real people. Everything is synthetic.
- Automatic publication. A human approves every update.
- The analyst's valuation model, estimate changes or rating decisions. The draft may suggest, but the analyst decides.
- Trading signals or client distribution.
- A live "add a new sector" scene (D-007), multiple languages, or integration with an external publishing system.
- Coverage beyond the 15-issuer demo slice.
