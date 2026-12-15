# FE Bar Context — read before every task and follow it

## 1. Purpose

I am building my own FE Bar submission: a working prototype for a **VP of Capital Markets Research in Banking & Capital Markets**.

- **Problem:** Research preparation can take multiple days and requires additional headcount as issuer and sector coverage expands.
- **Executive sponsor:** Head of Capital Markets Research.
- **Domain owner:** Research.
- **Success metric:** Time it takes to write an issuer update after an earnings release.

## 2. Non-negotiable FE Bar rules

- **One connected journey from RAW data.** Start from raw synthetic or public data and go through: Lakeflow ingest → Unity Catalog governance → Lakebase operational serving → ML or GenAI → a Genie agent → a Databricks App. Each stage consumes the output of the previous one. No disconnected demos.
- **Text evidence only.** The evaluator reads TEXT only. Every stage needs committed text evidence that it ran: notebook outputs, run logs, query results, model output. Screenshots and recordings do not count. Source code alone fails the Build domain.
- **Readable repo.** The GitHub repo must be readable by the evaluator (public, or private EMU connected through the submission form).
- **Synthetic or public data only.** Never real customer data, customer names, people's names, internal system names or logos — not in code, data, docs, commit messages or the deck.
- **My own work.** Never use or imitate Solution Builder output, and never copy another person's build.
- **Also required:** a business deck (PDF, .txt or .md) and an AI role-play. We prepare those at the end.

## 3. How you work with me

- **Small, verifiable steps.** After each step, report: what you changed, how you verified it, what is next.
- **STOP AND ASK** before any decision about: the use case and story, personas, architecture and trade-offs, which data issues to plant, quality rules, access rules, AI approach, numbers in the value case, slide content and the narrative. Give two or three options with pros and cons and a recommendation. I decide.
- **BUILD_LOG.md:** keep a log of date, what you tried, what failed, what you changed and why. I use it to write how I used AI.
- **DECISIONS.md:** record every decision I make (decision, options considered, why). I will rewrite it in my own words.
- **[YOUR WORDS] markers:** mark every narrative, opinion and decision section you draft (README, DECISIONS.md, deck notes) with `[YOUR WORDS]` so I rewrite it myself. The use case, the decisions, the numbers and the words must be mine.
- **Secrets and profiles:** never print, log or commit tokens, passwords or connection strings. Never guess a Databricks CLI profile; ask me.

## 4. Engineering conventions

- **Workspace:** ask me for the workspace URL and CLI profile, then use `--profile <name>` on every CLI command.
- **Unity Catalog location:** everything lives under `capm_research_copilot_catalog.research`. Raw files go in a UC volume under that schema.
- **Deployment:** deploy everything with a Declarative Automation Bundle.
  - `databricks.yml` with variables (catalog, schema, warehouse_id, model endpoints) and one target.
  - `resources/*.yml` for pipelines, jobs and apps.
  - Commands: `databricks bundle validate`, `databricks bundle deploy`, `databricks bundle run <resource>`.
- **Compute:** prefer serverless: serverless Lakeflow pipelines, serverless jobs, a serverless SQL warehouse.
- **Pipelines:** write them in SQL (Lakeflow Spark Declarative Pipelines) unless Python is clearly better.
- **Idempotency:** reruns must be safe, with no duplicate rows when a step runs twice.
- **Run summaries:** every notebook task ends with `dbutils.notebook.exit(json.dumps(summary))`, a short JSON of what it did (rows, IDs, pass counts). Python file tasks print the same summary. The evidence step reads these back, because `.py` notebooks carry no outputs in the repo.
- **Agent skills:** if Databricks agent skills are installed, load the matching skill before each product (pipelines, Unity Catalog, Lakebase, apps, Genie, MLflow, jobs, bundles) and follow it.

## 5. Repository layout

```
README.md
FEBAR_CONTEXT.md
USE_CASE.md
BUILD_PLAN.md
EVAL_PROTOCOL.md
DECISIONS.md
BUILD_LOG.md
databricks.yml
resources/
src/data/
src/pipeline/
src/governance/
src/ai/
src/serve/
src/genie/
src/app/
tools/
evidence/
deck/
```

`.gitignore` must include: `.databricks/`, `.env`, `*.pem`, local notes, and any credential files.

## 6. Definition of done for every task

A task is done only when it is:

1. Code committed.
2. Deployed.
3. Run successfully in the workspace.
4. Verified with a query or API call whose output you show me.
5. Logged with a line added to BUILD_LOG.md.
