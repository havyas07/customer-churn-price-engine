import React, { useState } from "react";
import Badge from "../ui/Badge";
import { formatCurrencyINR, formatNumber } from "../../utils/formatters";
import { Search } from "lucide-react";

export default function ProductElasticityTable({ data, selectedCategory, onCategoryChange, selectedElasticity, onElasticityChange }) {
  const [searchTerm, setSearchTerm] = useState("");

  const items = data || [];
  const filteredItems = items.filter((item) =>
    item.product_id.toLowerCase().includes(searchTerm.toLowerCase()) ||
    item.product_category.toLowerCase().includes(searchTerm.toLowerCase())
  );

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h3 className="text-base font-bold text-slate-100">Product Elasticity Catalog</h3>
          <p className="text-xs text-slate-400 mt-0.5">Omitted ground-truth elasticity parameters; exposes OLS elasticity metrics</p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Search Input */}
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search Product ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-9 pr-4 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-mono transition-all"
            />
          </div>

          {/* Category Filter */}
          <select
            value={selectedCategory}
            onChange={(e) => onCategoryChange(e.target.value)}
            className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-medium transition-all cursor-pointer"
          >
            <option value="">All Categories</option>
            <option value="Electronics">Electronics</option>
            <option value="SaaS">SaaS</option>
            <option value="Apparel">Apparel</option>
            <option value="Home & Kitchen">Home & Kitchen</option>
            <option value="Fitness">Fitness</option>
          </select>

          {/* Elasticity Filter */}
          <select
            value={selectedElasticity}
            onChange={(e) => onElasticityChange(e.target.value)}
            className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 font-medium transition-all cursor-pointer"
          >
            <option value="">All Elasticities</option>
            <option value="Elastic">Elastic (E &lt; -1)</option>
            <option value="Inelastic">Inelastic (E &gt; -1)</option>
            <option value="Unit Elastic">Unit Elastic (E ≈ -1)</option>
          </select>
        </div>
      </div>

      {/* Table Container */}
      <div className="overflow-x-auto rounded-xl border border-slate-800/80 shadow-inner">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-slate-950/80 text-slate-400 uppercase font-bold text-[10px] tracking-wider border-b border-slate-800">
            <tr>
              <th className="px-4 py-3.5">Product ID</th>
              <th className="px-4 py-3.5">Category</th>
              <th className="px-4 py-3.5">Base Price</th>
              <th className="px-4 py-3.5">Base Demand</th>
              <th className="px-4 py-3.5">Estimated Elasticity (OLS)</th>
              <th className="px-4 py-3.5">Elasticity Tier</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-medium">
            {filteredItems.length > 0 ? (
              filteredItems.map((prod) => (
                <tr key={prod.product_id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="px-4 py-3.5 font-mono text-indigo-400 font-bold">{prod.product_id}</td>
                  <td className="px-4 py-3.5">{prod.product_category}</td>
                  <td className="px-4 py-3.5 font-mono">{formatCurrencyINR(prod.base_price)}</td>
                  <td className="px-4 py-3.5 font-mono">{formatNumber(prod.base_demand)} units</td>
                  <td className="px-4 py-3.5 font-mono font-bold text-slate-100">{prod.estimated_elasticity.toFixed(4)}</td>
                  <td className="px-4 py-3.5">
                    <Badge text={prod.elasticity_category} />
                  </td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={6} className="px-4 py-8 text-center text-slate-500 font-medium">
                  No products found matching active filters.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
