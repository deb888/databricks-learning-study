# Databricks notebook source
# MAGIC %md
# MAGIC # 04 — Gold: business aggregates for BI
# MAGIC
# MAGIC Small, fast tables rebuilt from silver: revenue by country and by day.
# MAGIC Gold tables are the ones dashboards read.

# COMMAND ----------

CATALOG = "main"
SCHEMA = "default"

from pyspark.sql import functions as F

silver = spark.table(f"{CATALOG}.{SCHEMA}.silver_orders")
customers = spark.read.option("header", True).option("inferSchema", True).csv(
    "/Volumes/main/default/landing/customers.csv"
)

# COMMAND ----------

# MAGIC %md
# MAGIC ## Revenue by country

# COMMAND ----------

gold_country = (
    silver.join(F.broadcast(customers), "customer_id", "left")
    .groupBy("country")
    .agg(
        F.count("*").alias("orders"),
        F.round(F.sum("amount"), 2).alias("revenue"),
        F.round(F.avg("amount"), 2).alias("avg_order_value"),
    )
    .orderBy(F.col("revenue").desc())
)
gold_country.write.format("delta").mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.gold_revenue_by_country")
gold_country.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Revenue by day

# COMMAND ----------

gold_daily = (
    silver.groupBy("order_date")
    .agg(
        F.count("*").alias("orders"),
        F.round(F.sum("amount"), 2).alias("revenue"),
    )
    .orderBy("order_date")
)
gold_daily.write.format("delta").mode("overwrite").saveAsTable(f"{CATALOG}.{SCHEMA}.gold_revenue_daily")
gold_daily.show()
