import React from "react";
import { LayoutDashboard, Users, TrendingUp, Sliders, Activity, X } from "lucide-react";

export default function Sidebar({ currentPath, onNavigate, isOpen, onClose }) {
  const navItems = [
    { label: "Overview", path: "/", icon: LayoutDashboard },
    { label: "Churn Analysis", path: "/churn-analysis", icon: Users },
    { label: "Price Elasticity", path: "/price-elasticity", icon: TrendingUp },
    { label: "Pricing Simulator", path: "/pricing-simulator", icon: Sliders },
  ];

  return (
    <>
      {/* Mobile Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-950/80 backdrop-blur-sm lg:hidden transition-opacity"
          onClick={onClose}
        />
      )}

      {/* Sidebar Container */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-50 w-72 bg-slate-900/95 border-r border-slate-800/90 flex flex-col transition-transform duration-300 backdrop-blur-md lg:translate-x-0 ${
          isOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        {/* Sidebar Header */}
        <div className="h-16 px-6 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-indigo-500/10 border border-indigo-500/20 text-indigo-400">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xs font-extrabold text-slate-100 uppercase tracking-wider leading-tight">Churn & Elasticity</h1>
              <p className="text-[10px] text-slate-400 font-semibold tracking-wide">Decision Engine</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-200 hover:bg-slate-800 lg:hidden"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Navigation Items */}
        <nav className="flex-1 px-4 py-6 space-y-1 overflow-y-auto">
          <div className="px-3 pb-3 text-[10px] font-bold text-slate-500 tracking-widest uppercase">
            Analytics Platform
          </div>
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentPath === item.path;
            return (
              <button
                key={item.path}
                onClick={() => {
                  onNavigate(item.path);
                  if (onClose) onClose();
                }}
                className={`w-full flex items-center gap-3.5 px-3.5 py-2.5 rounded-xl text-xs font-semibold transition-all ${
                  isActive
                    ? "bg-indigo-600/15 text-indigo-300 border-l-2 border-indigo-400 shadow-sm"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/60"
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? "text-indigo-400" : "text-slate-400"}`} />
                <span className="tracking-wide">{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Footer info */}
        <div className="p-4 border-t border-slate-800/80 bg-slate-950/40">
          <div className="px-3 py-2 rounded-xl bg-slate-900 border border-slate-800 text-[11px] text-slate-400 flex items-center justify-between">
            <span className="font-medium">Environment</span>
            <span className="font-mono text-emerald-400 font-bold uppercase text-[10px] tracking-wider">Production</span>
          </div>
        </div>
      </aside>
    </>
  );
}
