import React from "react";
import Badge from "../ui/Badge";
import { formatCurrencyINR, formatPercent } from "../../utils/formatters";
import { TrendingUp, TrendingDown, AlertTriangle, ShieldCheck, HelpCircle, ArrowRight, DollarSign, Package, Activity } from "lucide-react";

export default function SimulatorResultCard({ simulationData }) {
  if (!simulationData) {
    return <div className="p-8 text-center text-slate-500 text-sm bg-slate-900 border border-slate-800 rounded-2xl">Select product and slide price change to run simulation</div>;
  }

  const {
    product_id,
    original_price,
    new_price,
    price_change_pct,
    estimated_elasticity,
    elasticity_category,
    projected_quantity,
    demand_change_pct,
    original_revenue,
    projected_revenue,
    revenue_change_pct,
    projected_churn_impact,
    recommendation,
  } = simulationData;

  const recExplanations = {
    INCREASE_PRICE: "Model projection indicates price increase improves net revenue with acceptable churn impact.",
    DECREASE_PRICE: "Model projection indicates elastic demand where price reduction stimulates volume and raises net revenue.",
    MAINTAIN_PRICE: "Model projection indicates price adjustment produces negligible revenue benefit or net loss.",
    CAUTION: "Model projection indicates revenue gains are offset by significant customer churn risk spike.",
  };

  const recIcons = {
    INCREASE_PRICE: ShieldCheck,
    DECREASE_PRICE: TrendingDown,
    MAINTAIN_PRICE: HelpCircle,
    CAUTION: AlertTriangle,
  };

  const RecIcon = recIcons[recommendation] || HelpCircle;

  return (
    <div className="space-y-6">
      {/* Visual Relationship Flow Banner */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 shadow-lg hidden md:block">
        <div className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-3">Simulation Decision Flow Pipeline</div>
        <div className="grid grid-cols-4 gap-3 items-center text-xs text-center font-semibold">
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-slate-400 text-[10px] uppercase block mb-1">1. Price Shift</span>
            <span className={price_change_pct > 0 ? "text-rose-400 font-bold" : price_change_pct < 0 ? "text-emerald-400 font-bold" : "text-slate-300 font-bold"}>
              {price_change_pct > 0 ? `+${price_change_pct.toFixed(1)}%` : `${price_change_pct.toFixed(1)}%`}
            </span>
          </div>

          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-slate-400 text-[10px] uppercase block mb-1">2. Demand Shift</span>
            <span className={demand_change_pct >= 0 ? "text-emerald-400 font-bold" : "text-amber-400 font-bold"}>
              {demand_change_pct >= 0 ? `+${demand_change_pct.toFixed(1)}%` : `${demand_change_pct.toFixed(1)}%`}
            </span>
          </div>

          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800/80">
            <span className="text-slate-400 text-[10px] uppercase block mb-1">3. Net Revenue</span>
            <span className={revenue_change_pct >= 0 ? "text-emerald-400 font-bold" : "text-rose-400 font-bold"}>
              {revenue_change_pct >= 0 ? `+${revenue_change_pct.toFixed(2)}%` : `${revenue_change_pct.toFixed(2)}%`}
            </span>
          </div>

          <div className="p-3 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center gap-2">
            <Badge text={recommendation} />
          </div>
        </div>
      </div>

      {/* Strategic Recommendation Header Card */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-900/90 to-slate-900 border border-slate-800 rounded-2xl p-6 shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-4">
          <div className="p-3.5 rounded-2xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400 shrink-0 shadow-inner">
            <RecIcon className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">Model Decision Recommendation</span>
              <Badge text={recommendation} />
            </div>
            <p className="text-sm font-semibold text-slate-200 mt-1">
              {recExplanations[recommendation] || "Estimated scenario projection based on price elasticity & churn sensitivity models."}
            </p>
          </div>
        </div>
      </div>

      {/* Primary Simulation Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Pricing Impact */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <span className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-2">
              <DollarSign className="w-4 h-4 text-indigo-400" />
              Unit Pricing
            </span>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Baseline Price:</span>
              <span className="font-mono font-semibold text-slate-300">{formatCurrencyINR(original_price)}</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Simulated Price:</span>
              <span className="font-mono font-bold text-slate-100">{formatCurrencyINR(new_price)}</span>
            </div>
            <div className="flex justify-between text-xs pt-2 border-t border-slate-800/80">
              <span className="text-slate-400 font-semibold">Price Shift:</span>
              <span className={`font-mono font-bold ${price_change_pct > 0 ? "text-rose-400" : price_change_pct < 0 ? "text-emerald-400" : "text-slate-300"}`}>
                {price_change_pct > 0 ? `+${price_change_pct.toFixed(1)}%` : `${price_change_pct.toFixed(1)}%`}
              </span>
            </div>
          </div>
        </div>

        {/* Demand Impact */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <span className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-2">
              <Package className="w-4 h-4 text-indigo-400" />
              Quantity & Demand
            </span>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Elasticity (E):</span>
              <span className="font-mono font-semibold text-indigo-400">{estimated_elasticity.toFixed(4)} ({elasticity_category})</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Projected Quantity:</span>
              <span className="font-mono font-bold text-slate-100">{projected_quantity.toLocaleString("en-IN")} units</span>
            </div>
            <div className="flex justify-between text-xs pt-2 border-t border-slate-800/80">
              <span className="text-slate-400 font-semibold">Demand Change:</span>
              <span className={`font-mono font-bold ${demand_change_pct >= 0 ? "text-emerald-400" : "text-amber-400"}`}>
                {demand_change_pct >= 0 ? `+${demand_change_pct.toFixed(2)}%` : `${demand_change_pct.toFixed(2)}%`}
              </span>
            </div>
          </div>
        </div>

        {/* Revenue Impact */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <span className="text-xs font-bold text-slate-400 uppercase tracking-wider flex items-center gap-2">
              <Activity className="w-4 h-4 text-indigo-400" />
              Projected Revenue
            </span>
          </div>
          <div className="space-y-2">
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Baseline Revenue:</span>
              <span className="font-mono font-semibold text-slate-300">{formatCurrencyINR(original_revenue)}</span>
            </div>
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Simulated Revenue:</span>
              <span className="font-mono font-bold text-slate-100">{formatCurrencyINR(projected_revenue)}</span>
            </div>
            <div className="flex justify-between text-xs pt-2 border-t border-slate-800/80">
              <span className="text-slate-400 font-semibold">Revenue Impact:</span>
              <span className={`font-mono font-bold ${revenue_change_pct >= 0 ? "text-emerald-400" : "text-rose-400"}`}>
                {revenue_change_pct >= 0 ? `+${revenue_change_pct.toFixed(2)}%` : `${revenue_change_pct.toFixed(2)}%`}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Projected Churn Sensitivity Impact */}
      {projected_churn_impact && (
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-4">
          <h4 className="text-xs font-bold text-slate-400 uppercase tracking-wider">Projected Customer Churn Risk Shift</h4>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80">
              <p className="text-slate-400 text-[11px] font-medium">Baseline Churn Rate</p>
              <p className="text-xl font-bold font-mono text-slate-100 mt-1">
                {formatPercent(projected_churn_impact.baseline_predicted_churn_rate)}
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80">
              <p className="text-slate-400 text-[11px] font-medium">Simulated Churn Rate</p>
              <p className="text-xl font-bold font-mono text-slate-100 mt-1">
                {formatPercent(projected_churn_impact.simulated_predicted_churn_rate)}
              </p>
            </div>

            <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80">
              <p className="text-slate-400 text-[11px] font-medium">Net Shift</p>
              <p className={`text-xl font-bold font-mono mt-1 ${
                projected_churn_impact.net_churn_rate_change_pct_points > 0 ? "text-rose-400" : "text-emerald-400"
              }`}>
                {projected_churn_impact.net_churn_rate_change_pct_points > 0
                  ? `+${projected_churn_impact.net_churn_rate_change_pct_points.toFixed(2)} pts`
                  : `${projected_churn_impact.net_churn_rate_change_pct_points.toFixed(2)} pts`}
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
