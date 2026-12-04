# Databricks notebook source
# MAGIC %md
# MAGIC # 04 — Bronze: Auto Loader ingest (raw, as-arrived)
# MAGIC
# MAGIC Auto Loader watches the landing folder and appends new files to the
# MAGIC bronze Delta table. Run it once to load `data/`; run it again after
# MAGIC dropping a new file in — only the new file is processed.

# COMMAND ----------

CATALOG = "main"
SCHEMA = "default"
LANDING_PATH = "/Volumes/main/default/landing"
CHECKPOINT = "/Volumes/main/default/checkpoints/bronze_orders"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Stream the landing folder into bronze

# COMMAND ----------

(
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("header", "true")
    .option("cloudFiles.schemaLocation", f"{CHECKPOINT}/schema")
    .load(LANDING_PATH)
    .writeStream
    .format("delta")
    .option("checkpointLocation", CHECKPOINT)
    .trigger(availableNow=True)   # process everything present, then stop
    .toTable(f"{CATALOG}.{SCHEMA}.bronze_orders")
)

print("Bronze rows:", spark.table(f"{CATALOG}.{SCHEMA}.bronze_orders").count())
