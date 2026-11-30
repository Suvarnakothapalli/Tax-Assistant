import React from "react";
import { AlertTriangle } from "lucide-react";
import { Link } from "react-router-dom";

export default function RuleNoticeBanner({ financialYear, notice }) {
  if (!notice) return null;
  return (
    <div className="rounded-2xl border border-amber-300 bg-amber-50/90 p-5 text-amber-950 shadow-sm">
      <div className="flex items-start gap-3.5">
        <AlertTriangle className="mt-0.5 h-6 w-6 shrink-0 text-amber-600" />
        <div className="flex-1">
          <h3 className="text-sm font-bold text-amber-900">
            Unverified / Unconfigured Tax Rules for {financialYear}
          </h3>
          <p className="mt-1 text-sm leading-relaxed text-amber-800">{notice}</p>
          <div className="mt-3 flex flex-wrap gap-3">
            <Link
              to="/app/settings"
              className="inline-flex items-center rounded-xl bg-amber-900 px-3.5 py-2 text-xs font-semibold text-white hover:bg-amber-950"
            >
              Switch Financial Year in Settings
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
