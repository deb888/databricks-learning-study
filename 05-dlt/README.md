# 05 — Delta Live Tables (DLT)

DLT is the declarative way to build pipelines: you say *what* the tables
should be, and Databricks runs the pipeline, tracks dependencies, and enforces
data-quality rules.

## Concepts

- **Pipeline**: a set of `@dlt.table` / `@dlt.view` definitions. DLT figures
  out the order from the dependency graph — no manual orchestration.
- **Expectations**: data-quality rules on a table.
  - `expect_or_drop` — drop rows that fail the rule.
  - `expect_or_fail` — fail the whole pipeline update if any row fails.
  - `expect` — keep the row, but record the failure in the event log.
- **Streaming tables**: `dlt.read_stream(...)` reads incrementally — the
  pipeline only processes new data on each run.
- **CDC with APPLY CHANGES INTO**: `APPLY CHANGES INTO target FROM STREAM source
  KEYS (order_id) APPLY AS DELETE WHEN ... SEQUENCE BY ...` — the standard
  way to apply upserts/deletes from a change feed to a target table.
- **Pipeline modes**: *Triggered* (run on a schedule / manually) vs
  *Continuous* (always running — the DLT equivalent of a perpetual job).
- **Settings**: target schema, cluster policy, edition (Core / Pro / Advanced),
  and `channel` (CURRENT / PREVIEW).

## Files

| File | What it does |
|------|--------------|
| `pipeline_python.py` | Full DLT pipeline in Python: bronze → silver → gold + CDC |
| `pipeline_sql.sql` | Same pipeline in DLT SQL |

## How to run

1. Workflows → Delta Live Tables → Create Pipeline.
2. Add `pipeline_python.py` (or `pipeline_sql.sql`) as the source.
3. Set Target schema to your catalog/schema, choose Triggered mode first.
4. Click Start. Watch the pipeline graph; open the Event Log to see
   expectation results.
