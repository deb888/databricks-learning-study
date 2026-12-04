# Databricks notebook source
# MAGIC %md
# MAGIC # 05 — Delta Live Tables pipeline (Python)
# MAGIC
# MAGIC Bronze (Auto Loader) → Silver (cleaned, quality-checked) → Gold (aggregates),
# MAGIC plus a CDC flow with APPLY CHANGES INTO.
# MAGIC
# MAGIC This file is a DLT pipeline definition, not a normal notebook:
# MAGIC add it as the source of a DLT pipeline (see README).

# COMMAND ----------

import dlt
from pyspark.sql import functions as F

LANDING_PATH = "/Volumes/main/default/landing"

# COMMAND ----------

# MAGIC %md
# MAGIC ## Bronze — raw orders, streamed in with Auto Loader

# COMMAND ----------

@dlt.table(comment="Raw orders as they arrived (bronze)")
def bronze_orders():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "csv")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("header", "true")
        .load(LANDING_PATH)
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Silver — cleaned, with data-quality expectations

# COMMAND ----------

@dlt.table(comment="Cleaned orders (silver)")
@dlt.expect_or_drop("valid_quantity", "quantity > 0")
@dlt.expect_or_drop("valid_price", "unit_price >= 0")
@dlt.expect_or_fail("known_status", "status IN ('completed', 'refunded', 'cancelled')")
def silver_orders():
    return (
        dlt.read_stream("bronze_orders")
        .withColumn("status", F.lower(F.trim("status")))
        .withColumn("amount", F.round(F.col("quantity") * F.col("unit_price"), 2))
        .withColumn("order_date", F.to_date("order_date"))
        .dropDuplicates(["order_id"])
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## Gold — revenue by country

# COMMAND ----------

@dlt.table(comment="Revenue by country (gold)")
def gold_revenue_by_country():
    customers = spark.read.option("header", True).option("inferSchema", True).csv(f"{LANDING_PATH}/customers.csv")
    return (
        dlt.read("silver_orders")
        .join(F.broadcast(customers), "customer_id", "left")
        .groupBy("country")
        .agg(
            F.count("*").alias("orders"),
            F.round(F.sum("amount"), 2).alias("revenue"),
        )
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## CDC — apply change feed into silver with APPLY CHANGES INTO
# MAGIC
# MAGIC The DLT Python API for CDC is `dlt.apply_changes`. The source is a
# MAGIC streaming table of change events (order_id, operation, ...). The SQL
# MAGIC version of the same flow is in `pipeline_sql.sql`.

# COMMAND ----------

# Change events arrive as JSON files in landing/cdc/ with columns:
# order_id, customer_id, product_id, quantity, unit_price, order_date,
# status, operation (INSERT/UPDATE/DELETE), seq (monotonic sequence number)
dlt.create_streaming_table(name="silver_orders_cdc")

dlt.apply_changes(
    target="silver_orders_cdc",
    source="bronze_orders_cdc",
    keys=["order_id"],
    sequence_by="seq",
    apply_as_deletes=F.expr("operation = 'DELETE'"),
    except_column_list=["operation", "seq"],
)


@dlt.table(comment="Raw CDC change events (bronze)")
def bronze_orders_cdc():
    return (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        .load(f"{LANDING_PATH}/cdc")
    )
