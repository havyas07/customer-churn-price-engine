# Customer Churn & Price Elasticity Decision Engine

Full-stack enterprise machine learning, database, backend, frontend dashboard, and containerized decision engine for customer churn prediction and price elasticity optimization.

---

## Quick Start (Docker Compose)

Deploy the complete multi-container stack with a single command:

```bash
# Clone repository and start Docker stack
git clone https://github.com/.../customer-churn-price-engine.git
cd customer-churn-price-engine

# Build images and start PostgreSQL, FastAPI, and React Nginx SPA containers
docker compose up --build -d
```

### Access Ports & Services

- **React Dashboard**: [http://localhost:5173](http://localhost:5173)
- **FastAPI API Root**: [http://localhost:8000](http://localhost:8000)
- **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)
- **Health Diagnostics**: [http://localhost:8000/health](http://localhost:8000/health)

See [DOCKER.md](file:///c:/Projects/customer-churn-price-engine/DOCKER.md) for full container architecture, database persistence rules, environment variables, and troubleshooting instructions.

---

## 1. Directory Architecture

```
customer-churn-price-engine/
│
├── data/
│   ├── customers.csv              # Synthetic customer demographics, usage & churn target
│   ├── products.csv               # Product catalog & hidden ground-truth elasticities
│   └── transactions.csv           # Historical transaction logs (120,000+ rows)
│
├── ml/
│   ├── __init__.py                # Package initializer
│   ├── data_generator.py          # Reproducible data generation & probabilistic target creation
│   ├── eda.py                     # Non-interactive EDA & visual figure generation
│   ├── preprocessing.py           # Feature engineering & train-only ColumnTransformer
│   ├── train_churn.py             # Logistic Regression, Random Forest & Gradient Boosting training
│   ├── train_elasticity.py        # Statsmodels log-log OLS elasticity estimation & validation
│   ├── simulation.py              # Pricing simulator & customer churn interaction engine
│   ├── evaluate.py               # Churn classifier evaluation metrics & curve plotting
│   └── utils.py                   # Data validation, seeding, risk categorization & helpers
│
├── models/
│   ├── churn_model.joblib         # Best selected full churn pipeline (preprocessor + model)
│   ├── logistic_churn_model.joblib
│   ├── random_forest_churn_model.joblib
│   ├── gradient_boosting_churn_model.joblib
│   ├── elasticity_model.joblib    # Statsmodels elasticity lookup & fitted product models
│   └── model_metadata.json        # Training metadata, features, metrics & risk thresholds
│
├── reports/
│   ├── figures/                   # 10 EDA plots & model evaluation curves (ROC, PR, CM)
│   ├── model_metrics.json         # Structured evaluation metrics per model
│   ├── feature_importance.json    # Ranked feature importances & odds ratios
│   └── elasticity_validation.json # Elasticity estimation error statistics (MAE, RMSE, r)
│
├── requirements.txt               # Minimal python dependencies
├── run_ml_pipeline.py             # Unified end-to-end pipeline runner
└── README.md                      # Project documentation
```

---

## 2. Dataset Specifications & Generation Logic

### Synthetic Datasets
- **Customers (`data/customers.csv`)**: 10,000 customer records.
  - Fields: `customer_id`, `tenure_months`, `monthly_charges`, `total_spend`, `contract_type`, `support_tickets_raised`, `discount_applied_pct`, `usage_frequency`, `last_transaction_days_ago`, `price_change_pct`, `churned`.
- **Products (`data/products.csv`)**: 50 product items across 5 categories.
  - Fields: `product_id`, `product_category`, `base_price`, `true_elasticity` (hidden ground truth, range -0.3 to -2.5), `base_demand`.
- **Transactions (`data/transactions.csv`)**: 120,000 transaction records spanning 12 historical months.
  - Fields: `transaction_id`, `customer_id`, `product_id`, `transaction_date`, `price`, `discount_applied_pct`, `actual_price`, `quantity_demanded`.

### Probabilistic Churn Generation Mechanism
To guarantee genuine learnability without target leakage, customer churn is generated via a latent risk score $z$ transformed through a logistic sigmoid function:

$$z = \beta_0 + \beta_{\text{contract}} + \beta_{\text{tickets}} \cdot \text{tickets} + \beta_{\text{recency}} \cdot \text{days\_ago} + \beta_{\text{price\_change}} \cdot \text{price\_change\_pct} + \beta_{\text{charges}} \cdot \text{charges} - \beta_{\text{usage}} \cdot \text{usage} - \beta_{\text{tenure}} \cdot \text{tenure} + \epsilon$$

$$P(\text{churn}) = \frac{1}{1 + e^{-z}}$$

$$\text{churned} \sim \text{Bernoulli}(P(\text{churn}))$$

This produces a natural overall churn rate between **15% and 25%** and allows classifiers to achieve test set **ROC-AUC > 0.85**.

### Price Elasticity Demand Curve
Transaction quantity demanded follows a log-log constant elasticity relationship:

$$Q = Q_0 \cdot \left(\frac{P}{P_0}\right)^E \cdot e^{\eta}$$

where $P_0$ is product base price, $Q_0$ is baseline demand, $E$ is hidden true elasticity, and $\eta \sim \mathcal{N}(0, 0.12)$ is multiplicative noise.

---

## 3. Data Validation

Automated validation checks are performed prior to training:
- Minimum row count verification (10,000 customers, 50 products, 120,000 transactions).
- Primary key uniqueness & referential integrity.
- Zero null values and non-infinite values.
- Non-negative price and quantity constraints.
- Range bounds on discounts (0–100%) and tenure ($\ge 1$).
- Target churn rate verification (15%–25%).

---

## 4. Preprocessing & Feature Engineering

Features engineered without target leakage:
- `spend_per_month`: $\frac{\text{total\_spend}}{\max(\text{tenure\_months}, 1)}$
- `support_ticket_rate`: $\frac{\text{support\_tickets\_raised}}{\text{tenure\_years} + 0.1}$
- `inactivity_ratio`: $\frac{\text{last\_transaction\_days\_ago}}{30.0}$

**Pipeline Rules**:
1. All preprocessing transformations (`ColumnTransformer`, `StandardScaler`, `IQRClipper`, `OneHotEncoder`) are fit **ONLY on the training set** (80/20 stratified split).
2. Numerical features undergo median imputation, IQR outlier clipping ($1.5 \times \text{IQR}$), and standard scaling.
3. Categorical features undergo most-frequent imputation and One-Hot Encoding (`handle_unknown='ignore'`).

---

## 5. Model Training, Selection & Explainability

### Churn Classifiers
Three models are trained and serialized:
1. **Logistic Regression** (Balanced class weights, $C=1.0$)
2. **Random Forest Classifier** ($300$ estimators, max depth $10$, balanced weights)
3. **Gradient Boosting Classifier** ($200$ estimators, max depth $5$, learning rate $0.05$)

### Selection Metric
Primary selection metric is **ROC-AUC on test set** (Target > 0.85). The best pipeline is exported to `models/churn_model.joblib`.

### Explainability Output
- Logistic Regression: Odds ratios ($e^{\beta}$) computed for every feature.
- Tree Models: Feature importances extracted.
- Exported to `reports/feature_importance.json`.

---

## 6. Risk Categorization

Churn predictions are mapped into business risk tiers via configurable thresholds (`ml/utils.py`):
- **LOW**: Churn Probability $< 0.30$
- **MEDIUM**: $0.30 \le \text{Churn Probability} \le 0.60$
- **HIGH**: Churn Probability $> 0.60$

---

## 7. Price Elasticity Estimation & Simulation

### Statsmodels Log-Log OLS
Product-level elasticity is estimated via Statsmodels OLS:

$$\log(\text{quantity\_demanded}) = \alpha + E \cdot \log(\text{actual\_price})$$

Each product's estimated coefficient $\hat{E}$ is categorized as:
- **Elastic**: $|\hat{E}| > 1.05$
- **Unit Elastic**: $0.95 \le |\hat{E}| \le 1.05$
- **Inelastic**: $|\hat{E}| < 0.95$

Validation metrics vs hidden ground truth ($E_{\text{true}}$) are calculated (MAE, RMSE, Pearson $r$).

### Pricing & Churn Simulator Engine (`ml/simulation.py`)
Provides what-if pricing scenario grids (-30% to +30%), revenue-maximizing price search, and customer churn impact forecasting using the trained ML churn pipeline.

---

## 8. Execution Instructions

Run the complete pipeline end-to-end with one command:

```bash
python run_ml_pipeline.py
```

---

## 9. Assumptions & Limitations

- **Synthetic Data**: Synthetic transactional patterns assume multiplicative log-normal noise and stationary macro demand.
- **Constant Elasticity**: Price elasticity is modeled as constant log-log elasticity per product.
- **Cross-Elasticity**: Substituted goods and cross-price elasticities between products are not explicitly modeled in this phase.
