# Databricks notebook source
# MAGIC %md
# MAGIC # 04 — Silver: clean, dedupe, validate
# MAGIC
# MAGIC Reads bronze, drops invalid rows, normalises status, dedupes on
# MAGIC `order_id` (keep the latest), and writes the trusted silver table.

# COMMAND ----------

CATALOG = "main"
SCHEMA = "default"

from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import StringType, DoubleType, BooleanType

# Pure functions from transforms.py in this same folder (importable because
# the repo is attached as a Git folder / workspace files directory).
import sys
sys.path.append(".")
from transforms import normalize_status, compute_amount, is_valid_order

status_udf = F.udf(normalize_status, StringType())
amount_udf = F.udf(compute_amount, DoubleType())
valid_udf = F.udf(is_valid_order, BooleanType())

# COMMAND ----------

bronze = spark.table(f"{CATALOG}.{SCHEMA}.bronze_orders")

silver = (
    bronze
    .withColumn("status", status_udf(F.col("status")))
    .withColumn("amount", amount_udf(F.col("quantity"), F.col("unit_price")))
    .filter(valid_udf(F.col("quantity"), F.col("unit_price"), F.col("status")))
    .withColumn("order_date", F.to_date("order_date"))
)

# Dedupe: one row per order_id, keep the most recent ingestion
w = Window.partitionBy("order_id").orderBy(F.col("order_date").desc())
silver = silver.withColumn("_rn", F.row_number().over(w)).filter(F.col("_rn") == 1).drop("_rn")

silver.write.format("delta").mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.silver_orders")
print("Silver rows:", spark.table(f"{CATALOG}.{SCHEMA}.silver_orders").count())
