# Databricks notebook source
# MAGIC %md
# MAGIC # 02 — Joins, window functions, UDFs

# COMMAND ----------

BASE_PATH = "/Volumes/main/default/landing"
# BASE_PATH = "/FileStore/learning"   # Community Edition

from pyspark.sql import functions as F
from pyspark.sql.window import Window
from pyspark.sql.types import StringType

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")
customers = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/customers.csv")
products = spark.read.json(f"{BASE_PATH}/products.json")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Joins — broadcast the small dimension table

# COMMAND ----------

enriched = (
    orders
    .join(F.broadcast(customers), "customer_id", "left")   # keep orders even with no customer match
    .join(products, "product_id", "inner")
    .withColumn("amount", F.col("quantity") * F.col("unit_price"))
    .select("order_id", "name", "country", "category", "order_date", "amount", "status")
)
enriched.show(5)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Window functions — rank orders per customer, running total

# COMMAND ----------

w_customer = Window.partitionBy("customer_id").orderBy(F.col("amount").desc())
w_running = Window.partitionBy("customer_id").orderBy("order_date").rowsBetween(Window.unboundedPreceding, Window.currentRow)

ranked = enriched.withColumn("rank_in_customer", F.row_number().over(w_customer)) \
                 .withColumn("running_total", F.sum("amount").over(w_running))
ranked.orderBy("customer_id", "order_date").show(10)

# COMMAND ----------

# MAGIC %md
# MAGIC ## UDF — prefer built-in functions; use a UDF only for logic SQL can't express

# COMMAND ----------

def amount_band(amount):
    if amount is None:
        return "unknown"
    if amount < 50:
        return "small"
    if amount < 150:
        return "medium"
    return "large"

band_udf = F.udf(amount_band, StringType())
ranked.withColumn("band", band_udf(F.col("amount"))).select("order_id", "amount", "band").show(5)
