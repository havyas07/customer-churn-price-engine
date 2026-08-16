"""
Unit tests for Dashboard endpoints.
"""

def test_get_dashboard_metrics(client):
    response = client.get("/api/v1/dashboard/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "total_customer_count" in data
    assert "average_churn_rate" in data
    assert "total_revenue" in data
    assert "revenue_at_risk" in data
    assert "top_feature_importance" in data
    assert data["total_customer_count"] >= 10000

def test_get_high_risk_customers(client):
    response = client.get("/api/v1/dashboard/high-risk-customers?page=1&size=10")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert len(data["items"]) <= 10
    if len(data["items"]) > 0:
        first = data["items"][0]
        assert "churn_probability" in first
        assert "risk_category" in first

def test_get_churn_distribution(client):
    response = client.get("/api/v1/dashboard/churn-distribution")
    assert response.status_code == 200
    data = response.json()
    assert "contract_distribution" in data
    assert "risk_category_distribution" in data

def test_get_revenue_trend(client):
    response = client.get("/api/v1/dashboard/revenue-trend")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
