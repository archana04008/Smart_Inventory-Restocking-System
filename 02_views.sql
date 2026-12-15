USE smart_inventory;
CREATE OR REPLACE VIEW v_live_stock AS
SELECT p.product_id, p.product_name, p.sku,
       s.store_id, s.store_name,
       COALESCE(SUM(b.quantity_remaining), 0) AS current_stock,
       p.reorder_level, p.safety_stock
FROM products p
CROSS JOIN stores s
LEFT JOIN batches b ON b.product_id = p.product_id
                   AND b.store_id = s.store_id
                   AND b.status = 'ACTIVE'
WHERE p.is_active AND s.is_active
GROUP BY p.product_id, p.product_name, p.sku,
         s.store_id, s.store_name, p.reorder_level, p.safety_stock;

CREATE OR REPLACE VIEW v_sales_velocity AS
SELECT product_id, store_id,
       SUM(quantity) AS units_30d,
       ROUND(SUM(quantity) / 30.0, 2) AS avg_daily,
       SUM(quantity * unit_price * (1 - discount_pct/100)) AS revenue_30d
FROM transactions
WHERE txn_type = 'SALE'
  AND txn_date >= DATE_SUB(CURRENT_DATE, INTERVAL 30 DAY)
GROUP BY product_id, store_id;

CREATE OR REPLACE VIEW v_expiry_risk AS
SELECT b.batch_id, p.product_name, s.store_name, b.batch_code,
       b.quantity_remaining, b.expiry_date,
       DATEDIFF(b.expiry_date, CURRENT_DATE) AS days_to_expiry
FROM batches b
JOIN products p ON p.product_id = b.product_id
JOIN stores s ON s.store_id = b.store_id
WHERE b.status = 'ACTIVE'
  AND b.expiry_date IS NOT NULL
  AND b.expiry_date <= DATE_ADD(CURRENT_DATE, INTERVAL 10 DAY)
ORDER BY b.expiry_date;
