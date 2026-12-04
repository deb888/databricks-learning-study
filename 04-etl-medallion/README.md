# 04 — ETL: Bronze → Silver → Gold (Medallion)

The standard Databricks pipeline shape. One notebook per layer, run in order.

## Concepts

- **Bronze**: raw data, exactly as it arrived. Auto Loader (`cloudFiles`)
  streams new files in and appends them. Never edit bronze — it is your
  audit trail.
- **Silver**: cleaned and deduplicated. Bad rows dropped or quarantined,
  types fixed, one row per business key. This is the layer analysts trust.
- **Gold**: business aggregates (revenue by country, by day) ready for BI.
  Small, fast, and rebuilt from silver whenever needed.
- **Auto Loader**: `spark.readStream.format("cloudFiles")` with
  `cloudFiles.format` = the file type. It tracks which files it has seen, so
  re-running only picks up new files. `checkpointLocation` is required.
- **availableNow**: `trigger(availableNow=True)` processes all files present
  and stops — perfect for a scheduled batch job.

## Files

| File | What it does |
|------|--------------|
| `transforms.py` | Pure-Python row functions (also unit-tested in `10-production/tests`) |
| `bronze_ingest.py` | Auto Loader: CSV → bronze Delta table |
| `silver_clean.py` | Clean, dedupe, validate → silver Delta table |
| `gold_aggregate.py` | Revenue by country / by day → gold Delta tables |
| `run_pipeline.py` | Runs bronze → silver → gold in order, with parameters |

## How to run

1. Set `CATALOG`, `SCHEMA`, `LANDING_PATH` at the top of each notebook.
2. Run `bronze_ingest.py` once (it processes the files in `data/`), then
   `silver_clean.py`, then `gold_aggregate.py` — or run `run_pipeline.py`
   to do all three.
3. In production these three become three tasks of one Job (see `06-workflows-jobs`).
