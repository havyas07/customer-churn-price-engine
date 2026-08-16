import React, { useState, useEffect } from "react";
import { api } from "../services/api";
import KPICard from "../components/ui/KPICard";
import { LoadingSkeleton, ErrorAlert } from "../components/ui/LoadingSkeleton";
import ChurnDonutChart from "../components/dashboard/ChurnDonutChart";
import FeatureImportanceChart from "../components/dashboard/FeatureImportanceChart";
import HighRiskTable from "../components/dashboard/HighRiskTable";
import ChurnPredictorForm from "../components/churn/ChurnPredictorForm";
import { formatPercent, formatNumber, formatCurrencyINR } from "../utils/formatters";
import { Users, AlertTriangle, ShieldAlert, IndianRupee } from "lucide-react";

export default function ChurnAnalysis({ triggerRefresh, setIsRefreshing }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [metrics, setMetrics] = useState(null);
  const [churnDist, setChurnDist] = useState(null);
  const [featureImportance, setFeatureImportance] = useState(null);
  const [highRiskData, setHighRiskData] = useState(null);

  const [page, setPage] = useState(1);
  const [minRisk, setMinRisk] = useState("HIGH");

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    if (setIsRefreshing) setIsRefreshing(true);

    try {
      const [m, cd, fi, hr] = await Promise.all([
        api.getDashboardMetrics(),
        api.getChurnDistribution(),
        api.getFeatureImportance(),
        api.getHighRiskCustomers(page, 50, minRisk),
      ]);

      setMetrics(m);
      setChurnDist(cd);
      setFeatureImportance(fi);
      setHighRiskData(hr);
    } catch (err) {
      setError(err.message || "Failed to load churn analysis data.");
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
        <LoadingSkeleton height="h-28" />
        <LoadingSkeleton height="h-80" />
      </div>
    );
  }

  if (error && !metrics) {
    return <ErrorAlert message={error} onRetry={fetchData} />;
  }

  return (
    <div className="space-y-8">
      {/* KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          label="Portfolio Churn Rate"
          value={formatPercent(metrics?.average_churn_rate)}
          icon={AlertTriangle}
          color="amber"
          subtitle="Overall baseline churn probability"
        />
        <KPICard
          label="High Risk Customers"
          value={formatNumber(metrics?.high_risk_customer_count)}
          icon={ShieldAlert}
          color="rose"
          subtitle="Probability > 60%"
        />
        <KPICard
          label="Annual Revenue at Risk"
          value={formatCurrencyINR(metrics?.revenue_at_risk)}
          icon={IndianRupee}
          color="rose"
          subtitle="Expected annual loss from high-risk accounts"
        />
        <KPICard
          label="Total Monitored Accounts"
          value={formatNumber(metrics?.total_customer_count)}
          icon={Users}
          color="indigo"
          subtitle="Active customer database"
        />
      </div>

      {/* Interactive Churn Prediction Tool */}
      <ChurnPredictorForm />

      {/* Visualizations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChurnDonutChart data={churnDist} />
        <FeatureImportanceChart data={featureImportance} />
      </div>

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
