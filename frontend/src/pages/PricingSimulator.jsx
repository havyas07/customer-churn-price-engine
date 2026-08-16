import React, { useState, useEffect } from "react";
import { api } from "../services/api";
import { LoadingSkeleton, ErrorAlert } from "../components/ui/LoadingSkeleton";
import PricingSlider from "../components/pricing/PricingSlider";
import SimulatorResultCard from "../components/pricing/SimulatorResultCard";

export default function PricingSimulator({ setIsRefreshing }) {
  const [productsLoading, setProductsLoading] = useState(true);
  const [simulationLoading, setSimulationLoading] = useState(false);
  const [error, setError] = useState(null);

  const [products, setProducts] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState("");
  const [priceChangePct, setPriceChangePct] = useState(10.0);
  const [simulationResult, setSimulationResult] = useState(null);

  // Load product catalog for dropdown selector
  useEffect(() => {
    async function loadCatalog() {
      setProductsLoading(true);
      try {
        const data = await api.getElasticitySummary();
        if (data && data.items && data.items.length > 0) {
          setProducts(data.items);
          setSelectedProduct(data.items[0].product_id);
        }
      } catch (err) {
        setError(err.message || "Failed to load product catalog.");
      } finally {
        setProductsLoading(false);
      }
    }
    loadCatalog();
  }, []);

  // Run simulation whenever selectedProduct or priceChangePct changes
  useEffect(() => {
    if (!selectedProduct) return;

    async function runSimulation() {
      setSimulationLoading(true);
      setError(null);
      try {
        const res = await api.simulatePricing(selectedProduct, priceChangePct);
        setSimulationResult(res);
      } catch (err) {
        setError(err.message || "Pricing simulation failed.");
      } finally {
        setSimulationLoading(false);
      }
    }

    runSimulation();
  }, [selectedProduct, priceChangePct]);

  if (productsLoading) {
    return (
      <div className="space-y-6">
        <LoadingSkeleton height="h-36" />
        <LoadingSkeleton height="h-64" />
      </div>
    );
  }

  if (error && !simulationResult) {
    return <ErrorAlert message={error} onRetry={() => setPriceChangePct(10.0)} />;
  }

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-lg font-bold text-slate-100">Price Elasticity & Churn Decision Simulator</h2>
        <p className="text-xs text-slate-400 mt-1">
          Interactive simulation engine forecasting unit demand, gross revenue, and customer churn risk shifts under proposed price adjustments
        </p>
      </div>

      {/* Control Panel */}
      <PricingSlider
        products={products}
        selectedProduct={selectedProduct}
        onProductChange={(pId) => setSelectedProduct(pId)}
        priceChangePct={priceChangePct}
        onPriceChange={(val) => setPriceChangePct(val)}
        loading={simulationLoading}
      />

      {/* Simulation Result Output */}
      <SimulatorResultCard simulationData={simulationResult} />
    </div>
  );
}
