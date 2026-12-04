# Databricks notebook source
# MAGIC %md
# MAGIC # 02 — DataFrames: read, transform, aggregate

# COMMAND ----------

BASE_PATH = "/Volumes/main/default/landing"
# BASE_PATH = "/FileStore/learning"   # Community Edition

from pyspark.sql import functions as F

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")
customers = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/customers.csv")
products = spark.read.json(f"{BASE_PATH}/products.json")

# COMMAND ----------

# MAGIC %md
# MAGIC ## select / filter / withColumn

# COMMAND ----------

# Add a computed column, keep only completed orders, pick columns
completed = (
    orders
    .withColumn("amount", F.col("quantity") * F.col("unit_price"))
    .filter(F.col("status") == "completed")
    .select("order_id", "customer_id", "order_date", "amount")
)
completed.show(5)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Aggregations

# COMMAND ----------

# Total revenue, average order value, order count — one pass
orders.withColumn("amount", F.col("quantity") * F.col("unit_price")).agg(
    F.count("*").alias("orders"),
    F.round(F.sum("amount"), 2).alias("total_revenue"),
    F.round(F.avg("amount"), 2).alias("avg_order_value"),
).show()

# Revenue per day
orders.withColumn("amount", F.col("quantity") * F.col("unit_price")).groupBy("order_date").agg(
    F.round(F.sum("amount"), 2).alias("daily_revenue")
).orderBy("order_date").show()
