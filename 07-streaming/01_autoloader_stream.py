# Databricks notebook source
# MAGIC %md
# MAGIC # 07 — Auto Loader stream into Delta (runs continuously)
# MAGIC
# MAGIC Unlike folder 04 (which uses `availableNow` and stops), this stream
# MAGIC keeps running: drop a new file into the landing folder and it appears
# MAGIC in the Delta table within seconds.

# COMMAND ----------

LANDING_PATH = "/Volumes/main/default/landing"
CHECKPOINT = "/Volumes/main/default/checkpoints/stream_orders"
TABLE = "main.default.stream_orders"

# COMMAND ----------

query = (
    spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("header", "true")
    .option("cloudFiles.schemaLocation", f"{CHECKPOINT}/schema")
    .load(LANDING_PATH)
    .writeStream.format("delta")
    .option("checkpointLocation", CHECKPOINT)
    .trigger(processingTime="30 seconds")
    .toTable(TABLE)
)

print("Streaming query started:", query.id)
print("Status:", query.status)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Check progress, then stop
# MAGIC
# MAGIC Run the cell below when you are done. While it runs, copy
# MAGIC `data/orders_new.csv` into the landing folder and re-count the table.

# COMMAND ----------

print("Rows in table:", spark.table(TABLE).count())
# query.stop()   # uncomment to stop the stream
