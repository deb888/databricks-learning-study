# 01 — Foundations

The absolute basics. Do this folder first, even if you have used Spark before —
it pins down the workspace layout every later folder assumes.

## Concepts

- **Workspace**: notebooks, folders, and Git folders live here. Import this whole
  repo as a Git folder so notebooks stay in sync with GitHub.
- **Cluster**: the compute that runs your code. For learning, use a **Single Node**
  cluster (no workers) — it is cheap and enough for the sample data. Set
  auto-termination to 30 minutes so you never leave it running.
- **Unity Catalog volumes vs DBFS**: volumes (`/Volumes/<catalog>/<schema>/<volume>/`)
  are the modern, governed place for files. DBFS (`/FileStore/`, `dbfs:/`) is the
  legacy path; Community Edition has no Unity Catalog, so use DBFS there.
- **Notebook**: a `.py` file in Databricks notebook format. Cells are separated
  by `# COMMAND ----------`. `%md` cells are Markdown, `%sql` cells are SQL.

## Files

| File | What it does |
|------|--------------|
| `01_workspace_basics.py` | Check Spark version, list files in a volume/DBFS, read a CSV |
| `02_spark_sql_basics.sql` | CREATE TABLE, SELECT, WHERE, GROUP BY, JOIN in Spark SQL |

## How to run

1. Create a Single Node cluster (Runtime 14+ / 15+, the default is fine).
2. Upload `data/` to a volume (`/Volumes/main/default/landing/`) or to
   `/FileStore/learning/` on Community Edition.
3. Open `01_workspace_basics.py`, set `BASE_PATH` at the top, attach the
   cluster, Run All.
4. Run `02_spark_sql_basics.sql` in a SQL cell or the SQL editor.
