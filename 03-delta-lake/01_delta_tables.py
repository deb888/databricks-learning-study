# Databricks notebook source
# MAGIC %md
# MAGIC # 03 — Delta tables, history, time travel

# COMMAND ----------

BASE_PATH = "/Volumes/main/default/landing"
# BASE_PATH = "/FileStore/learning"   # Community Edition
TABLE = "main.default.orders_delta"   # Community Edition: "default.orders_delta"

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Write a Delta table (overwrite = fresh start for learning)

# COMMAND ----------

orders.write.format("delta").mode("overwrite").saveAsTable(TABLE)
print("Wrote", spark.table(TABLE).count(), "rows to", TABLE)

# COMMAND ----------

# MAGIC %md
# MAGIC ## History and time travel

# COMMAND ----------

spark.sql(f"DESCRIBE HISTORY {TABLE}").select("version", "operation", "operationParameters").show(truncate=False)

# Read version 0 — the table as first written
v0 = spark.read.format("delta").option("versionAsOf", 0).table(TABLE)
print("Version 0 rows:", v0.count())

# COMMAND ----------

# MAGIC %md
# MAGIC ## Append, then restore to the earlier version

# COMMAND ----------

new_rows = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders_new.csv")
new_rows.write.format("delta").mode("append").saveAsTable(TABLE)
print("After append:", spark.table(TABLE).count(), "rows")

spark.sql(f"RESTORE TABLE {TABLE} TO VERSION AS OF 0")
print("After restore:", spark.table(TABLE).count(), "rows")
