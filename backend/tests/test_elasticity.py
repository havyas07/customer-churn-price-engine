"""
Unit tests for GET /api/v1/elasticity/summary endpoint.
"""

def test_get_elasticity_summary(client):
    response = client.get("/api/v1/elasticity/summary")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "mean_elasticity" in data
    assert data["total"] > 0

    first_item = data["items"][0]
    assert "product_id" in first_item
    assert "estimated_elasticity" in first_item
    assert "elasticity_category" in first_item

    # Verify true_elasticity is NOT exposed
    assert "true_elasticity" not in first_item

def test_get_elasticity_summary_filter_category(client):
    response = client.get("/api/v1/elasticity/summary?category=Electronics")
    assert response.status_code == 200
    data = response.json()
    for item in data["items"]:
        assert item["product_category"].lower() == "electronics"
