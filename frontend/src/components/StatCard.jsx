import React from "react";

export default function StatCard({ title, value, subtitle, icon: Icon, accent = "indigo", badge }) {
  const accents = {
    indigo: "bg-indigo-50 text-indigo-600",
    navy: "bg-slate-100 text-navy-700",
    emerald: "bg-emerald-50 text-emerald-600",
    amber: "bg-amber-50 text-amber-600",
  };

  return (
    <div className="card-surface p-5 transition hover:border-indigo-200">
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</p>
          <p className="mt-2 font-display text-2xl font-bold text-slate-900 tabular-nums">{value}</p>
        </div>
        {Icon && (
          <div className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl ${accents[accent] || accents.indigo}`}>
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
      {(subtitle || badge) && (
        <div className="mt-3 flex items-center justify-between gap-2 text-xs text-slate-500">
          <span>{subtitle}</span>
          {badge}
        </div>
      )}
    </div>
  );
}
