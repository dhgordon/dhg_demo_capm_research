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
