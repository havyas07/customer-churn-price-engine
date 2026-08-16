import React, { useState, useEffect, useRef } from "react";
import { Sliders, RefreshCw, Layers } from "lucide-react";

export default function PricingSlider({ products, selectedProduct, onProductChange, priceChangePct, onPriceChange, loading }) {
  const [localPriceChange, setLocalPriceChange] = useState(priceChangePct);
  const debounceTimerRef = useRef(null);

  useEffect(() => {
    setLocalPriceChange(priceChangePct);
  }, [priceChangePct, selectedProduct]);

  const handleSliderChange = (e) => {
    const val = parseFloat(e.target.value);
    setLocalPriceChange(val);

    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }

    debounceTimerRef.current = setTimeout(() => {
      onPriceChange(val);
    }, 300);
  };

  return (
    <div className="bg-gradient-to-b from-slate-900/90 via-slate-900/80 to-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6 backdrop-blur-md">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800/80 pb-4">
        <div>
          <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
            <Sliders className="w-5 h-5 text-indigo-400" />
            Pricing Scenario Simulation Controls
          </h3>
          <p className="text-xs text-slate-400 mt-0.5">Adjust proposed price change slider to forecast real-time demand, revenue & churn impact</p>
        </div>
        {loading && (
          <span className="flex items-center gap-1.5 text-xs text-indigo-400 font-semibold animate-pulse bg-indigo-500/10 px-3 py-1 rounded-full border border-indigo-500/20 w-fit">
            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
            Calculating ML Projection...
          </span>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Product Selector */}
        <div className="space-y-2">
          <label className="flex items-center gap-2 text-xs font-semibold text-slate-300">
            <Layers className="w-3.5 h-3.5 text-indigo-400" />
            Select Catalog Product SKU
          </label>
          <select
            value={selectedProduct || ""}
            onChange={(e) => onProductChange(e.target.value)}
            className="w-full px-4 py-3 rounded-xl bg-slate-950 border border-slate-800 text-sm text-slate-100 font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all cursor-pointer"
          >
            {(products || []).map((p) => (
              <option key={p.product_id} value={p.product_id}>
                {p.product_id} — {p.product_category} ({p.elasticity_category}, Base: ₹{p.base_price})
              </option>
            ))}
          </select>
        </div>

        {/* Price Change Slider */}
        <div className="space-y-3">
          <div className="flex items-center justify-between text-xs font-semibold">
            <span className="text-slate-300">Proposed Price Adjustment</span>
            <div className={`px-3 py-1 rounded-lg border font-mono text-sm font-bold ${
              localPriceChange > 0
                ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                : localPriceChange < 0
                ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                : "bg-slate-800 text-slate-300 border-slate-700"
            }`}>
              {localPriceChange > 0 ? `+${localPriceChange.toFixed(1)}%` : `${localPriceChange.toFixed(1)}%`}
            </div>
          </div>

          <div className="pt-2">
            <input
              type="range"
              min="-30"
              max="30"
              step="0.5"
              value={localPriceChange}
              onChange={handleSliderChange}
              className="w-full h-2.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-indigo-500 border border-slate-800"
            />
          </div>

          <div className="flex justify-between text-[11px] text-slate-400 font-semibold px-0.5">
            <span className="text-emerald-400">-30.0% (Max Discount)</span>
            <span className="text-slate-400">0.0% (Baseline)</span>
            <span className="text-rose-400">+30.0% (Max Increase)</span>
          </div>
        </div>
      </div>
    </div>
  );
}
