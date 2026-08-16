"""
Unit tests for POST /api/v1/predict-churn endpoint.
"""

def test_predict_churn_single_customer_raw_attributes(client):
    payload = {
        "tenure_months": 12,
        "monthly_charges": 85.50,
        "total_spend": 1026.00,
        "contract_type": "Month-to-month",
        "support_tickets_raised": 4,
        "discount_applied_pct": 10.0,
        "usage_frequency": 45,
        "last_transaction_days_ago": 25,
        "price_change_pct": 5.0
    }
    response = client.post("/api/v1/predict-churn", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "churn_probability" in data
    assert "risk_category" in data
    assert 0.0 <= data["churn_probability"] <= 1.0
    assert data["risk_category"] in ("LOW", "MEDIUM", "HIGH")

def test_predict_churn_single_customer_by_id(client):
    payload = {"customer_id": "CUST_000001"}
    response = client.post("/api/v1/predict-churn", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["customer_id"] == "CUST_000001"
    assert "churn_probability" in data
    assert "risk_category" in data

def test_predict_churn_nonexistent_customer_id(client):
    payload = {"customer_id": "CUST_NONEXISTENT_999999"}
    response = client.post("/api/v1/predict-churn", json=payload)
    assert response.status_code == 404

def test_predict_churn_missing_required_fields(client):
    payload = {
        "tenure_months": 12
    }
    response = client.post("/api/v1/predict-churn", json=payload)
    assert response.status_code == 422

def test_predict_churn_batch(client):
    payload = {
        "customers": [
            {"customer_id": "CUST_000001"},
            {"customer_id": "CUST_000002"}
        ]
    }
    response = client.post("/api/v1/predict-churn", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "predictions" in data
    assert len(data["predictions"]) == 2
