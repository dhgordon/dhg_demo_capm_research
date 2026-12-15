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
