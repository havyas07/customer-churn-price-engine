import React from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, ReferenceLine, Cell } from "recharts";

export default function ElasticityBarChart({ data }) {
  if (!data || data.length === 0) {
    return <div className="h-64 flex items-center justify-center text-slate-500 text-sm bg-slate-900/80 border border-slate-800 rounded-2xl">No price elasticity data</div>;
  }

  const chartData = data.slice(0, 15).map((item) => ({
    product_id: item.product_id,
    elasticity: item.estimated_elasticity,
    category: item.elasticity_category,
    product_category: item.product_category,
  }));

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 shadow-lg backdrop-blur-sm">
      <div className="border-b border-slate-800/80 pb-3 mb-4">
        <h3 className="text-base font-bold text-slate-100">Product Price Elasticity (E)</h3>
        <p className="text-xs text-slate-400 mt-0.5">Percentage change in demand per 1% price increase (E &lt; 0 denotes normal price elasticity)</p>
      </div>

      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={chartData} margin={{ top: 20, right: 30, left: 10, bottom: 20 }}>
            <XAxis dataKey="product_id" tick={{ fill: "#94a3b8", fontSize: 10 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: "#94a3b8", fontSize: 11 }} domain={[-3, 0]} axisLine={false} tickLine={false} />
            <ReferenceLine y={0} stroke="#64748b" strokeWidth={2} />
            <ReferenceLine y={-1} stroke="#f59e0b" strokeDasharray="3 3" label={{ value: "Unit Elastic (E = -1.0)", fill: "#f59e0b", fontSize: 10 }} />
            <Tooltip
              content={({ active, payload }) => {
                if (active && payload && payload.length) {
                  const d = payload[0].payload;
                  return (
                    <div className="bg-slate-950/95 border border-slate-800 p-3 rounded-xl shadow-2xl backdrop-blur-md text-xs space-y-1">
                      <p className="font-bold text-slate-100">{d.product_id} ({d.product_category})</p>
                      <p className="text-indigo-400 font-semibold">Elasticity: <span className="font-mono">{d.elasticity.toFixed(4)}</span></p>
                      <p className="text-slate-300">Classification: {d.category}</p>
                    </div>
                  );
                }
                return null;
              }}
            />
            <Bar dataKey="elasticity" radius={[4, 4, 0, 0]}>
              {chartData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={entry.category === "Elastic" ? "#f43f5e" : "#6366f1"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
