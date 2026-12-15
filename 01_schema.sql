DROP DATABASE IF EXISTS smart_inventory;
CREATE DATABASE smart_inventory;
USE smart_inventory;

CREATE TABLE stores (
    store_id INT AUTO_INCREMENT PRIMARY KEY,
    store_name VARCHAR(100) NOT NULL,
    city VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE suppliers (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    contact_email VARCHAR(150),
    phone VARCHAR(20),
    city VARCHAR(50),
    lead_time_days INT DEFAULT 3,
    rating DECIMAL(2,1) DEFAULT 4.0,
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(50) UNIQUE NOT NULL,
    parent_id INT NULL,
    tax_rate DECIMAL(4,2) DEFAULT 0.00,
    FOREIGN KEY (parent_id) REFERENCES categories(category_id)
);

CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    sku VARCHAR(50) UNIQUE NOT NULL,
    barcode VARCHAR(50) UNIQUE,
    product_name VARCHAR(150) NOT NULL,
    category_id INT,
    supplier_id INT,
    unit VARCHAR(20) DEFAULT 'pcs',
    unit_cost DECIMAL(10,2) NOT NULL,
    selling_price DECIMAL(10,2) NOT NULL,
    reorder_level INT DEFAULT 10,
    safety_stock INT DEFAULT 5,
    shelf_life_days INT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
);

CREATE TABLE batches (
    batch_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT,
    store_id INT,
    batch_code VARCHAR(50),
    quantity_in INT NOT NULL,
    quantity_remaining INT NOT NULL,
    purchase_date DATE DEFAULT (CURRENT_DATE),
    expiry_date DATE,
    status VARCHAR(20) DEFAULT 'ACTIVE',
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    CHECK (quantity_remaining >= 0)
);

CREATE TABLE transactions (
    txn_id INT AUTO_INCREMENT PRIMARY KEY,
    txn_type VARCHAR(15) CHECK (txn_type IN ('PURCHASE','SALE','RETURN','WASTE','ADJUSTMENT','TRANSFER')),
    product_id INT,
    store_id INT,
    batch_id INT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2),
    discount_pct DECIMAL(4,2) DEFAULT 0,
    txn_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reference VARCHAR(100),
    notes TEXT,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    FOREIGN KEY (batch_id) REFERENCES batches(batch_id)
);
