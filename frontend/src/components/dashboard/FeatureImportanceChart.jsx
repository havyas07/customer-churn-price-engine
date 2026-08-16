import React from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from "recharts";

export default function FeatureImportanceChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="h-64 flex items-center justify-center text-slate-500 text-sm bg-slate-900/80 border border-slate-800 rounded-2xl">No feature importance data</div>;
  }

  const chartData = data.map((item) => ({
    name: item.feature
      .replace(/_/g, " ")
      .replace(/\b\w/g, (l) => l.toUpperCase()),
    importance: item.importance,
    odds_ratio: item.odds_ratio,
  })).reverse();

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm">
      <div className="border-b border-slate-800/80 pb-3 mb-4">
        <h3 className="text-base font-bold text-slate-100">Top Churn Drivers (ML Feature Importance)</h3>
        <p className="text-xs text-slate-400 mt-0.5">Ranked customer behavior metrics driving predicted churn probability</p>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} layout="vertical" margin={{ top: 5, right: 30, left: 80, bottom: 5 }}>
            <XAxis type="number" tick={{ fill: "#94a3b8", fontSize: 11 }} axisLine={false} tickLine={false} />
            <YAxis type="category" dataKey="name" tick={{ fill: "#cbd5e1", fontSize: 11 }} width={120} axisLine={false} tickLine={false} />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const d = payload[0].payload;
                  return (
                    <div className="bg-slate-950/95 border border-slate-800 p-3 rounded-xl shadow-2xl backdrop-blur-md text-xs space-y-1">
                      <p className="font-bold text-slate-100">{d.name}</p>
                      <p className="text-indigo-400 font-semibold">Impact Weight: <span className="font-mono">{d.importance.toFixed(4)}</span></p>
                      {d.odds_ratio && <p className="text-slate-300">Odds Ratio: <span className="font-mono">{d.odds_ratio.toFixed(2)}x</span></p>}
                    </div>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="importance" radius={[0, 6, 6, 0]}>
              {chartData.map((_, index) => (
                <Cell key={`cell-${index}`} fill={index > chartData.length - 4 ? "#6366f1" : "#3b82f6"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
