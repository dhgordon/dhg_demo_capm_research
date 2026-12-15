# Evidence — Bundle skeleton deploy (D-018)

- **Date:** 2026-12-15
- **Target:** `dev`. The workspace host and user path are redacted (`<user>`). The profile is passed with `--profile` and is not stored in the repo.

## databricks bundle validate --strict -t dev
```
Name: capm-research-copilot
Target: dev
Workspace:
  User: <user>
  Path: /Workspace/Users/<user>/.bundle/capm-research-copilot/dev

Validation OK!
```

## databricks bundle deploy -t dev (second run, idempotency check)
```
Uploading bundle files to /Workspace/Users/<user>/.bundle/capm-research-copilot/dev/files...
Files: 1 uploaded, 0 deleted
Resources: 0 created, 0 changed, 0 deleted, 1 unchanged
```

## Volume check (read-only API call)
```
{
 "full_name": "capm_research_copilot_catalog.research.raw_landing",
 "volume_type": "MANAGED",
 "comment": "Raw synthetic files (issuers, financials, consensus, transcripts, news). Synthetic data only."
}
```
