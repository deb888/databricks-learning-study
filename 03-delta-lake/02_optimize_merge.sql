-- 03 — OPTIMIZE / ZORDER, VACUUM, schema evolution, MERGE INTO
-- Table: main.default.orders_delta (Community Edition: default.orders_delta)

-- Compact small files and co-locate rows by order_date for faster filtering
OPTIMIZE main.default.orders_delta ZORDER BY (order_date);

-- Delete data files no longer referenced, older than the default 7-day retention
-- (VACUUM needs the table to have history older than the retention period;
--  on a fresh learning table it is a no-op — that is expected.)
VACUUM main.default.orders_delta;

-- Schema evolution: add a column on write with mergeSchema
-- (Run from a notebook: read the CSV, add a column, write with mergeSchema.)
-- spark.read...withColumn("channel", lit("online"))
--      .write.format("delta").mode("append").option("mergeSchema", "true").saveAsTable("main.default.orders_delta");

-- MERGE INTO: upsert — update existing orders, insert new ones
MERGE INTO main.default.orders_delta AS target
USING (SELECT * FROM csv.`/Volumes/main/default/landing/orders_new.csv`
       USING csv OPTIONS (header 'true', inferSchema 'true')) AS source
ON target.order_id = source.order_id
WHEN MATCHED THEN UPDATE SET *
WHEN NOT MATCHED THEN INSERT *;

-- Check the result
SELECT COUNT(*) AS rows_after_merge FROM main.default.orders_delta;
DESCRIBE HISTORY main.default.orders_delta;
