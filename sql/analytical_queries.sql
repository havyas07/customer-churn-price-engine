-- ============================================================
-- Customer Churn & Price Elasticity Decision Engine
-- Analytical SQL Queries Suite for Backend Dashboard
-- ============================================================

-- 1. Total Customer Count
SELECT COUNT(*) AS total_customers FROM customers;

-- 2. Overall Customer Churn Rate
SELECT 
    COUNT(*) AS total_customers,
    SUM(CASE WHEN churned THEN 1 ELSE 0 END) AS churned_customers,
    ROUND(AVG(CASE WHEN churned THEN 1.0 ELSE 0.0 END) * 100, 2) AS churn_rate_pct
FROM customers;

-- 3. High-Risk Customer Identification
SELECT 
    customer_id, contract_type, tenure_months, support_tickets_raised,
    last_transaction_days_ago, price_change_pct, monthly_charges, churned
FROM customers
WHERE last_transaction_days_ago >= 60 
   OR (support_tickets_raised >= 5 AND contract_type = 'Month-to-month')
ORDER BY last_transaction_days_ago DESC, support_tickets_raised DESC
LIMIT 100;

-- 4. Total Gross Revenue
SELECT ROUND(SUM(actual_price * quantity_demanded), 2) AS total_gross_revenue FROM transactions;

-- 5. Revenue by Product
SELECT 
    p.product_id, p.product_category, p.base_price,
    ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS product_revenue,
    SUM(t.quantity_demanded) AS total_units_sold
FROM products p
JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_id, p.product_category, p.base_price
ORDER BY product_revenue DESC;

-- 6. Revenue by Product Category
SELECT 
    p.product_category,
    COUNT(DISTINCT p.product_id) AS product_count,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS category_revenue
FROM products p
JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_category
ORDER BY category_revenue DESC;

-- 7. Average Realized Price by Product
SELECT 
    product_id,
    ROUND(AVG(price), 2) AS avg_list_price,
    ROUND(AVG(actual_price), 2) AS avg_actual_price
FROM transactions
GROUP BY product_id
ORDER BY avg_actual_price DESC;

-- 8. Average Quantity Demanded per Transaction by Product
SELECT 
    product_id,
    ROUND(AVG(quantity_demanded), 2) AS avg_quantity_per_txn,
    SUM(quantity_demanded) AS total_quantity
FROM transactions
GROUP BY product_id
ORDER BY avg_quantity_per_txn DESC;

-- 9. Transaction Count by Product
SELECT 
    p.product_id, p.product_category,
    COUNT(t.transaction_id) AS transaction_count
FROM products p
LEFT JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_id, p.product_category
ORDER BY transaction_count DESC;

-- 10. Top 10 Products by Revenue
SELECT 
    p.product_id, p.product_category,
    ROUND(SUM(t.actual_price * t.quantity_demanded), 2) AS revenue
FROM products p
JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_id, p.product_category
ORDER BY revenue DESC
LIMIT 10;

-- 11. Top Customers by Total Historical Spend
SELECT 
    customer_id, contract_type, tenure_months, total_spend, churned
FROM customers
ORDER BY total_spend DESC
LIMIT 20;

-- 12. Monthly Revenue Trend
SELECT 
    TO_CHAR(transaction_date, 'YYYY-MM') AS year_month,
    COUNT(transaction_id) AS total_txns,
    ROUND(SUM(actual_price * quantity_demanded), 2) AS monthly_revenue
FROM transactions
GROUP BY TO_CHAR(transaction_date, 'YYYY-MM')
ORDER BY year_month ASC;

-- 13. Monthly Transaction Volume
SELECT 
    TO_CHAR(transaction_date, 'YYYY-MM') AS year_month,
    COUNT(transaction_id) AS transaction_volume,
    SUM(quantity_demanded) AS units_sold
FROM transactions
GROUP BY TO_CHAR(transaction_date, 'YYYY-MM')
ORDER BY year_month ASC;

-- 14. Customers with Highest Support Tickets
SELECT 
    customer_id, contract_type, support_tickets_raised, usage_frequency, churned
FROM customers
WHERE support_tickets_raised > 0
ORDER BY support_tickets_raised DESC, churned DESC
LIMIT 50;

-- 15. Summary Matrix: Average Price and Quantity by Product
SELECT 
    p.product_id, p.product_category, p.base_price,
    ROUND(AVG(t.actual_price), 2) AS avg_price,
    ROUND(AVG(t.quantity_demanded), 2) AS avg_quantity,
    COUNT(t.transaction_id) AS total_transactions
FROM products p
JOIN transactions t ON p.product_id = t.product_id
GROUP BY p.product_id, p.product_category, p.base_price
ORDER BY p.product_id ASC;
