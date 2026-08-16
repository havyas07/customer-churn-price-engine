import React from "react";

export default function KPICard({ label, value, icon: Icon, subtitle, color = "indigo" }) {
  const colorMap = {
    indigo: {
      icon: "text-indigo-400 bg-indigo-500/10 border-indigo-500/20",
      accent: "from-indigo-500/10 to-transparent",
    },
    emerald: {
      icon: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20",
      accent: "from-emerald-500/10 to-transparent",
    },
    rose: {
      icon: "text-rose-400 bg-rose-500/10 border-rose-500/20",
      accent: "from-rose-500/10 to-transparent",
    },
    amber: {
      icon: "text-amber-400 bg-amber-500/10 border-amber-500/20",
      accent: "from-amber-500/10 to-transparent",
    },
    purple: {
      icon: "text-purple-400 bg-purple-500/10 border-purple-500/20",
      accent: "from-purple-500/10 to-transparent",
    },
    cyan: {
      icon: "text-cyan-400 bg-cyan-500/10 border-cyan-500/20",
      accent: "from-cyan-500/10 to-transparent",
    },
  };

  const scheme = colorMap[color] || colorMap.indigo;

  return (
    <div className="relative group bg-gradient-to-b from-slate-900/90 via-slate-900/70 to-slate-900/90 border border-slate-800/80 hover:border-slate-700 rounded-2xl p-5 shadow-lg backdrop-blur-md transition-all duration-200 flex flex-col justify-between h-full overflow-hidden">
      {/* Top Accent Gradient overlay on hover */}
      <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${scheme.accent} opacity-0 group-hover:opacity-100 transition-opacity duration-200`} />

      <div>
        <div className="flex items-center justify-between gap-2">
          <span className="text-[11px] font-bold text-slate-400 tracking-wider uppercase truncate">{label}</span>
          {Icon && (
            <div className={`p-2 rounded-xl border shadow-inner shrink-0 ${scheme.icon}`}>
              <Icon className="w-4 h-4" />
            </div>
          )}
        </div>

        <div className="mt-3">
          <div className="text-2xl font-black text-slate-50 font-mono tracking-tight leading-none">{value}</div>
        </div>
      </div>

      {subtitle && (
        <p className="mt-3 text-[11px] text-slate-400 leading-normal border-t border-slate-800/50 pt-2 font-medium truncate">
          {subtitle}
        </p>
      )}
    </div>
  );
}
