import React from "react";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from "recharts";
import { formatNumber, formatPercent } from "../../utils/formatters";

export default function ChurnDonutChart({ data }) {
  if (!data || !data.risk_category_distribution) {
    return <div className="h-64 flex items-center justify-center text-slate-500 text-sm bg-slate-900/80 border border-slate-800 rounded-2xl">No churn data available</div>;
  }

  const chartData = data.risk_category_distribution.map((item) => ({
    name: `${item.category} Risk`,
    value: item.count,
    percentage: item.percentage,
  }));

  const COLORS = {
    "LOW Risk": "#10b981",
    "MEDIUM Risk": "#f59e0b",
    "HIGH Risk": "#f43f5e",
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm">
      <div className="border-b border-slate-800/80 pb-3 mb-4">
        <h3 className="text-base font-bold text-slate-100">Churn Risk Category Breakdown</h3>
        <p className="text-xs text-slate-400 mt-0.5">Distribution of active customer base by predicted churn probability</p>
      </div>

      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={90}
              paddingAngle={5}
              dataKey="value"
            >
              {chartData.map((entry) => (
                <Cell key={entry.name} fill={COLORS[entry.name] || "#6366f1"} stroke="#0f172a" strokeWidth={2} />
              ))}
            </Pie>
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const item = payload[0].payload;
                  return (
                    <div className="bg-slate-950/95 border border-slate-800 p-3 rounded-xl shadow-2xl backdrop-blur-md text-xs space-y-1">
                      <p className="font-bold text-slate-100">{item.name}</p>
                      <p className="text-slate-300">Customers: <span className="font-mono font-bold text-slate-100">{formatNumber(item.value)}</span></p>
                      <p className="text-indigo-400 font-semibold">Share: <span className="font-mono">{formatPercent(item.percentage)}</span></p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Legend
              formatter={(value) => <span className="text-xs font-semibold text-slate-300">{value}</span>}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
