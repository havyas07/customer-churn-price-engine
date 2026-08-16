import React, { useState, useEffect } from "react";
import Layout from "./components/layout/Layout";
import Dashboard from "./pages/Dashboard";
import ChurnAnalysis from "./pages/ChurnAnalysis";
import ElasticityAnalysis from "./pages/ElasticityAnalysis";
import PricingSimulator from "./pages/PricingSimulator";
import { api } from "./services/api";

export default function App() {
  const [currentPath, setCurrentPath] = useState(window.location.pathname || "/");
  const [systemStatus, setSystemStatus] = useState(null);
  const [triggerRefresh, setTriggerRefresh] = useState(0);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Check system health on mount
  useEffect(() => {
    async function checkHealth() {
      try {
        const res = await api.getHealth();
        setSystemStatus(res);
      } catch (err) {
        setSystemStatus({ status: "unhealthy", detail: err.message });
      }
    }
    checkHealth();
  }, [triggerRefresh]);

  // Handle client-side browser navigation
  useEffect(() => {
    const onPopState = () => {
      setCurrentPath(window.location.pathname);
    };
    window.addEventListener("popstate", onPopState);
    return () => window.removeEventListener("popstate", onPopState);
  }, []);

  const navigate = (path) => {
    window.history.pushState({}, "", path);
    setCurrentPath(path);
  };

  const handleRefresh = () => {
    setTriggerRefresh((prev) => prev + 1);
  };

  // Determine Page Title & Component
  let pageTitle = "Overview Dashboard";
  let PageComponent = Dashboard;

  if (currentPath === "/churn-analysis") {
    pageTitle = "Customer Churn Analysis";
    PageComponent = ChurnAnalysis;
  } else if (currentPath === "/price-elasticity") {
    pageTitle = "Price Elasticity Analysis";
    PageComponent = ElasticityAnalysis;
  } else if (currentPath === "/pricing-simulator") {
    pageTitle = "Price Elasticity & Churn Simulator";
    PageComponent = PricingSimulator;
  }

  return (
    <Layout
      currentPath={currentPath}
      onNavigate={navigate}
      title={pageTitle}
      systemStatus={systemStatus}
      onRefresh={handleRefresh}
      isRefreshing={isRefreshing}
    >
      <PageComponent
        triggerRefresh={triggerRefresh}
        setIsRefreshing={setIsRefreshing}
      />
    </Layout>
  );
}
