import React, { useCallback, useEffect, useState } from "react";
import { Calculator, CheckCircle2, Play } from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import RegimeBadge from "../components/RegimeBadge";
import RuleNoticeBanner from "../components/RuleNoticeBanner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatINR, formatPercent } from "../utils/formatters";

function SlabTable({ title, result }) {
  return (
    <div className="card-surface overflow-hidden">
      <div className="flex items-center justify-between border-b border-slate-100 bg-slate-50/70 px-5 py-4">
        <div>
          <h3 className="font-display text-base font-bold text-navy-900">{title}</h3>
          <p className="text-xs text-slate-500">
            Taxable Income: <strong className="text-slate-800">{formatINR(result.total_taxable_income)}</strong>
          </p>
        </div>
        <div className="text-right">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">Total Tax</p>
          <p className="font-display text-xl font-bold text-indigo-700 tabular-nums">
            {formatINR(result.total_tax)}
          </p>
        </div>
      </div>

      <div className="overflow-x-auto p-5">
        <table className="w-full text-left text-xs sm:text-sm">
          <thead>
            <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
              <th className="pb-2 font-semibold">Income Slab</th>
              <th className="pb-2 text-right font-semibold">Rate</th>
              <th className="pb-2 text-right font-semibold">Taxable</th>
              <th className="pb-2 text-right font-semibold">Tax</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {result.slab_breakdown.map((s, idx) => (
              <tr key={idx}>
                <td className="py-2.5 text-slate-700 tabular-nums">
                  {formatINR(s.min)} – {s.max ? formatINR(s.max) : "Above"}
                </td>
                <td className="py-2.5 text-right font-medium text-slate-600">{Math.round(s.rate * 100)}%</td>
                <td className="py-2.5 text-right text-slate-700 tabular-nums">{formatINR(s.taxable_amount)}</td>
                <td className="py-2.5 text-right font-semibold text-slate-900 tabular-nums">{formatINR(s.tax)}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className="mt-4 space-y-2 border-t border-slate-200 pt-4 text-xs sm:text-sm">
          <div className="flex justify-between text-slate-600">
            <span>Special-Rate Capital Gains Tax</span>
            <span className="font-semibold text-slate-900 tabular-nums">{formatINR(result.special_cg_tax)}</span>
          </div>
          <div className="flex justify-between text-slate-600">
            <span>Section 87A Rebate &amp; Marginal Relief</span>
            <span className="font-semibold text-emerald-700 tabular-nums">
              - {formatINR(result.rebate_87a + result.marginal_relief_87a)}
            </span>
          </div>
          <div className="flex justify-between text-slate-600">
            <span>Surcharge</span>
            <span className="font-semibold text-slate-900 tabular-nums">{formatINR(result.surcharge)}</span>
          </div>
          <div className="flex justify-between text-slate-600">
            <span>Tax Before Cess</span>
            <span className="font-semibold text-slate-900 tabular-nums">{formatINR(result.tax_before_cess)}</span>
          </div>
          <div className="flex justify-between text-slate-600">
            <span>Health &amp; Education Cess (4%)</span>
            <span className="font-semibold text-slate-900 tabular-nums">{formatINR(result.cess)}</span>
          </div>
          <div className="flex justify-between border-t border-slate-200 pt-2 font-bold text-navy-900">
            <span>Total Estimated Tax (Eff. {formatPercent(result.effective_tax_rate)})</span>
            <span className="tabular-nums">{formatINR(result.total_tax)}</span>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function CalculatorPage() {
  const { selectedFY, showToast } = useAuth();
  const [label, setLabel] = useState("");
  const [result, setResult] = useState(null);
  const [ruleNotice, setRuleNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  const loadComparison = useCallback(async () => {
    setLoading(true);
    setRuleNotice("");
    try {
      const res = await api.compareTax(selectedFY);
      setResult(res.comparison);
    } catch (err) {
      if (err.payload?.unconfigured_fy) {
        setRuleNotice(err.payload.notice);
        setResult(null);
      } else {
        showToast(err.message || "Could not load tax calculation.", "error");
      }
    } finally {
      setLoading(false);
    }
  }, [selectedFY, showToast]);

  useEffect(() => {
    loadComparison();
  }, [loadComparison]);

  const handleComputeAndSave = async () => {
    setRunning(true);
    setRuleNotice("");
    try {
      const res = await api.calculateTax({
        financial_year: selectedFY,
        save_history: true,
        persist: true,
        label: label.trim() || `${selectedFY} Tax Computation`,
      });
      setResult(res.comparison);
      setLabel("");
      showToast("Tax calculated & saved to Calculation History.");
    } catch (err) {
      if (err.payload?.unconfigured_fy) {
        setRuleNotice(err.payload.notice);
      } else {
        showToast(err.message || "Tax calculation failed.", "error");
      }
    } finally {
      setRunning(false);
    }
  };

  if (loading) return <LoadingSpinner label={`Computing ${selectedFY} tax slabs...`} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">
            Deterministic Tax Calculator ({selectedFY})
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Uses your saved income &amp; deductions against verified {selectedFY} statutory slab rules.
          </p>
        </div>
      </div>

      {ruleNotice && <RuleNoticeBanner financialYear={selectedFY} notice={ruleNotice} />}

      {!ruleNotice && (
        <div className="card-surface flex flex-col gap-3 p-5 sm:flex-row sm:items-center">
          <div className="flex-1">
            <label className="mb-1 block text-xs font-semibold uppercase tracking-wider text-slate-500">
              Snapshot Label (for History)
            </label>
            <input
              type="text"
              value={label}
              onChange={(e) => setLabel(e.target.value)}
              placeholder={`e.g., ${selectedFY} Q4 Projection`}
              className="input-field"
            />
          </div>
          <button
            onClick={handleComputeAndSave}
            disabled={running}
            className="btn-primary self-end py-2.5 sm:mt-5"
          >
            <Play className="h-4 w-4" />
            {running ? "Computing..." : "Calculate & Save to History"}
          </button>
        </div>
      )}

      {result && (
        <>
          <div className="rounded-2xl bg-gradient-to-r from-navy-900 to-indigo-800 p-6 text-white shadow-lg">
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
              <div>
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-indigo-200">
                  <CheckCircle2 className="h-4 w-4 text-emerald-300" />
                  {result.financial_year} ({result.assessment_year}) • Verified Rule Engine
                </div>
                <h2 className="mt-1.5 font-display text-xl font-bold">
                  Recommended: {result.recommended_label}
                </h2>
                <p className="mt-1 text-xs text-slate-300">{result.rules_notes}</p>
              </div>
              <div className="rounded-xl bg-white/10 px-5 py-3 text-right backdrop-blur-sm">
                <p className="text-xs text-indigo-200">Potential Tax Savings</p>
                <p className="font-display text-2xl font-extrabold text-emerald-300 tabular-nums">
                  {formatINR(result.potential_savings)}
                </p>
                <div className="mt-1 flex justify-end">
                  <RegimeBadge regime={result.recommended_regime} />
                </div>
              </div>
            </div>
          </div>

          <div className="grid gap-6 lg:grid-cols-2">
            <SlabTable title="New Tax Regime (u/s 115BAC)" result={result.new_regime} />
            <SlabTable title="Old Tax Regime" result={result.old_regime} />
          </div>
        </>
      )}
    </div>
  );
}
