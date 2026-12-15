# Use Case — Earnings-Day Issuer Update

> Status: draft. The use case framing (A) is decided (D-005). Items marked **PROPOSED** or **OPEN** still need the builder's decision.

## 1. Business problem

[YOUR WORDS]

Research preparation can take multiple days and needs more headcount as issuer and sector coverage expands. After an issuer reports earnings, an analyst collects results, reads the call transcript, scans news, compares results to consensus and only then writes the update. That limits how many issuers each analyst can cover and how quickly clients receive the update.

| | |
|---|---|
| **Industry** | Banking & Capital Markets |
| **Buyer** | VP of Capital Markets Research |
| **Executive sponsor** | Head of Capital Markets Research |
| **Domain owner** | Research |
| **Success metric** | Time it takes to write an issuer update after an earnings release |

## 2. The use case

[YOUR WORDS]

When an issuer reports, the platform brings in the new results, call transcript, news and consensus estimates. It flags what changed against expectations and drafts the issuer update, with a source for every claim. The analyst reviews, edits and approves the draft instead of building it from scratch. The approval is recorded, so supervisors can see who approved what and when.

## 3. Personas — PROPOSED, not yet confirmed

All personas are fictional roles. No real people or firms appear.

| Persona | Role in the journey | What they need |
|---|---|---|
| **Equity research analyst** (primary user) | Covers 15–20 issuers. Reviews, edits and approves the AI-drafted update. | A ranked queue of issuers that need attention, a sourced draft, and fast edit and approve. |
| **Research supervisor / compliance reviewer** | Signs off notes before publication. | An audit trail of the draft, the edits, the approver and the sources. |
| **Head of Capital Markets Research** (sponsor) | Asks portfolio-level questions across the coverage universe. | Answers in plain language from Genie, and evidence of time saved. |

## 4. End-to-end journey (business view)

Each stage uses the output of the one before it. Technical choices are decided later, in BUILD_PLAN.md.

1. **Ingest (Lakeflow):** raw synthetic issuer data lands as files and is loaded and cleaned automatically.
2. **Govern (Unity Catalog):** data is cataloged, access-controlled and traceable from source file to published update.
3. **AI (ML / GenAI):** issuers are flagged for results that differ from expectations, and a sourced draft update is generated.
4. **Serve (Lakebase):** drafts and the review workflow (draft → in review → approved) are stored for the app.
5. **Ask (Genie agent):** the sponsor and analysts ask questions across the coverage universe.
6. **Act (Databricks App):** the analyst reviews, edits and approves updates in one screen.

## 5. Value hypothesis — numbers OPEN

[YOUR NUMBERS] The baseline and target figures must come from the builder.

| Measure | Baseline | Target | Source of the number |
|---|---|---|---|
| Time to write an issuer update after earnings | OPEN | OPEN | OPEN |
| Issuers covered per analyst | OPEN | OPEN | OPEN |

## 6. Scope

- **In scope:** quarterly earnings updates for a fictional coverage universe made only of synthetic data. A human approves every update.
- **Out of scope:** real market data, automatic publication without approval, trading signals, and client distribution.

## 7. Open decisions

1. Confirm or change the personas in section 3.
2. Whether to add a short "add a new sector" closing scene (framing B) to show the headcount message.
3. The fictional firm and issuer names. They must be checked so they don't match real companies.
4. Which data issues to plant (for example an earnings miss or a guidance cut).
5. The baseline and target numbers in section 5.
