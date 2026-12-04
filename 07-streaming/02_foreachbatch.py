# Databricks notebook source
# MAGIC %md
# MAGIC # 07 — foreachBatch: upsert each micro-batch with MERGE INTO
# MAGIC
# MAGIC A plain streaming sink can only append. `foreachBatch` lets you run
# MAGIC batch logic — here, a MERGE INTO upsert — on every micro-batch.

# COMMAND ----------

LANDING_PATH = "/Volumes/main/default/landing"
CHECKPOINT = "/Volumes/main/default/checkpoints/foreach_orders"
TABLE = "main.default.orders_upsert"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Create the target table once (empty, with the right schema)

# COMMAND ----------

spark.sql(f"""
CREATE TABLE IF NOT EXISTS {TABLE} (
  order_id STRING, customer_id STRING, product_id STRING,
  quantity INT, unit_price DOUBLE, order_date DATE, status STRING
) USING DELTA
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## The per-batch function

# COMMAND ----------

def upsert_batch(batch_df, batch_id):
    """Runs once per micro-batch. batch_df is a normal (batch) DataFrame."""
    print(f"Batch {batch_id}: {batch_df.count()} rows")
    batch_df.createOrReplaceTempView("batch_orders")
    batch_df.sparkSession.sql(f"""
        MERGE INTO {TABLE} AS target
        USING batch_orders AS source
        ON target.order_id = source.order_id
        WHEN MATCHED THEN UPDATE SET *
        WHEN NOT MATCHED THEN INSERT *
    """)


query = (
    spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("header", "true")
    .load(LANDING_PATH)
    .writeStream.foreachBatch(upsert_batch)
    .option("checkpointLocation", CHECKPOINT)
    .trigger(processingTime="30 seconds")
    .start()
)

print("foreachBatch query started:", query.id)
# query.stop()  # uncomment to stop
