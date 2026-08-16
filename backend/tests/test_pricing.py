"""
Unit tests for POST /api/v1/simulate-pricing endpoint.
"""

def test_simulate_pricing_valid(client):
    payload = {
        "product_id": "PROD_001",
        "price_change_pct": 10.0
    }
    response = client.post("/api/v1/simulate-pricing", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["product_id"] == "PROD_001"
    assert data["price_change_pct"] == 10.0
    assert "new_price" in data
    assert "projected_quantity" in data
    assert "projected_revenue" in data
    assert "recommendation" in data
    assert data["recommendation"] in ("INCREASE_PRICE", "DECREASE_PRICE", "MAINTAIN_PRICE", "CAUTION")

def test_simulate_pricing_invalid_product(client):
    payload = {
        "product_id": "PROD_INVALID_999",
        "price_change_pct": 10.0
    }
    response = client.post("/api/v1/simulate-pricing", json=payload)
    assert response.status_code == 404

def test_simulate_pricing_out_of_bounds_price_change(client):
    payload = {
        "product_id": "PROD_001",
        "price_change_pct": 50.0  # Exceeds +30 max
    }
    response = client.post("/api/v1/simulate-pricing", json=payload)
    assert response.status_code == 422
