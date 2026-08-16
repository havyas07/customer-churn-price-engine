import React, { useState } from "react";
import Badge from "../ui/Badge";
import { formatCurrencyINR, formatPercent } from "../../utils/formatters";
import { Search, ChevronLeft, ChevronRight } from "lucide-react";

export default function HighRiskTable({ data, total, page, size, onPageChange, minRisk, onMinRiskChange }) {
  const [searchTerm, setSearchTerm] = useState("");

  const items = data || [];
  const filteredItems = items.filter((item) =>
    item.customer_id.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const totalPages = Math.ceil(total / size) || 1;

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-4">
        <div>
          <h3 className="text-base font-bold text-slate-100">High-Risk Customer Action Table</h3>
          <p className="text-xs text-slate-400 mt-0.5">Customers prioritized by predicted churn probability</p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          {/* Search Input */}
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
            <input
              type="text"
              placeholder="Search Customer ID..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="pl-9 pr-4 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all font-mono"
            />
          </div>

          {/* Risk Level Filter */}
          <select
            value={minRisk}
            onChange={(e) => onMinRiskChange(e.target.value)}
            className="px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-xs text-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500/30 focus:border-indigo-500 transition-all cursor-pointer font-medium"
          >
            <option value="HIGH">High Risk Only</option>
            <option value="MEDIUM">High & Medium Risk</option>
          </select>
        </div>
      </div>

      {/* Table Container */}
      <div className="overflow-x-auto rounded-xl border border-slate-800/80 shadow-inner">
        <table className="w-full text-left text-xs text-slate-300">
          <thead className="bg-slate-950/80 text-slate-400 uppercase font-bold text-[10px] tracking-wider border-b border-slate-800">
            <tr>
              <th className="px-4 py-3.5">Customer ID</th>
              <th className="px-4 py-3.5">Risk Tier</th>
              <th className="px-4 py-3.5">Churn Probability</th>
              <th className="px-4 py-3.5">Contract</th>
              <th className="px-4 py-3.5">Monthly Charges</th>
              <th className="px-4 py-3.5">Total Spend</th>
              <th className="px-4 py-3.5">Inactivity</th>
              <th className="px-4 py-3.5">Tickets</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-medium">
            {filteredItems.length > 0 ? (
              filteredItems.map((cust) => (
                <tr key={cust.customer_id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="px-4 py-3.5 font-mono text-indigo-400 font-bold">{cust.customer_id}</td>
                  <td className="px-4 py-3.5">
                    <Badge text={cust.risk_category} />
                  </td>
                  <td className="px-4 py-3.5 font-mono font-bold text-slate-100">{formatPercent(cust.churn_probability)}</td>
                  <td className="px-4 py-3.5">{cust.contract_type}</td>
                  <td className="px-4 py-3.5 font-mono">{formatCurrencyINR(cust.monthly_charges)}</td>
                  <td className="px-4 py-3.5 font-mono">{formatCurrencyINR(cust.total_spend)}</td>
                  <td className="px-4 py-3.5 text-slate-400">{cust.last_transaction_days_ago} days ago</td>
                  <td className="px-4 py-3.5 font-mono font-bold text-amber-400">{cust.support_tickets_raised}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan={8} className="px-4 py-8 text-center text-slate-500 font-medium">
                  No high-risk customer records found matching active filter.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {/* Pagination Footer */}
      <div className="flex items-center justify-between pt-2 text-xs text-slate-400">
        <span>
          Showing page <strong className="text-slate-200 font-mono">{page}</strong> of <strong className="text-slate-200 font-mono">{totalPages}</strong> ({total} total records)
        </span>
        <div className="flex items-center gap-2">
          <button
            onClick={() => onPageChange(page - 1)}
            disabled={page <= 1}
            className="p-1.5 rounded-xl bg-slate-950 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button
            onClick={() => onPageChange(page + 1)}
            disabled={page >= totalPages}
            className="p-1.5 rounded-xl bg-slate-950 border border-slate-800 hover:bg-slate-800 text-slate-300 disabled:opacity-40 disabled:cursor-not-allowed transition-all"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
