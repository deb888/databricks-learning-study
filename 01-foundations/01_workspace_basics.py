# Databricks notebook source
# MAGIC %md
# MAGIC # 01 — Workspace basics
# MAGIC
# MAGIC Check the environment, list files, and read the sample data.
# MAGIC Change `BASE_PATH` to where you uploaded `data/`.

# COMMAND ----------

# Unity Catalog volume path (trial / paid workspace):
BASE_PATH = "/Volumes/main/default/landing"
# Community Edition (no Unity Catalog) — use this instead:
# BASE_PATH = "/FileStore/learning"

print("Spark version:", spark.version)
print("User:", spark.sql("SELECT current_user()").collect()[0][0])

# COMMAND ----------

# MAGIC %md
# MAGIC ## List files
# MAGIC `dbutils.fs.ls` works on both volumes and DBFS paths.

# COMMAND ----------

for f in dbutils.fs.ls(BASE_PATH):
    print(f.name, f.size, "bytes")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Read the sample orders CSV

# COMMAND ----------

orders = spark.read.option("header", True).option("inferSchema", True).csv(f"{BASE_PATH}/orders.csv")
orders.printSchema()
orders.show(5)
print("Rows:", orders.count())
