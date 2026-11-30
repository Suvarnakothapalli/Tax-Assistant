import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Lightbulb, Sparkles } from "lucide-react";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import RuleNoticeBanner from "../components/RuleNoticeBanner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatINR } from "../utils/formatters";

export default function OpportunitiesPage() {
  const { selectedFY, showToast } = useAuth();
  const [opportunities, setOpportunities] = useState([]);
  const [comparison, setComparison] = useState(null);
  const [ruleNotice, setRuleNotice] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    setRuleNotice("");
    api
      .getOpportunities(selectedFY)
      .then((res) => {
        setOpportunities(res.opportunities || []);
        setComparison(res.comparison);
      })
      .catch((err) => {
        if (err.payload?.unconfigured_fy) {
          setRuleNotice(err.payload.notice);
        } else {
          showToast(err.message || "Failed to load recommendations.", "error");
        }
      })
      .finally(() => setLoading(false));
  }, [selectedFY, showToast]);

  if (loading) return <LoadingSpinner label="Analyzing tax-saving opportunities..." />;

  const priorityColors = {
    High: "bg-indigo-50 text-indigo-700 ring-indigo-200",
    Medium: "bg-sky-50 text-sky-700 ring-sky-200",
    Low: "bg-slate-100 text-slate-600 ring-slate-200",
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">
            Tax-Saving Opportunities ({selectedFY})
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Actionable recommendations derived deterministically from your entered income, deductions, and {selectedFY} rules.
          </p>
        </div>
        <Link to="/app/deductions" className="btn-secondary">
          Update Deductions
        </Link>
      </div>

      {ruleNotice && <RuleNoticeBanner financialYear={selectedFY} notice={ruleNotice} />}

      {!ruleNotice && opportunities.length === 0 ? (
        <EmptyState
          icon={Lightbulb}
          title="No tax-saving opportunities identified yet"
          description="Enter your salary, rent, or investment income first so the rule engine can evaluate unused deductions and regime savings."
          actionLabel="Enter Income Details"
          actionTo="/app/income"
        />
      ) : null}

      {comparison && opportunities.length > 0 && (
        <div className="grid gap-4">
          {opportunities.map((opp) => (
            <div key={opp.id} className="card-surface p-6 transition hover:border-indigo-200">
              <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
                <div className="space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold ring-1 ${
                        priorityColors[opp.priority] || priorityColors.Low
                      }`}
                    >
                      {opp.priority} Priority
                    </span>
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[11px] font-semibold text-slate-700">
                      Section {opp.section}
                    </span>
                    <span className="rounded-full bg-indigo-50 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-700">
                      {opp.applicable_regime}
                    </span>
                  </div>
                  <h2 className="font-display text-lg font-bold text-navy-900">{opp.title}</h2>
                </div>

                {opp.savings_calculable && opp.estimated_savings > 0 ? (
                  <div className="shrink-0 rounded-xl border border-emerald-200 bg-emerald-50 px-4 py-2 text-right">
                    <p className="text-[10px] font-bold uppercase tracking-wider text-emerald-700">
                      Est. Calculable Savings
                    </p>
                    <p className="font-display text-lg font-extrabold text-emerald-800 tabular-nums">
                      {formatINR(opp.estimated_savings)}
                    </p>
                  </div>
                ) : (
                  <div className="shrink-0 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2 text-xs font-medium text-slate-600">
                    Advisory (Depends on additional inputs)
                  </div>
                )}
              </div>

              <p className="mt-3 text-sm leading-relaxed text-slate-600">{opp.reason}</p>
            </div>
          ))}
        </div>
      )}

      <div className="rounded-2xl border border-indigo-100 bg-indigo-50/50 p-4 text-xs text-slate-600">
        <Sparkles className="mr-1.5 inline h-4 w-4 text-indigo-600" />
        Want a conversational walkthrough of these recommendations? Ask the{" "}
        <Link to="/app/advisor" className="font-semibold text-indigo-700 underline">
          AI Tax Advisor
        </Link>
        .
      </div>
    </div>
  );
}
