# Build Plan

> Status: in progress. Each section is decided one at a time by the builder and recorded in DECISIONS.md. Sections marked **OPEN** are not decided yet.

The journey (FEBAR_CONTEXT.md §2): every stage uses the output of the stage before it.

```
raw synthetic files (UC volume)
  → Lakeflow ingest + quality checks (bronze → silver → gold)
  → Unity Catalog governance (access, tags, lineage)
  → ML / GenAI (flag issuers, draft sourced updates)
  → Lakebase (drafts + review workflow for the app)
  → Genie agent (questions across the coverage universe)
  → Databricks App (analyst reviews, edits, approves)
```

Everything lives in `capm_research_copilot_catalog.research` and is deployed with a Declarative Automation Bundle (`databricks.yml` + `resources/*.yml`).

| # | Decision | Status |
|---|---|---|
| B1 | Raw datasets and file formats | Decided (D-013) |
| B2 | How the synthetic data is generated | OPEN |
| B3 | Pipeline tables and data-quality rules (drop, quarantine or fail) | OPEN |
| B4 | Governance: access rules, tags, lineage evidence | OPEN |
| B5 | AI approach: how issuers are flagged, and how drafts are written and sourced | OPEN |
| B6 | Lakebase tables: synced data plus workflow state | OPEN |
| B7 | Genie agent: tables, instructions, sample questions | OPEN |
| B8 | App: framework and screens | OPEN |
| B9 | Orchestration and evidence capture (jobs, run summaries, evidence/ files) | OPEN |

## B1. Raw datasets and file formats — decided (D-013)

Five raw datasets land in the UC volume `capm_research_copilot_catalog.research.raw_landing`, one folder per dataset. Every row or file carries the issuer ticker.

| Dataset | Folder | Format | Contents | Planted problem (SPEC.md §3) |
|---|---|---|---|---|
| Issuers | `issuers/` | CSV | 15 issuers: ticker, name, sector, "(synthetic)" label | — |
| Financials | `financials/` | CSV | Reported quarterly actuals: revenue, EPS, gross margin, bank credit metrics, guidance | Q1 duplicates, Q2 missing EPS |
| Consensus | `consensus/` | CSV | Quarterly consensus estimates (EPS, revenue, next-quarter revenue) | — |
| Transcripts | `transcripts/` | Plain text, one file per issuer per quarter | Earnings-call transcripts (unstructured) | — |
| News | `news/` | JSON | Dated news items tagged by ticker | Q3 unknown ticker `ZXQV` |

The column-level schema is fixed when the generator is built (B2), and recorded in src/data/SPEC.md §5.
