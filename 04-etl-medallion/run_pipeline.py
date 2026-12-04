# Databricks notebook source
# MAGIC %md
# MAGIC # 04 — Run the whole pipeline: bronze → silver → gold
# MAGIC
# MAGIC Uses `%run` to execute the three layer notebooks in order.
# MAGIC In production this becomes three tasks of one Job (see 06-workflows-jobs).

# COMMAND ----------

# MAGIC %md
# MAGIC ## Parameters (override from a Job with widgets or task parameters)
# MAGIC - `catalog`: Unity Catalog catalog, default `main`
# MAGIC - `schema`: schema, default `default`

# COMMAND ----------

dbutils.widgets.text("catalog", "main")
dbutils.widgets.text("schema", "default")

# COMMAND ----------

# MAGIC %run ./bronze_ingest

# COMMAND ----------

# MAGIC %run ./silver_clean

# COMMAND ----------

# MAGIC %run ./gold_aggregate

# COMMAND ----------

print("Pipeline finished: bronze -> silver -> gold")
