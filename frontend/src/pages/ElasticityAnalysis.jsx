import React, { useState, useEffect } from "react";
import { api } from "../services/api";
import KPICard from "../components/ui/KPICard";
import { LoadingSkeleton, ErrorAlert } from "../components/ui/LoadingSkeleton";
import ElasticityBarChart from "../components/elasticity/ElasticityBarChart";
import ProductElasticityTable from "../components/elasticity/ProductElasticityTable";
import { formatNumber } from "../utils/formatters";
import { TrendingDown, Package, Layers, Activity } from "lucide-react";

export default function ElasticityAnalysis({ triggerRefresh, setIsRefreshing }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [elasticityData, setElasticityData] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [selectedElasticity, setSelectedElasticity] = useState("");

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    if (setIsRefreshing) setIsRefreshing(true);

    try {
      const data = await api.getElasticitySummary(
        selectedCategory || null,
        selectedElasticity || null
      );
      setElasticityData(data);
    } catch (err) {
      setError(err.message || "Failed to load price elasticity analysis.");
    } finally {
      setLoading(false);
      if (setIsRefreshing) setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [triggerRefresh, selectedCategory, selectedElasticity]);

  const items = elasticityData?.items || [];
  const elasticCount = items.filter((i) => i.elasticity_category === "Elastic").length;
  const inelasticCount = items.filter((i) => i.elasticity_category === "Inelastic").length;
  const unitElasticCount = items.filter((i) => i.elasticity_category === "Unit Elastic").length;

  if (loading && !elasticityData) {
    return (
      <div className="space-y-6">
        <LoadingSkeleton height="h-28" />
        <LoadingSkeleton height="h-80" />
      </div>
    );
  }

  if (error && !elasticityData) {
    return <ErrorAlert message={error} onRetry={fetchData} />;
  }

  return (
    <div className="space-y-8 pb-8">
      {/* Elasticity KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <KPICard
          label="Mean Elasticity"
          value={elasticityData?.mean_elasticity ? elasticityData.mean_elasticity.toFixed(4) : "-1.2500"}
          icon={TrendingDown}
          color="purple"
          subtitle="Mean estimated elasticity coefficient"
        />
        <KPICard
          label="Total Products"
          value={formatNumber(elasticityData?.total)}
          icon={Package}
          color="indigo"
          subtitle="Products in catalog"
        />
        <KPICard
          label="Elastic SKUs"
          value={formatNumber(elasticCount)}
          icon={Activity}
          color="rose"
          subtitle="|E| > 1.0 (Price Sensitive)"
        />
        <KPICard
          label="Inelastic SKUs"
          value={formatNumber(inelasticCount)}
          icon={Layers}
          color="emerald"
          subtitle="|E| < 1.0 (Price Tolerant)"
        />
        <KPICard
          label="Unit Elastic SKUs"
          value={formatNumber(unitElasticCount)}
          icon={Layers}
          color="amber"
          subtitle="|E| = 1.0"
        />
      </div>

      {/* Elasticity Bar Chart */}
      <ElasticityBarChart data={items} />

      {/* Product Elasticity Catalog Table */}
      <ProductElasticityTable
        data={items}
        selectedCategory={selectedCategory}
        onCategoryChange={(cat) => setSelectedCategory(cat)}
        selectedElasticity={selectedElasticity}
        onElasticityChange={(ecat) => setSelectedElasticity(ecat)}
      />
    </div>
  );
}
