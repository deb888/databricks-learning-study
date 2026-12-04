-- 05 — Delta Live Tables pipeline (SQL)
-- Same pipeline as pipeline_python.py, in DLT SQL.
-- Add this file as the source of a DLT pipeline (see README).

-- Bronze: raw orders via Auto Loader
CREATE OR REFRESH STREAMING TABLE bronze_orders
COMMENT 'Raw orders as they arrived (bronze)'
AS SELECT * FROM cloud_files(
  '/Volumes/main/default/landing', 'csv',
  map('header', 'true', 'cloudFiles.inferColumnTypes', 'true')
);

-- Silver: cleaned, with data-quality expectations
CREATE OR REFRESH STREAMING TABLE silver_orders (
  CONSTRAINT valid_quantity EXPECT (quantity > 0) ON VIOLATION DROP ROW,
  CONSTRAINT valid_price EXPECT (unit_price >= 0) ON VIOLATION DROP ROW,
  CONSTRAINT known_status EXPECT (status IN ('completed', 'refunded', 'cancelled')) ON VIOLATION FAIL UPDATE
)
COMMENT 'Cleaned orders (silver)'
AS SELECT
  order_id, customer_id, product_id, quantity, unit_price,
  LOWER(TRIM(status)) AS status,
  ROUND(quantity * unit_price, 2) AS amount,
  TO_DATE(order_date) AS order_date
FROM STREAM bronze_orders;

-- Gold: revenue by country
-- read_files() reads the small customers CSV as a table in the query.
CREATE OR REFRESH MATERIALIZED VIEW gold_revenue_by_country
COMMENT 'Revenue by country (gold)'
AS SELECT
  c.country,
  COUNT(*) AS orders,
  ROUND(SUM(s.amount), 2) AS revenue
FROM silver_orders s
LEFT JOIN read_files(
  '/Volumes/main/default/landing/customers.csv',
  format => 'csv', header => true, inferSchema => true
) c ON s.customer_id = c.customer_id
GROUP BY c.country;

-- CDC: apply change events into the target table
CREATE OR REFRESH STREAMING TABLE bronze_orders_cdc
COMMENT 'Raw CDC change events (bronze)'
AS SELECT * FROM cloud_files(
  '/Volumes/main/default/landing/cdc', 'json',
  map('cloudFiles.inferColumnTypes', 'true')
);

APPLY CHANGES INTO silver_orders_cdc
FROM STREAM bronze_orders_cdc
KEYS (order_id)
APPLY AS DELETE WHEN operation = 'DELETE'
SEQUENCE BY seq
COLUMNS * EXCEPT (operation, seq);
