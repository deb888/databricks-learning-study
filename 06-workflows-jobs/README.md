# 06 — Workflows & Jobs

Jobs (Databricks Workflows) are how pipelines run on a schedule, in order,
with retries and alerts. This folder covers the Jobs API, Asset Bundles, and
the **continuous (perpetual) job** — a job that never stops.

## Concepts

- **Job**: a set of tasks with dependencies. Each task can be a notebook, a
  Python file, a SQL query, a DLT pipeline, or a dbt project.
- **Task dependencies**: `depends_on` — silver runs only after bronze succeeds.
- **Retries**: `max_retries` + `min_retry_interval_millis`. Use them for
  transient failures (e.g. a flaky source), not for broken code.
- **Schedule**: cron (`quartz_cron_expression`) + timezone. `pause_status`
  pauses the schedule without deleting the job.
- **Continuous job (perpetual run)**: set `continuous: { "pause_status": "UNPAUSED" }`
  on the job. Databricks restarts the job immediately whenever it finishes
  or fails — it runs forever until you pause or delete it. Use it for
  always-on ingest/processing. Note: a continuous job runs its tasks
  back-to-back; the tasks themselves should be streaming or
  `availableNow`-style batch steps (see `jobs/continuous_job.json`).
- **Notifications**: `email_notifications` / `webhook_notifications` on
  success, failure, or start.
- **Asset Bundles**: `databricks.yml` defines the whole project (jobs,
  pipelines, variables, targets). `databricks bundle deploy -t dev` deploys
  to dev, `-t prod` to prod. The bundle in `bundle/` is a small example;
  the full production bundle lives in `10-production/`.

## Files

| File | What it does |
|------|--------------|
| `jobs/etl_daily_job.json` | Jobs API 2.1 payload: daily bronze → silver → gold, retries, alerts |
| `jobs/continuous_job.json` | Jobs API 2.1 payload: **continuous (perpetual)** ingest job |
| `jobs/create_job.py` | Create a job with the Jobs API (REST, `requests`) |
| `bundle/databricks.yml` | Asset Bundle: the ETL job, dev + prod targets |

## How to run

- **API**: `curl -X POST $DATABRICKS_HOST/api/2.1/jobs/create -H "Authorization: Bearer $TOKEN" -d @jobs/etl_daily_job.json`
  (or run `jobs/create_job.py` with `DATABRICKS_HOST` / `DATABRICKS_TOKEN` set).
- **Bundle**: `cd bundle && databricks bundle validate && databricks bundle deploy -t dev`
- **UI**: Workflows → Jobs → Create Job → add the three notebooks from
  `04-etl-medallion` as tasks with dependencies bronze → silver → gold.
