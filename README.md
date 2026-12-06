# Databricks Learning — Simplest to Advanced, Production-Ready

A complete, hands-on Databricks study repo. Every example is a real, runnable
notebook or config — no invented APIs. Work through the folders in order:
each one builds on the previous one, and the last one ties everything into a
production setup (Asset Bundle + CI/CD + tests).

## Prerequisites

- A Databricks workspace. The free **Community Edition** (community.cloud.databricks.com)
  is enough for folders 01–05 and 07. Folders 06, 09, 10 use Jobs / Asset Bundles,
  which need a trial or paid workspace (Community Edition has no Jobs).
- No live workspace is needed just to read the code — every file is commented
  so you can follow along without running it.
- To run locally: Python 3.10+ for the unit tests only (`pip install pytest pyyaml`).
  PySpark itself is **not** needed locally; it runs on the Databricks cluster.
- Hosting on AWS? See [docs/aws-hosting.md](docs/aws-hosting.md) — what the
  control plane / data plane split means, step-by-step workspace setup,
  networking, serverless vs classic clusters, cost and security.

## How to use it

1. Import the whole repo into Databricks as a Git folder
   (Workspace → Git folders → Add Git folder → your repo URL), or upload
   individual notebooks.
2. Upload `data/` to a Unity Catalog volume, e.g. `/Volumes/main/default/landing/`,
   or to DBFS `/FileStore/learning/` on Community Edition.
3. Start at `01-foundations` and work down. Each folder has its own README
   with the concept, the files, and how to run them.
4. In every notebook, change the `BASE_PATH` / catalog name at the top to
   match your workspace.

## Study map

| # | Folder | What you learn |
|---|--------|----------------|
| 1 | `01-foundations` | Workspace, clusters, notebooks, Unity Catalog volumes vs DBFS, Spark SQL basics |
| 2 | `02-pyspark-basics` | DataFrames, transformations, joins, aggregations, window functions, UDFs |
| 3 | `03-delta-lake` | Delta tables, time travel, OPTIMIZE / ZORDER, VACUUM, schema enforcement & evolution, MERGE INTO |
| 4 | `04-etl-medallion` | Bronze → Silver → Gold ETL with Auto Loader, data cleaning, gold aggregates |
| 5 | `05-dlt` | Delta Live Tables (Python + SQL), expectations / data quality, CDC with APPLY CHANGES INTO |
| 6 | `06-workflows-jobs` | Jobs API, Asset Bundles (dev/prod), schedules, dependencies, retries, alerts, **continuous (perpetual) jobs** |
| 7 | `07-streaming` | Structured Streaming, Auto Loader streaming, foreachBatch, streaming into Delta |
| 8 | `08-unity-catalog` | Catalogs, schemas, grants, governance, lineage |
| 9 | `09-operations` | Job monitoring, alerts / webhooks, cluster policies, secrets, cost notes |
| 10 | `10-production` | End-to-end Asset Bundle + GitHub Actions CI/CD, pytest unit tests, per-environment config |

## Full topic list

- Spark SQL: `SELECT`, `WHERE`, `GROUP BY`, `JOIN`, `CREATE TABLE`, `DESCRIBE HISTORY`
- PySpark DataFrame API: `select`, `filter`, `withColumn`, `groupBy`, `agg`,
  `join` (inner/left/broadcast), window functions (`row_number`, `rank`,
  `lag`, running totals), UDFs and Pandas UDFs
- Delta Lake: ACID transactions, time travel (`VERSION AS OF`, `TIMESTAMP AS OF`),
  `OPTIMIZE`, `ZORDER BY`, `VACUUM`, schema enforcement, schema evolution
  (`mergeSchema`), `MERGE INTO` upserts, `DESCRIBE HISTORY`, `RESTORE`
- Medallion architecture: Bronze (raw, Auto Loader `cloudFiles`), Silver
  (cleaned, deduplicated), Gold (business aggregates)
- Auto Loader: `cloudFiles` format, `cloudFiles.inferColumnTypes`, schema
  hints, `checkpointLocation`, `trigger(availableNow=True)`
- Delta Live Tables: `@dlt.table`, `@dlt.view`, `@dlt.expect_or_drop`,
  `@dlt.expect_or_fail`, `@dlt.expect`, DLT in SQL, CDC with
  `APPLY CHANGES INTO ... FROM STREAM`
- Databricks Workflows / Jobs: Jobs API 2.1 (`POST /api/2.1/jobs/create`),
  task dependencies (`depends_on`), retries (`max_retries`), timeouts,
  notifications, `schedule` (cron), **continuous trigger (perpetual run)**,
  `trigger: { "pause_status": "UNPAUSED" }`
- Databricks Asset Bundles: `databricks.yml`, `targets` (dev / prod),
  variables, `resources.jobs`, `resources.pipelines`, `sync`, `artifacts`
- Structured Streaming: `readStream`, `writeStream`, watermarks,
  `foreachBatch`, output modes (append / update / complete), streaming sinks
- Unity Catalog: catalogs, schemas, volumes, `GRANT` / `REVOKE`, data
  governance, lineage, `INFORMATION_SCHEMA`
- Operations: job run monitoring via Jobs API, alert webhooks, cluster
  policies, secret scopes (`dbutils.secrets`), cost control (autoscaling,
  single-node clusters for learning, auto-termination)
- Production: GitHub Actions CI/CD (`databricks bundle validate` / `deploy`),
  environment config (`config/dev.yml`, `config/prod.yml`), pytest unit tests
  for transform functions

## Repo layout

```
databricks-learning-study/
├── README.md
├── data/                     # small sample data (orders, customers, products)
├── 01-foundations/
├── 02-pyspark-basics/
├── 03-delta-lake/
├── 04-etl-medallion/
├── 05-dlt/
├── 06-workflows-jobs/
├── 07-streaming/
├── 08-unity-catalog/
├── 09-operations/
└── 10-production/
```

## Notes on API versions

- Jobs API examples use **2.1** (`/api/2.1/jobs/...`), the stable, documented
  version for job CRUD. Continuous jobs use the `continuous` field on the job.
- Asset Bundles use the current `databricks.yml` schema (`bundle:` top level,
  `targets:`, `resources:`). If the CLI warns about a newer schema, run
  `databricks bundle validate` and follow its message — the structure here
  matches the documented schema.
- DLT examples use the `dlt` Python module and the `APPLY CHANGES INTO`
  SQL syntax, both current as of 2026.
