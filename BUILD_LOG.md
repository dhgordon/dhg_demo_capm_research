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
