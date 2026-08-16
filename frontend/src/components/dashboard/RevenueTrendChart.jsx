import React from "react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { formatCurrencyINR } from "../../utils/formatters";

export default function RevenueTrendChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="h-64 flex items-center justify-center text-slate-500 text-sm bg-slate-900/80 border border-slate-800 rounded-2xl">No revenue trend data</div>;
  }

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm">
      <div className="border-b border-slate-800/80 pb-3 mb-4">
        <h3 className="text-base font-bold text-slate-100">Monthly Gross Revenue Trend</h3>
        <p className="text-xs text-slate-400 mt-0.5">12-Month historical transaction performance log</p>
      </div>

      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 10, right: 30, left: 10, bottom: 0 }}>
            <defs>
              <linearGradient id="revenueGrad" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.4} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0.0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" opacity={0.8} />
            <XAxis dataKey="year_month" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
            <YAxis tickFormatter={(v) => `₹${(v / 10000000).toFixed(0)}Cr`} tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const d = payload[0].payload;
                  return (
                    <div className="bg-slate-950/95 border border-slate-800 p-3 rounded-xl shadow-2xl backdrop-blur-md text-xs space-y-1">
                      <p className="font-bold text-slate-100">Month: {d.year_month}</p>
                      <p className="text-indigo-400 font-semibold">Revenue: <span className="font-mono">{formatCurrencyINR(d.monthly_revenue)}</span></p>
                      <p className="text-slate-400">Transactions: <span className="font-mono">{d.total_txns.toLocaleString("en-IN")}</span></p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Area type="monotone" dataKey="monthly_revenue" stroke="#6366f1" strokeWidth={3} fillOpacity={1} fill="url(#revenueGrad)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
