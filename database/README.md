# PostgreSQL Database Module

Production-quality database layer for the **Customer Churn & Price Elasticity Decision Engine**. This module handles relational schema management, Alembic migrations, bulk data ingestion from synthetic CSV outputs, data validation, analytical SQL query execution, and object-relational mapping (ORM) for the future FastAPI backend.

---

## 1. Why PostgreSQL?

- **ACID Compliance**: Ensures strong transactional guarantees and referential integrity (`ON DELETE RESTRICT`) across customer, product, and transaction entities.
- **Analytical Performance**: Supports high-throughput indexing and window function aggregation across 120,000+ transaction records.
- **Production Alignment**: Offers seamless scalability, connection pooling, and Docker deployment capability.

---

## 2. Table Specifications & Schema

### `customers`
- `customer_id`: VARCHAR(32) PRIMARY KEY
- `tenure_months`: INTEGER NOT NULL CHECK ($\ge 0$)
- `monthly_charges`: NUMERIC(10, 2) NOT NULL CHECK ($\ge 0$)
- `total_spend`: NUMERIC(12, 2) NOT NULL CHECK ($\ge 0$)
- `contract_type`: VARCHAR(32) NOT NULL CHECK (`Month-to-month`, `1-Year`, `2-Year`)
- `support_tickets_raised`: INTEGER NOT NULL CHECK ($\ge 0$)
- `discount_applied_pct`: NUMERIC(5, 2) NOT NULL CHECK ($0$ to $100$)
- `usage_frequency`: INTEGER NOT NULL CHECK ($\ge 0$)
- `last_transaction_days_ago`: INTEGER NOT NULL CHECK ($\ge 0$)
- `price_change_pct`: NUMERIC(5, 2) NOT NULL
- `churned`: BOOLEAN NOT NULL (Indexed)

### `products`
- `product_id`: VARCHAR(32) PRIMARY KEY
- `product_category`: VARCHAR(64) NOT NULL
- `base_price`: NUMERIC(10, 2) NOT NULL CHECK ($> 0$)
- `true_elasticity`: NUMERIC(6, 3) NOT NULL (Ground truth validation metric — **never exposed** in public API schemas)
- `base_demand`: INTEGER NOT NULL CHECK ($> 0$)

### `transactions`
- `transaction_id`: VARCHAR(32) PRIMARY KEY
- `customer_id`: VARCHAR(32) NOT NULL (FK $\rightarrow$ `customers.customer_id`, Indexed)
- `product_id`: VARCHAR(32) NOT NULL (FK $\rightarrow$ `products.product_id`, Indexed)
- `transaction_date`: DATE NOT NULL (Indexed)
- `price`: NUMERIC(10, 2) NOT NULL CHECK ($> 0$)
- `discount_applied_pct`: NUMERIC(5, 2) NOT NULL CHECK ($0$ to $100$)
- `actual_price`: NUMERIC(10, 2) NOT NULL CHECK ($> 0$)
- `quantity_demanded`: INTEGER NOT NULL CHECK ($> 0$)

---

## 3. Database Execution Workflow

### Step 1: Start PostgreSQL Service / Container
```bash
# Docker Compose option
docker compose -f docker-compose.database.yml up -d
```

### Step 2: Run Alembic Database Migrations
```bash
python -m alembic upgrade head
```

### Step 3: Load Synthetic CSV Datasets into PostgreSQL
```bash
python -m database.loader
```

### Step 4: Validate Database Schema & Integrity
```bash
python -m database.validate
```

### Step 5: Execute Analytical Query Suite
```bash
python -m database.queries
```

---

## 4. Analytical Queries & Python Integration

The Python query layer (`database/queries.py`) provides functions for dashboard consumption:
- `get_customer_count()`
- `get_churn_rate()`
- `get_total_revenue()`
- `get_revenue_by_product()`
- `get_revenue_by_category()`
- `get_top_products(limit=10)`
- `get_high_risk_customers(limit=50)`
- `get_monthly_revenue()`

Raw SQL definitions are stored in `sql/analytical_queries.sql`.
