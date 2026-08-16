import React, { useState, useEffect } from "react";
import { api } from "../services/api";
import KPICard from "../components/ui/KPICard";
import { LoadingSkeleton, ErrorAlert } from "../components/ui/LoadingSkeleton";
import ChurnDonutChart from "../components/dashboard/ChurnDonutChart";
import FeatureImportanceChart from "../components/dashboard/FeatureImportanceChart";
import RevenueTrendChart from "../components/dashboard/RevenueTrendChart";
import HighRiskTable from "../components/dashboard/HighRiskTable";
import { formatCurrencyINR, formatPercent, formatNumber } from "../utils/formatters";
import { Users, AlertTriangle, IndianRupee, TrendingDown, ShieldAlert, Package, ShoppingBag } from "lucide-react";

export default function Dashboard({ triggerRefresh, setIsRefreshing }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [metrics, setMetrics] = useState(null);
  const [churnDist, setChurnDist] = useState(null);
  const [featureImportance, setFeatureImportance] = useState(null);
  const [revenueTrend, setRevenueTrend] = useState(null);
  const [highRiskData, setHighRiskData] = useState(null);

  // Table pagination & filter state
  const [page, setPage] = useState(1);
  const [minRisk, setMinRisk] = useState("HIGH");

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    if (setIsRefreshing) setIsRefreshing(true);

    try {
      const [m, cd, fi, rt, hr] = await Promise.all([
        api.getDashboardMetrics(),
        api.getChurnDistribution(),
        api.getFeatureImportance(),
        api.getRevenueTrend(),
        api.getHighRiskCustomers(page, 50, minRisk),
      ]);

      setMetrics(m);
      setChurnDist(cd);
      setFeatureImportance(fi);
      setRevenueTrend(rt);
      setHighRiskData(hr);
    } catch (err) {
      setError(err.message || "Failed to load dashboard metrics.");
    } finally {
      setLoading(false);
      if (setIsRefreshing) setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [triggerRefresh, page, minRisk]);

  if (loading && !metrics) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <LoadingSkeleton height="h-28" />
          <LoadingSkeleton height="h-28" />
          <LoadingSkeleton height="h-28" />
          <LoadingSkeleton height="h-28" />
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <LoadingSkeleton height="h-80" />
          <LoadingSkeleton height="h-80" />
        </div>
      </div>
    );
  }

  if (error && !metrics) {
    return <ErrorAlert message={error} onRetry={fetchData} />;
  }

  return (
    <div className="space-y-8 pb-8">
      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          label="Total Active Customers"
          value={formatNumber(metrics?.total_customer_count)}
          icon={Users}
          color="indigo"
          subtitle="Monitored customer accounts"
        />
        <KPICard
          label="Average Churn Rate"
          value={formatPercent(metrics?.average_churn_rate)}
          icon={AlertTriangle}
          color="amber"
          subtitle="Baseline portfolio churn rate"
        />
        <KPICard
          label="Revenue at Risk (Annual)"
          value={formatCurrencyINR(metrics?.revenue_at_risk)}
          icon={IndianRupee}
          color="rose"
          subtitle="Expected annual loss from high-risk tier"
        />
        <KPICard
          label="Mean Price Elasticity"
          value={metrics?.mean_price_elasticity ? metrics.mean_price_elasticity.toFixed(4) : "-1.2500"}
          icon={TrendingDown}
          color="purple"
          subtitle="Catalog average elasticity (E < 0)"
        />
        <KPICard
          label="High-Risk Customers"
          value={formatNumber(metrics?.high_risk_customer_count)}
          icon={ShieldAlert}
          color="rose"
          subtitle="Probability > 60%"
        />
        <KPICard
          label="Catalog Products"
          value={formatNumber(metrics?.total_products)}
          icon={Package}
          color="cyan"
          subtitle="Active SKUs in portfolio"
        />
        <KPICard
          label="Total Transactions"
          value={formatNumber(metrics?.total_transactions)}
          icon={ShoppingBag}
          color="emerald"
          subtitle="12-Month recorded transaction events"
        />
      </div>

      {/* Visualizations Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChurnDonutChart data={churnDist} />
        <FeatureImportanceChart data={featureImportance} />
      </div>

      {/* Revenue Trend Line Chart */}
      <RevenueTrendChart data={revenueTrend} />

      {/* High Risk Customer Action Table */}
      <HighRiskTable
        data={highRiskData?.items}
        total={highRiskData?.total || 0}
        page={page}
        size={50}
        onPageChange={(p) => setPage(p)}
        minRisk={minRisk}
        onMinRiskChange={(r) => {
          setMinRisk(r);
          setPage(1);
        }}
      />
    </div>
  );
}
