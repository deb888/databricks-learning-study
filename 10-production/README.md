# 10 — Production: bundle + CI/CD + tests

Everything from folders 01–09, tied together the way a real team ships it.

## Concepts

- **Asset Bundle** (`databricks.yml`): one file defines jobs, pipelines,
  variables, and targets. `dev` deploys to a dev workspace/schema,
  `prod` to prod. Nothing is clicked in the UI.
- **CI/CD** (`.github/workflows/deploy.yml`): on every push to `main`,
  GitHub Actions runs the unit tests, validates the bundle, deploys to dev,
  and — only after that succeeds — deploys to prod.
- **Per-environment config** (`config/dev.yml`, `config/prod.yml`): catalog,
  schema, and paths per target. Code reads config; it never hardcodes an
  environment.
- **Unit tests** (`tests/test_transforms.py`): the pure-Python functions in
  `04-etl-medallion/transforms.py` are tested with pytest — no Spark needed,
  so they run in CI in seconds.

## How to run

1. Install the Databricks CLI and authenticate (`databricks auth login`).
2. `databricks bundle validate` — checks the bundle without deploying.
3. `databricks bundle deploy -t dev` — deploys the job + DLT pipeline to dev.
4. `databricks bundle run -t dev etl_daily_medallion` — run the job once.
5. Push to GitHub: the workflow in `.github/workflows/deploy.yml` does
   steps 2–3 for dev, then prod. Set the `DATABRICKS_HOST` /
   `DATABRICKS_TOKEN` secrets in the repo first (one pair per environment,
   or use a service principal).

## Files

| File | What it does |
|------|--------------|
| `databricks.yml` | Full bundle: ETL job + DLT pipeline, dev/prod targets |
| `config/dev.yml` | Dev environment config |
| `config/prod.yml` | Prod environment config |
| `tests/test_transforms.py` | pytest tests for `transforms.py` |
| `.github/workflows/deploy.yml` | CI/CD: test → validate → deploy dev → deploy prod |
