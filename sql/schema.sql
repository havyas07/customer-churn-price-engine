-- ============================================================
-- Customer Churn & Price Elasticity Decision Engine
-- DDL Schema Specification for PostgreSQL
-- ============================================================

-- Clean table creation sequence
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS customers CASCADE;
DROP TABLE IF EXISTS products CASCADE;

-- 1. CUSTOMERS TABLE
CREATE TABLE customers (
    customer_id VARCHAR(32) PRIMARY KEY,
    tenure_months INTEGER NOT NULL CHECK (tenure_months >= 0),
    monthly_charges NUMERIC(10, 2) NOT NULL CHECK (monthly_charges >= 0),
    total_spend NUMERIC(12, 2) NOT NULL CHECK (total_spend >= 0),
    contract_type VARCHAR(32) NOT NULL CHECK (contract_type IN ('Month-to-month', '1-Year', '2-Year')),
    support_tickets_raised INTEGER NOT NULL CHECK (support_tickets_raised >= 0),
    discount_applied_pct NUMERIC(5, 2) NOT NULL CHECK (discount_applied_pct >= 0 AND discount_applied_pct <= 100),
    usage_frequency INTEGER NOT NULL CHECK (usage_frequency >= 0),
    last_transaction_days_ago INTEGER NOT NULL CHECK (last_transaction_days_ago >= 0),
    price_change_pct NUMERIC(5, 2) NOT NULL,
    churned BOOLEAN NOT NULL
);

-- Indexes for customers
CREATE INDEX idx_customers_churned ON customers(churned);
CREATE INDEX idx_customers_contract ON customers(contract_type);
CREATE INDEX idx_customers_recency ON customers(last_transaction_days_ago);

-- 2. PRODUCTS TABLE
CREATE TABLE products (
    product_id VARCHAR(32) PRIMARY KEY,
    product_category VARCHAR(64) NOT NULL,
    base_price NUMERIC(10, 2) NOT NULL CHECK (base_price > 0),
    true_elasticity NUMERIC(6, 3) NOT NULL,
    base_demand INTEGER NOT NULL CHECK (base_demand > 0)
);

-- 3. TRANSACTIONS TABLE
CREATE TABLE transactions (
    transaction_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES customers(customer_id) ON DELETE RESTRICT,
    product_id VARCHAR(32) NOT NULL REFERENCES products(product_id) ON DELETE RESTRICT,
    transaction_date DATE NOT NULL,
    price NUMERIC(10, 2) NOT NULL CHECK (price > 0),
    discount_applied_pct NUMERIC(5, 2) NOT NULL CHECK (discount_applied_pct >= 0 AND discount_applied_pct <= 100),
    actual_price NUMERIC(10, 2) NOT NULL CHECK (actual_price > 0),
    quantity_demanded INTEGER NOT NULL CHECK (quantity_demanded > 0)
);

-- Indexes for transactions
CREATE INDEX idx_transactions_customer_id ON transactions(customer_id);
CREATE INDEX idx_transactions_product_id ON transactions(product_id);
CREATE INDEX idx_transactions_date ON transactions(transaction_date);
