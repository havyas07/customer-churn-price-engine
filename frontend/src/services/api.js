/**
 * Centralized API Service Layer.
 * Communicates with FastAPI Backend via VITE_API_BASE_URL.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "https://customer-churn-price-engine.onrender.com";

async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  const defaultHeaders = {
    "Content-Type": "application/json",
    "Accept": "application/json",
  };

  const config = {
    ...options,
    headers: {
      ...defaultHeaders,
      ...options.headers,
    },
  };

  try {
    const response = await fetch(url, config);
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      const message = errorData.detail || `HTTP Error ${response.status}: ${response.statusText}`;
      throw new Error(message);
    }
    return await response.json();
  } catch (error) {
    console.error(`API Error on [${config.method || "GET"}] ${url}:`, error.message);
    throw error;
  }
}

export const api = {
  // System Health
  async getHealth() {
    return request("/health");
  },

  // Dashboard APIs
  async getDashboardMetrics() {
    return request("/api/v1/dashboard/metrics");
  },

  async getChurnDistribution() {
    return request("/api/v1/dashboard/churn-distribution");
  },

  async getFeatureImportance() {
    return request("/api/v1/dashboard/feature-importance");
  },

  async getRevenueTrend() {
    return request("/api/v1/dashboard/revenue-trend");
  },

  async getHighRiskCustomers(page = 1, size = 50, minRisk = "HIGH") {
    return request(`/api/v1/dashboard/high-risk-customers?page=${page}&size=${size}&min_risk=${minRisk}`);
  },

  // Churn Prediction API
  async predictChurn(payload) {
    return request("/api/v1/predict-churn", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  // Price Elasticity API
  async getElasticitySummary(category = null, elasticityCategory = null) {
    const params = new URLSearchParams();
    if (category) params.append("category", category);
    if (elasticityCategory) params.append("elasticity_category", elasticityCategory);
    const queryString = params.toString() ? `?${params.toString()}` : "";
    return request(`/api/v1/elasticity/summary${queryString}`);
  },

  // Pricing Simulation API
  async simulatePricing(productId, priceChangePct) {
    return request("/api/v1/simulate-pricing", {
      method: "POST",
      body: JSON.stringify({
        product_id: productId,
        price_change_pct: Number(priceChangePct),
      }),
    });
  },
};
