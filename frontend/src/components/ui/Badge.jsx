import React from "react";

export default function Badge({ text, variant = "neutral" }) {
  const variantStyles = {
    LOW: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
    MEDIUM: "bg-amber-500/10 text-amber-400 border-amber-500/30",
    HIGH: "bg-rose-500/10 text-rose-400 border-rose-500/30",
    Elastic: "bg-indigo-500/10 text-indigo-400 border-indigo-500/30",
    Inelastic: "bg-purple-500/10 text-purple-400 border-purple-500/30",
    "Unit Elastic": "bg-cyan-500/10 text-cyan-400 border-cyan-500/30",
    INCREASE_PRICE: "bg-emerald-500/10 text-emerald-400 border-emerald-500/30",
    DECREASE_PRICE: "bg-indigo-500/10 text-indigo-400 border-indigo-500/30",
    MAINTAIN_PRICE: "bg-slate-800 text-slate-300 border-slate-700",
    CAUTION: "bg-rose-500/10 text-rose-400 border-rose-500/30",
    neutral: "bg-slate-800 text-slate-300 border-slate-700",
  };

  const style = variantStyles[variant] || variantStyles[text] || variantStyles.neutral;

  const dotColors = {
    LOW: "bg-emerald-400",
    MEDIUM: "bg-amber-400",
    HIGH: "bg-rose-400",
    Elastic: "bg-indigo-400",
    Inelastic: "bg-purple-400",
    "Unit Elastic": "bg-cyan-400",
    INCREASE_PRICE: "bg-emerald-400",
    DECREASE_PRICE: "bg-indigo-400",
    MAINTAIN_PRICE: "bg-slate-400",
    CAUTION: "bg-rose-400",
  };

  const dotColor = dotColors[variant] || dotColors[text];

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-semibold border tracking-wide uppercase text-[10px] ${style}`}>
      {dotColor && <span className={`w-1.5 h-1.5 rounded-full ${dotColor} shrink-0`} />}
      <span>{text}</span>
    </span>
  );
}
