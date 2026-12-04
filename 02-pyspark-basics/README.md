# 02 — PySpark basics

The DataFrame API is the workhorse of Databricks. Everything in later folders
(Delta, ETL, streaming) uses these same calls.

## Concepts

- **DataFrame**: a distributed table. Transformations are *lazy* — nothing runs
  until an *action* (`show`, `count`, `write`) triggers it.
- **Transformations vs actions**: `select`, `filter`, `withColumn`, `groupBy`
  build a plan; `show`, `collect`, `count`, `write` execute it.
- **Joins**: inner, left, right, full, cross, semi, anti. `broadcast()` sends a
  small table to every worker — use it for dimension tables like `customers`.
- **Window functions**: `row_number`, `rank`, `lag`, running sums — computed
  over a `Window.partitionBy(...).orderBy(...)` without collapsing rows.
- **UDFs**: a Python function applied per row. Simple, but slow — prefer
  built-in functions; use a Pandas UDF (`pandas_udf`) when you must run
  Python at scale.

## Files

| File | What it does |
|------|--------------|
| `01_dataframes.py` | Read CSV/JSON, select/filter/withColumn, aggregations |
| `02_transformations_joins.py` | Joins (incl. broadcast), window functions, UDFs |

## How to run

Attach a cluster, set `BASE_PATH` at the top of each notebook, Run All.
