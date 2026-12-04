# 03 — Delta Lake

Delta Lake is the storage layer under almost everything in Databricks: ACID
transactions on top of Parquet, plus time travel.

## Concepts

- **Delta table**: a Parquet directory + a transaction log (`_delta_log`).
  Every write is a versioned, atomic commit.
- **Time travel**: read any past version with `VERSION AS OF n` or
  `TIMESTAMP AS OF '...'`. `DESCRIBE HISTORY` lists the versions.
- **Schema enforcement**: writes that don't match the table schema fail.
  **Schema evolution** (`mergeSchema`) lets you add columns deliberately.
- **OPTIMIZE + ZORDER**: compacts small files and co-locates rows by a column
  so queries skip files. Run it on a schedule, not after every write.
- **VACUUM**: deletes files older than the retention period (default 7 days).
  Never set retention below 7 days on a table you time-travel on.
- **MERGE INTO**: upsert — update matching rows, insert new ones. The standard
  way to apply change data (CDC) to a Delta table.
- **RESTORE**: roll a table back to an earlier version.

## Files

| File | What it does |
|------|--------------|
| `01_delta_tables.py` | Write/read Delta, history, time travel, restore |
| `02_optimize_merge.sql` | OPTIMIZE/ZORDER, VACUUM, schema evolution, MERGE INTO |

## How to run

Set `CATALOG` / `SCHEMA` at the top of each file. On Community Edition use
the default `hive_metastore` / `default` schema, or plain paths.
