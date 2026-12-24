# Deployment

The canonical [complete deployment runbook](http://10.0.0.220/visualize/visualize-bk/src/branch/main/deployment.md)
covers both frontends, both APIs, worker, dataset, data ingestion, host setup and rollback.
In a sibling checkout, open `../visualize-bk/deployment.md`.

Tests run locally before pushing. Gitea checks the local validation record,
builds the images once, and deploys by digest. No CVE, SBOM or signing gate runs.

From this repository, after committing source changes:

```sh
bash ../visualize-bk/deployment/bin/prepare-release.sh dataset
git add .deployment/validation.json
git commit -m "Record successful local release validation"
git push origin HEAD
```

Use Bash, Python 3.11+, Node and local Docker/Compose (WSL 2 on Windows).
Keep the shared backend tooling checkout clean and publish its reviewed commit
before dependent releases. Changes after validation require another local run.
Result logs are in `.ci-artifacts/local-validation.log`.

## Load the sample data on dev

A merge only builds the sample data; it never changes dev. To replace everything on
dev with it, open **Actions > Dataset quality and dev release > Run workflow** on
`main` and type `RESET_visualize-dev`. This deletes the dev database and stored files
and cannot be undone. Encryption keys, secrets and server settings stay as they are.
