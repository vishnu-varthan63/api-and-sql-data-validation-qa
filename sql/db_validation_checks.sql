-- SQL Database Integrity Validation Queries (QA Audit Suite)
-- 1. Detect duplicate order_ids in staging
SELECT order_id, COUNT(*) AS occurrences
FROM stg_orders_raw
GROUP BY order_id
HAVING COUNT(*) > 1;

-- 2. Verify zero null customer_ids and invalid quantities in clean fact_orders
SELECT
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS null_customers,
    SUM(CASE WHEN quantity <= 0 THEN 1 ELSE 0 END) AS invalid_qty
FROM fact_orders;

-- 3. Referential integrity check (Orphan Foreign Keys)
SELECT COUNT(*) AS orphan_customer_fks
FROM fact_orders f
LEFT JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE c.customer_id IS NULL;
