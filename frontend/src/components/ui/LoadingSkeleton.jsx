import React from "react";

export function LoadingSkeleton({ height = "h-32", width = "w-full" }) {
  return (
    <div className={`animate-pulse bg-slate-800/60 rounded-xl border border-slate-700/50 ${height} ${width}`} />
  );
}

export function ErrorAlert({ message, onRetry }) {
  return (
    <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 flex items-center justify-between">
      <div className="flex items-center gap-3">
        <svg className="w-5 h-5 text-rose-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <p className="text-sm font-medium">{message || "Failed to load API data. Ensure backend is running."}</p>
      </div>
      {onRetry && (
        <button
          onClick={onRetry}
          className="px-3 py-1 text-xs font-semibold rounded-lg bg-rose-500/20 text-rose-200 hover:bg-rose-500/30 transition-colors"
        >
          Retry
        </button>
      )}
    </div>
  );
}
