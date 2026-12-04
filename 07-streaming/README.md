# 07 — Structured Streaming

Batch reads the data once; streaming reads it forever, in small batches.
Auto Loader (folder 04) is already a streaming source — here you go deeper.

## Concepts

- **readStream / writeStream**: the streaming equivalents of read/write.
  Nothing runs until you call `.start()` (and `awaitTermination()`).
- **Output modes**: `append` (only new rows), `update` (changed rows),
  `complete` (whole result table, aggregations only).
- **Watermark**: `withWatermark("event_time", "10 minutes")` — how late data
  can be before it is dropped from stateful aggregations.
- **Checkpoint**: `checkpointLocation` is mandatory for fault tolerance; it
  records offsets so a restart resumes where it stopped.
- **foreachBatch**: run arbitrary batch code (e.g. a MERGE INTO upsert) on
  each micro-batch — the escape hatch when a plain sink can't do what you need.
- **Trigger**: `trigger(processingTime="1 minute")` for micro-batches,
  `trigger(availableNow=True)` for "process everything and stop" (used by
  the continuous job in folder 06).

## Files

| File | What it does |
|------|--------------|
| `01_autoloader_stream.py` | Auto Loader stream → Delta, running continuously |
| `02_foreachbatch.py` | Stream → MERGE INTO upsert per micro-batch |

## How to run

Start the stream, drop a new file (e.g. `data/orders_new.csv`) into the
landing folder, and watch rows appear in the Delta table. Stop with
`query.stop()` or by detaching the notebook.
