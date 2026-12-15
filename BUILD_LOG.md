# Build Log

Date · what was tried · what failed · what changed and why. Used to write how AI was used in the build.

| Date | What we tried | What failed | What changed and why |
|---|---|---|---|
| 2026-12-15 | Provisioned a serverless demo workspace with a SQL warehouse, Foundation Model APIs and a Lakebase (Autoscaling) project. | The provisioning helper's "wait for deployment" command failed with an authentication error, and its automated sign-in was rejected. | Signed in through the browser instead, and polled the deployment API directly until the workspace was active. |
| 2026-12-15 | Checked that the workspace's components work. | — | The serverless SQL warehouse is running, a Foundation Model endpoint answered both a direct call and SQL `ai_query`, and the Lakebase endpoint is active. |
| 2026-12-15 | Installed Databricks agent skills for the coding agent (`databricks aitools install`). | — | Gives the agent current product guidance for pipelines, Unity Catalog, Lakebase, Apps, Genie, MLflow, jobs and bundles. |
| 2026-12-15 | Created the GitHub repository. | Public visibility is not allowed on the enterprise-managed account. Internal visibility requires an organization, and the account can't create repositories in the available organizations. | Recreated the repository as public on a personal account and deleted the empty enterprise copy (see D-002). |
| 2026-12-15 | Wrote FEBAR_CONTEXT.md, CLAUDE.md and .gitignore. | — | Defines the rules every session follows. Confirmed by the builder. |
| 2026-12-15 | Read-only access check: `databricks auth describe`, plus reading the catalog and schema. | The first profile name given didn't exist locally. | Asked instead of guessing, and used the existing demo-workspace profile (see D-003). Confirmed `capm_research_copilot_catalog.research` exists and is empty. |
| 2026-12-15 | First commit pushed by the builder: context file, pointer file, .gitignore and the logs. | The AI tool's commit would have added a co-author trailer naming an internal tool. | The builder commits and pushes; the AI stages the changes (D-004). Checked the author, the file list and the commit message on the remote. |
| 2026-12-15 | Drafted USE_CASE.md for framing A (D-005). | — | Personas, numbers, names and planted data issues are left PROPOSED or OPEN for the builder to decide. |
| 2026-12-15 | Updated the USE_CASE.md personas (D-006): dropped the supervisor/compliance reviewer. | — | Removed the persona row, kept the approval record in the use case text, and renumbered the open decisions. |
| 2026-12-15 | Recorded D-007: no "add a new sector" scene. | — | Moved the scene to out-of-scope in USE_CASE.md and renumbered the open decisions. |
| 2026-12-15 | Checked 28 fictional names against US exchange symbol lists and with one web search each (D-008). Added tools/name_check.py and evidence/name_check.md. | The SEC company list blocked the automated download. One web-search tool returned an endpoint-not-found error. 12 of 28 names clashed with real businesses. | Used the exchange symbol files, which also list company names, and the built-in web search. Generated replacement names until 16 passed. |
| 2026-12-15 | Recorded D-009: 15 issuers in 3 sectors of 5. | — | Updated the scope in USE_CASE.md. |
| 2026-12-15 | Recorded D-010: the final firm and issuer names. | — | Added the list to USE_CASE.md (section 3b) and evidence/name_check.md, and removed it from the open decisions. |
| 2026-12-15 | Recorded D-011: plant 3 story signals and 3 kinds of data-quality problems. | — | The exact issuers and numbers are proposed next, for approval before any data is generated. |
| 2026-12-15 | Wrote src/data/SPEC.md (D-012) with the exact signals, data problems and acceptance checks. | The AI said the planted ticker ZXQV had been checked before actually running the check. | Ran tools/name_check.py on ZXQV (clean) and added the output to evidence/name_check.md before writing the spec. Lesson: run a check before saying it passed. |
| 2026-12-15 | Started BUILD_PLAN.md with the journey and 9 open build decisions (B1–B9). | — | The builder decides each one in turn. |
| 2026-12-15 | Recorded B1 / D-013: five raw datasets (issuers, financials, consensus, transcripts, news) in CSV, JSON and text. | — | Consensus kept separate from actuals, so the pipeline shows the join that produces the surprise numbers. |
