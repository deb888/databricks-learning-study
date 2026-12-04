-- 02 — Spark SQL basics
-- Run in a notebook %sql cell or the SQL editor.
-- Assumes the sample data is at /Volumes/main/default/landing (or /FileStore/learning).

-- Create a table from the CSV (temporary view first, so nothing is persisted yet)
CREATE OR REPLACE TEMP VIEW orders AS
SELECT * FROM csv.`/Volumes/main/default/landing/orders.csv`
-- Community Edition: use csv.`/FileStore/learning/orders.csv` instead
USING csv OPTIONS (header 'true', inferSchema 'true');

-- How many orders, and total revenue?
SELECT COUNT(*) AS order_count, SUM(quantity * unit_price) AS total_revenue
FROM orders;

-- Revenue by status
SELECT status, COUNT(*) AS n, ROUND(SUM(quantity * unit_price), 2) AS revenue
FROM orders
GROUP BY status
ORDER BY revenue DESC;

-- Join with customers (same pattern as the CSV above)
CREATE OR REPLACE TEMP VIEW customers AS
SELECT * FROM csv.`/Volumes/main/default/landing/customers.csv`
USING csv OPTIONS (header 'true', inferSchema 'true');

SELECT c.country, COUNT(*) AS orders, ROUND(SUM(o.quantity * o.unit_price), 2) AS revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
GROUP BY c.country
ORDER BY revenue DESC;

-- Top 3 orders by amount
SELECT order_id, customer_id, quantity * unit_price AS amount
FROM orders
ORDER BY amount DESC
LIMIT 3;
