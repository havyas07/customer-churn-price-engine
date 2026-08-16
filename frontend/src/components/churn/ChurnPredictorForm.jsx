import React, { useState } from "react";
import { api } from "../../services/api";
import Badge from "../ui/Badge";
import { formatPercent } from "../../utils/formatters";
import { Search, SlidersHorizontal, Calculator, AlertTriangle, Activity } from "lucide-react";

export default function ChurnPredictorForm() {
  const [mode, setMode] = useState("id");
  const [customerId, setCustomerId] = useState("CUST_000001");
  const [manualData, setManualData] = useState({
    tenure_months: 12,
    monthly_charges: 1500,
    total_spend: 18000,
    contract_type: "Month-to-month",
    support_tickets_raised: 4,
    discount_applied_pct: 10,
    usage_frequency: 35,
    last_transaction_days_ago: 30,
    price_change_pct: 10.0,
  });

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      let payload = {};
      if (mode === "id") {
        if (!customerId.trim()) {
          throw new Error("Please enter a valid Customer ID.");
        }
        payload = { customer_id: customerId.trim() };
      } else {
        payload = {
          tenure_months: Number(manualData.tenure_months),
          monthly_charges: Number(manualData.monthly_charges),
          total_spend: Number(manualData.total_spend),
          contract_type: manualData.contract_type,
          support_tickets_raised: Number(manualData.support_tickets_raised),
          discount_applied_pct: Number(manualData.discount_applied_pct),
          usage_frequency: Number(manualData.usage_frequency),
          last_transaction_days_ago: Number(manualData.last_transaction_days_ago),
          price_change_pct: Number(manualData.price_change_pct),
        };
      }

      const data = await api.predictChurn(payload);
      setResult(data);
    } catch (err) {
      setError(err.message || "Failed to calculate churn prediction.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800/80 pb-4">
        <div>
          <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
            <Calculator className="w-5 h-5 text-indigo-400" />
            Customer Churn Risk Prediction Tool
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">
            Run real-time ML inference using customer ID database lookup or custom behavioral attributes
          </p>
        </div>

        {/* Mode Selector */}
        <div className="flex rounded-xl bg-slate-950 p-1 border border-slate-800 w-fit">
          <button
            type="button"
            onClick={() => setMode("id")}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              mode === "id" ? "bg-indigo-600 text-white shadow-sm" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Search className="w-3.5 h-3.5" />
            Customer ID
          </button>
          <button
            type="button"
            onClick={() => setMode("manual")}
            className={`flex items-center gap-2 px-3.5 py-1.5 rounded-lg text-xs font-semibold transition-all ${
              mode === "manual" ? "bg-indigo-600 text-white shadow-sm" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <SlidersHorizontal className="w-3.5 h-3.5" />
            Manual Attributes
          </button>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {mode === "id" ? (
          <div className="space-y-2 max-w-md">
            <label className="text-xs font-semibold text-slate-300">Customer ID</label>
            <div className="flex gap-3">
              <input
                type="text"
                placeholder="e.g. CUST_000001"
                value={customerId}
                onChange={(e) => setCustomerId(e.target.value)}
                className="flex-1 px-4 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
              <button
                type="submit"
                disabled={loading}
                className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/20 transition-all disabled:opacity-50 active:scale-95 shrink-0"
              >
                {loading ? "Evaluating..." : "Predict Risk"}
              </button>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 text-xs">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Tenure (Months)</label>
              <input
                type="number"
                min="1"
                value={manualData.tenure_months}
                onChange={(e) => setManualData({ ...manualData, tenure_months: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Monthly Charges (₹)</label>
              <input
                type="number"
                min="0"
                value={manualData.monthly_charges}
                onChange={(e) => setManualData({ ...manualData, monthly_charges: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Total Spend (₹)</label>
              <input
                type="number"
                min="0"
                value={manualData.total_spend}
                onChange={(e) => setManualData({ ...manualData, total_spend: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Contract Type</label>
              <select
                value={manualData.contract_type}
                onChange={(e) => setManualData({ ...manualData, contract_type: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 cursor-pointer font-medium transition-all"
              >
                <option value="Month-to-month">Month-to-month</option>
                <option value="1-Year">1-Year</option>
                <option value="2-Year">2-Year</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Support Tickets Raised</label>
              <input
                type="number"
                min="0"
                value={manualData.support_tickets_raised}
                onChange={(e) => setManualData({ ...manualData, support_tickets_raised: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Discount Applied (%)</label>
              <input
                type="number"
                min="0"
                max="100"
                value={manualData.discount_applied_pct}
                onChange={(e) => setManualData({ ...manualData, discount_applied_pct: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Usage Frequency (Monthly)</label>
              <input
                type="number"
                min="0"
                value={manualData.usage_frequency}
                onChange={(e) => setManualData({ ...manualData, usage_frequency: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Days Since Last Transaction</label>
              <input
                type="number"
                min="0"
                value={manualData.last_transaction_days_ago}
                onChange={(e) => setManualData({ ...manualData, last_transaction_days_ago: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">Price Change (%)</label>
              <input
                type="number"
                step="0.1"
                value={manualData.price_change_pct}
                onChange={(e) => setManualData({ ...manualData, price_change_pct: e.target.value })}
                className="w-full px-3.5 py-2.5 rounded-xl bg-slate-950 border border-slate-800 text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
              />
            </div>

            <div className="sm:col-span-2 lg:col-span-3 pt-2">
              <button
                type="submit"
                disabled={loading}
                className="px-6 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/20 transition-all disabled:opacity-50 active:scale-95"
              >
                {loading ? "Calculating Risk Score..." : "Calculate Churn Risk"}
              </button>
            </div>
          </div>
        )}
      </form>

      {/* Error Alert */}
      {error && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs flex items-center gap-2.5">
          <AlertTriangle className="w-4 h-4 shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* Inference Result Card */}
      {result && (
        <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-950 via-slate-900 to-slate-950 border border-slate-800 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider flex items-center gap-2">
              <Activity className="w-4 h-4 text-indigo-400" />
              ML Inference Risk Result {result.customer_id ? `(${result.customer_id})` : ""}
            </span>
            <Badge text={result.risk_category} />
          </div>

          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-6">
            <div>
              <p className="text-xs text-slate-400 font-medium">Predicted Churn Probability</p>
              <p className="text-4xl font-black font-mono text-slate-50 mt-1">{formatPercent(result.churn_probability)}</p>
            </div>

            {/* Visual Gauge Bar */}
            <div className="flex-1 max-w-md space-y-2">
              <div className="flex justify-between text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                <span>0% (Safe)</span>
                <span>50% (Medium)</span>
                <span>100% (High Risk)</span>
              </div>
              <div className="w-full bg-slate-950 rounded-full h-3.5 p-0.5 border border-slate-800 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    result.risk_category === "HIGH"
                      ? "bg-gradient-to-r from-rose-500 to-rose-400 shadow-rose-500/30"
                      : result.risk_category === "MEDIUM"
                      ? "bg-gradient-to-r from-amber-500 to-amber-400 shadow-amber-500/30"
                      : "bg-gradient-to-r from-emerald-500 to-emerald-400 shadow-emerald-500/30"
                  }`}
                  style={{ width: `${Math.max(5, result.churn_probability * 100)}%` }}
                />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
