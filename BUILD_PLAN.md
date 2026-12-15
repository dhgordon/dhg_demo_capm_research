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
| B2 | How the synthetic data is generated | Decided (D-014, D-015) |
| B3 | Pipeline tables and data-quality rules (drop, quarantine or fail) | OPEN |
| B4 | Governance: access rules, tags, lineage evidence | OPEN |
| B5 | AI approach: how drafts are written and sourced (GenAI only; no ML model, D-019) | OPEN |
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
| Transcripts | `transcripts/` | Plain text, one file per issuer per quarter | Full earnings-call transcripts for 2026Q2–2026Q3, short summaries for older quarters (D-016) | — |
| News | `news/` | JSON Lines (`news.jsonl`) | Dated news items tagged by ticker | Q3 unknown ticker `ZXQV` |

The column-level schema is approved in src/data/SPEC.md §5 (D-016).

## B2. How the synthetic data is generated — decided (D-014)

- **Where it runs:** a serverless Lakeflow Job deployed with the bundle. The code goes in `src/data/`.
- **Numbers:** seeded Python, so every run is identical. The S1–S3 values are hard-coded exactly as in SPEC.md §2, and the other issuers stay within ±3% of consensus.
- **Text:** a Foundation Model writes each transcript and news item from a prompt that contains that issuer's exact figures and planted facts. The model choice is still open.
- **Checks:** the SPEC.md §4 acceptance checks run at the end of the job. They confirm the planted facts appear in the text and that no real company or person names appear.
- **Reruns:** each file path is overwritten, so a rerun never adds duplicates beyond the planted Q1 duplicates. The text is generated once and regenerated only on purpose.
- **Evidence:** the job prints a JSON summary (file counts, planted problems found, check results), which is committed to `evidence/`.
