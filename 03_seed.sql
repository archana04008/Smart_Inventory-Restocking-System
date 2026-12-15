USE smart_inventory;

-- 0. AUTO-CLEAR OLD DATA (So you can re-run safely)
SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE transactions;
TRUNCATE TABLE batches;
TRUNCATE TABLE products;
TRUNCATE TABLE categories;
TRUNCATE TABLE suppliers;
TRUNCATE TABLE stores;
SET FOREIGN_KEY_CHECKS = 1;

-- 1. STORES
INSERT INTO stores (store_name, city, is_active) VALUES
('Local Grocery', 'Mumbai', TRUE),
('Corner Store', 'Pune', TRUE),
('Neighborhood Market', 'Delhi', TRUE);

-- 2. CATEGORIES (IDs 1-7)
INSERT INTO categories (category_name, parent_id, tax_rate) VALUES
('Dairy', NULL, 5.0),
('Bakery', NULL, 5.0),
('Beverages', NULL, 12.0),
('Snacks', NULL, 12.0),
('Milk', 1, 5.0),
('Cheese', 1, 5.0),
('Bread', 2, 5.0);

-- 3. SUPPLIERS (IDs 1-4)
INSERT INTO suppliers (supplier_name, contact_email, phone, city, lead_time_days, rating, is_active) VALUES
('FreshFarms Ltd', 'orders@freshfarms.com', '+91 91234 56789', 'Nashik', 2, 4.5, TRUE),
('DairyDirect', 'supply@dairydirect.com', '+91 82345 67890', 'Surat', 1, 4.8, TRUE),
('SnackWorld', 'sales@snackworld.com', '+91 73456 78901', 'Indore', 3, 4.0, TRUE),
('BeverageHub', 'info@beveragehub.com', '+91 64567 89012', 'Kochi', 2, 4.2, TRUE);

-- 4. 30 PRODUCTS (Selling price > Unit cost for positive revenue & profit in ₹)
INSERT INTO products (sku, barcode, product_name, category_id, supplier_id, unit, unit_cost, selling_price, reorder_level, safety_stock, shelf_life_days) VALUES
('MILK-1L',  '8901001', 'Whole Milk 1L',       5, 2, 'pcs',  45.80,  58.00, 20, 10,  7),
('MILK-500', '8901002', 'Whole Milk 500ml',    5, 2, 'pcs',  30.50,  38.00, 15,  8,  7),
('CHZ-200',  '8901003', 'Cheddar Cheese 200g', 6, 2, 'pcs',  85.00, 110.00, 10,  5, 30),
('BRD-WW',   '8901004', 'Whole Wheat Bread',   7, 1, 'pcs',  40.50,  52.00, 15,  8,  3),
('BRD-WT',   '8901005', 'White Bread',         7, 1, 'pcs',  35.45,  45.00, 15,  8,  3),
('EGG-12',   '8901006', 'Eggs (Dozen)',        1, 1, 'pcs',  82.00, 102.50, 10,  5, 14),
('CHIPS-L',  '8901007', 'Potato Chips Large',  4, 3, 'pcs',  65.00,  85.00, 25, 10, 180),
('CHIPS-S',  '8901008', 'Potato Chips Small',  4, 3, 'pcs',  20.50,  28.00, 30, 12, 180),
('COLA-1L',  '8901009', 'Cola 1L',             3, 4, 'pcs',  55.70,  72.50, 40, 15, 365),
('COLA-500', '8901010', 'Cola 500ml',          3, 4, 'pcs',  35.40,  45.00, 40, 15, 365),
('JUIC-O',   '8901011', 'Orange Juice 1L',     3, 4, 'pcs',  76.20,  95.20, 20, 10, 14),
('YOG-500',  '8901012', 'Yogurt 500g',         1, 2, 'pcs',  31.00,  42.80, 15,  8, 10),
('BUT-250',  '8901013', 'Butter 250g',         1, 2, 'pcs',  52.00,  68.50, 10,  5, 60),
('CRK-WT',   '8901014', 'Crackers Wheat',      4, 3, 'pcs',  42.80,  56.50, 20, 10, 120),
('WTR-1L',   '8901015', 'Mineral Water 1L',    3, 4, 'pcs',  12.20,  20.00, 50, 20, 365),
('CHZ-500',  '8901016', 'Cheddar Cheese 500g', 6, 2, 'pcs', 154.00, 195.00,  8,  4, 30),
('BRD-MF',   '8901017', 'Muffins (4pk)',       7, 1, 'pcs',  51.50,  72.80, 12,  6,  5),
('MILK-2L',  '8901018', 'Whole Milk 2L',       5, 2, 'pcs',  81.50, 105.30, 12,  6,  7),
('CHIPS-M',  '8901019', 'Potato Chips Medium', 4, 3, 'pcs',  44.75,  58.50, 25, 10, 180),
('YOG-250',  '8901020', 'Yogurt 250g',         1, 2, 'pcs',  22.60,  30.10, 18,  9, 10),
('CHZ-MOZ',  '8901021', 'Mozzarella Cheese',   6, 2, 'pcs', 112.80, 145.50, 10,  5, 30),
('BRD-BG',   '8901022', 'Bagels (4pk)',        7, 1, 'pcs',  71.20,  90.20, 15,  8,  5),
('JUC-APL',  '8901023', 'Apple Juice 1L',      3, 4, 'pcs',  61.10,  78.00, 20, 10, 14),
('SNK-PNT',  '8901024', 'Peanut Pack 100g',    4, 3, 'pcs',  28.60,  38.20, 25, 10, 90),
('MLK-ALM',  '8901025', 'Almond Milk 1L',      5, 2, 'pcs',  91.50, 115.80, 15,  8, 14),
('YOG-GRK',  '8901026', 'Greek Yogurt 500g',   1, 2, 'pcs',  78.80,  98.00, 12,  6, 10),
('WTR-SPK',  '8901027', 'Sparkling Water 1L',  3, 4, 'pcs',  36.40,  48.00, 30, 15, 365),
('CHP-BBQ',  '8901028', 'BBQ Chips Large',     4, 3, 'pcs',  66.10,  84.20, 20, 10, 180),
('BRD-CR',   '8901029', 'Croissants (2pk)',    7, 1, 'pcs',  90.00, 115.00, 10,  5,  3),
('CHZ-CRM',  '8901030', 'Cream Cheese 150g',   6, 2, 'pcs',  81.80, 103.20, 10,  5, 45);

-- 5. BATCHES (Initial stock for all 30 products in all 3 stores)
INSERT INTO batches (product_id, store_id, batch_code, quantity_in, quantity_remaining, purchase_date, expiry_date)
SELECT p.product_id, s.store_id, CONCAT('B-', p.product_id, '-', s.store_id), 100, 70, DATE_SUB(CURRENT_DATE, INTERVAL 5 DAY), DATE_ADD(CURRENT_DATE, INTERVAL 15 DAY)
FROM products p CROSS JOIN stores s;

-- 6. HISTORICAL PURCHASES (Spread across 90 days)
INSERT INTO transactions (txn_type, product_id, store_id, batch_id, quantity, unit_price, txn_date, reference)
SELECT 'PURCHASE', p.product_id, s.store_id, b.batch_id, 50, p.unit_cost, DATE_SUB(CURRENT_DATE, INTERVAL FLOOR(RAND() * 90) DAY), 'PO-SEED'
FROM products p CROSS JOIN stores s JOIN batches b ON b.product_id=p.product_id AND b.store_id=s.store_id;

-- 7. HISTORICAL SALES (Spread across 90 days for multi-month Revenue/Profit graph)
INSERT INTO transactions (txn_type, product_id, store_id, quantity, unit_price, txn_date, reference)
SELECT 'SALE', p.product_id, s.store_id, FLOOR(2 + RAND() * 6), p.selling_price, DATE_SUB(CURRENT_DATE, INTERVAL FLOOR(RAND() * 90) DAY), 'WALK-SEED'
FROM products p CROSS JOIN stores s CROSS JOIN (SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL SELECT 5) n;

-- 8. CUSTOMER ORDERS (Uses actual ₹ selling_price from products table)
INSERT INTO transactions (txn_type, product_id, store_id, quantity, unit_price, txn_date, reference)
SELECT 'SALE', p.product_id, 1, 2, p.selling_price, DATE_SUB(NOW(), INTERVAL 3 DAY), 'CUST-john-20261201' FROM products p WHERE p.product_id IN (1, 4)
UNION ALL
SELECT 'SALE', p.product_id, 1, 2, p.selling_price, DATE_SUB(NOW(), INTERVAL 2 DAY), 'CUST-customer-20261202' FROM products p WHERE p.product_id IN (7, 9)
UNION ALL
SELECT 'SALE', p.product_id, 1, 1, p.selling_price, DATE_SUB(NOW(), INTERVAL 1 DAY), 'CUST-john-20261203' FROM products p WHERE p.product_id IN (3, 13);

-- 9. WASTE & RETURN SAMPLES
INSERT INTO transactions (txn_type, product_id, store_id, quantity, unit_price, txn_date, notes)
VALUES
('WASTE', 4, 1, 2, 0, DATE_SUB(NOW(), INTERVAL 4 DAY), 'Expired / Damaged'),
('WASTE', 17, 1, 3, 0, DATE_SUB(NOW(), INTERVAL 2 DAY), 'Expired / Damaged'),
('RETURN', 1, 1, 1, 58.00, DATE_SUB(NOW(), INTERVAL 1 DAY), 'Customer Return');

-- 10. FORCE 8 PRODUCTS AT RISK (Expiring in 1-6 days)
UPDATE batches
SET expiry_date = DATE_ADD(CURRENT_DATE, INTERVAL (1 + (batch_id % 6)) DAY)
WHERE batch_id IN (
    SELECT batch_id FROM (
        SELECT batch_id FROM batches ORDER BY batch_id LIMIT 8
    ) AS temp_batches
);

-- 11. FORCE 5 PRODUCTS LOW STOCK
UPDATE batches
SET quantity_remaining = 2
WHERE batch_id IN (
    SELECT batch_id FROM (
        SELECT batch_id FROM batches ORDER BY batch_id DESC LIMIT 5
    ) AS temp_low
);
UPDATE products SET reorder_level = 10 WHERE product_id IN (
    SELECT product_id FROM batches WHERE quantity_remaining = 2
);

-- 12. VERIFY
SELECT COUNT(*) AS total_products FROM products;
SELECT COUNT(*) AS expiry_risk_items FROM v_expiry_risk WHERE days_to_expiry <= 7;
