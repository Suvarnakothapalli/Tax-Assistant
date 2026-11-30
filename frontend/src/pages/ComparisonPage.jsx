import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Award, FileText, GitCompare } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import LoadingSpinner from "../components/LoadingSpinner";
import RegimeBadge from "../components/RegimeBadge";
import RuleNoticeBanner from "../components/RuleNoticeBanner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatINR } from "../utils/formatters";

export default function ComparisonPage() {
  const { selectedFY, showToast } = useAuth();
  const [comparison, setComparison] = useState(null);
  const [ruleNotice, setRuleNotice] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    setRuleNotice("");
    api
      .compareTax(selectedFY)
      .then((res) => setComparison(res.comparison))
      .catch((err) => {
        if (err.payload?.unconfigured_fy) {
          setRuleNotice(err.payload.notice);
          setComparison(null);
        } else {
          showToast(err.message || "Failed to load regime comparison.", "error");
        }
      })
      .finally(() => setLoading(false));
  }, [selectedFY, showToast]);

  if (loading) return <LoadingSpinner label={`Comparing Old vs New Regime for ${selectedFY}...`} />;

  if (ruleNotice) {
    return (
      <div className="space-y-6">
        <h1 className="font-display text-2xl font-bold text-navy-900">
          Old vs New Tax Regime ({selectedFY})
        </h1>
        <RuleNoticeBanner financialYear={selectedFY} notice={ruleNotice} />
      </div>
    );
  }

  if (!comparison) return null;

  const oldR = comparison.old_regime;
  const newR = comparison.new_regime;

  const chartData = [
    {
      metric: "Deductions",
      "Old Regime": oldR.total_deductions,
      "New Regime": newR.total_deductions,
    },
    {
      metric: "Taxable Income",
      "Old Regime": oldR.total_taxable_income,
      "New Regime": newR.total_taxable_income,
    },
    {
      metric: "Total Tax",
      "Old Regime": oldR.total_tax,
      "New Regime": newR.total_tax,
    },
  ];

  const rows = [
    { label: "Gross Total Income", oldVal: oldR.gross_total_income, newVal: newR.gross_total_income },
    { label: "Salary Exemptions (HRA + Std Ded + LTA + PT)", oldVal: oldR.income_breakdown.salary_exemptions.hra_exemption + oldR.income_breakdown.salary_exemptions.standard_deduction + oldR.income_breakdown.salary_exemptions.lta_other_exemptions + oldR.income_breakdown.salary_exemptions.professional_tax, newVal: newR.income_breakdown.salary_exemptions.standard_deduction },
    { label: "Self-Occupied Home Loan Interest u/s 24(b)", oldVal: oldR.income_breakdown.house_property.self_occupied_interest_allowed, newVal: 0 },
    { label: "Chapter VI-A Deductions Allowed", oldVal: oldR.total_chapter_via, newVal: newR.total_chapter_via },
    { label: "Total Deductions & Exemptions", oldVal: oldR.total_deductions, newVal: newR.total_deductions, bold: true },
    { label: "Total Taxable Income", oldVal: oldR.total_taxable_income, newVal: newR.total_taxable_income, bold: true },
    { label: "Slab + Special Capital Gains Tax", oldVal: oldR.slab_tax + oldR.special_cg_tax, newVal: newR.slab_tax + newR.special_cg_tax },
    { label: "Section 87A Rebate & Marginal Relief", oldVal: -(oldR.rebate_87a + oldR.marginal_relief_87a), newVal: -(newR.rebate_87a + newR.marginal_relief_87a) },
    { label: "Surcharge", oldVal: oldR.surcharge, newVal: newR.surcharge },
    { label: "Tax Before Cess", oldVal: oldR.tax_before_cess, newVal: newR.tax_before_cess },
    { label: "Health & Education Cess (4%)", oldVal: oldR.cess, newVal: newR.cess },
    { label: "Total Estimated Tax Liability", oldVal: oldR.total_tax, newVal: newR.total_tax, highlight: true },
  ];

  const newDedMap = Object.fromEntries(
    newR.chapter_via_breakdown.map((item) => [item.section, item])
  );

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">
            Old vs New Regime Comparison ({comparison.financial_year})
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Both regimes evaluated on identical user inputs under {comparison.assessment_year} rules.
          </p>
        </div>
        <Link to="/app/reports" className="btn-primary">
          <FileText className="h-4 w-4" />
          Export PDF Report
        </Link>
      </div>

      {/* Verdict Banner */}
      <div className="card-surface border-indigo-200 bg-gradient-to-r from-indigo-50 via-white to-sky-50 p-6">
        <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div className="flex items-start gap-3.5">
            <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-indigo-600 text-white shadow-sm">
              <Award className="h-6 w-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="text-xs font-bold uppercase tracking-wider text-indigo-600">
                  Recommended Option
                </span>
                <RegimeBadge regime={comparison.recommended_regime} />
              </div>
              <h2 className="mt-1 font-display text-xl font-bold text-navy-900">
                {comparison.recommended_label}
              </h2>
              <p className="mt-0.5 text-sm text-slate-600">
                {comparison.potential_savings > 0
                  ? `Saves ${formatINR(comparison.potential_savings)} compared to the alternative regime.`
                  : "Both regimes result in identical tax liability for your current figures."}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4 text-right">
            <div className="rounded-xl border border-slate-200 bg-white px-4 py-3">
              <p className="text-[11px] font-semibold uppercase text-slate-500">Old Regime</p>
              <p className="mt-1 font-display text-lg font-bold text-slate-900 tabular-nums">
                {formatINR(oldR.total_tax)}
              </p>
            </div>
            <div className="rounded-xl border border-indigo-300 bg-white px-4 py-3">
              <p className="text-[11px] font-semibold uppercase text-indigo-600">New Regime</p>
              <p className="mt-1 font-display text-lg font-bold text-indigo-700 tabular-nums">
                {formatINR(newR.total_tax)}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Comparison Table & Chart */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card-surface overflow-hidden lg:col-span-7">
          <div className="flex items-center gap-2 border-b border-slate-100 px-6 py-4">
            <GitCompare className="h-5 w-5 text-indigo-600" />
            <h3 className="font-display text-base font-bold text-navy-900">Side-by-Side Tax Computation</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                  <th className="px-6 py-3 font-semibold">Line Item</th>
                  <th className="px-6 py-3 text-right font-semibold">Old Regime</th>
                  <th className="px-6 py-3 text-right font-semibold">New Regime</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {rows.map((r) => (
                  <tr
                    key={r.label}
                    className={
                      r.highlight
                        ? "bg-indigo-50/80 font-bold text-navy-900"
                        : r.bold
                          ? "bg-slate-50/70 font-semibold text-slate-900"
                          : "text-slate-700"
                    }
                  >
                    <td className="px-6 py-3">{r.label}</td>
                    <td className="px-6 py-3 text-right tabular-nums">{formatINR(r.oldVal)}</td>
                    <td className="px-6 py-3 text-right tabular-nums">{formatINR(r.newVal)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="card-surface p-6 lg:col-span-5">
          <h3 className="font-display text-base font-bold text-navy-900">Visual Regime Impact</h3>
          <p className="mb-4 text-xs text-slate-500">Deductions, taxable base, and final tax liability</p>
          <div className="h-80 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                <XAxis dataKey="metric" tick={{ fill: "#475569", fontSize: 12 }} axisLine={false} />
                <YAxis
                  tick={{ fill: "#475569", fontSize: 11 }}
                  tickFormatter={(v) => `₹${(v / 100000).toFixed(1)}L`}
                  axisLine={false}
                />
                <Tooltip formatter={(val) => formatINR(val)} />
                <Legend />
                <Bar dataKey="Old Regime" fill="#0EA5E9" radius={[6, 6, 0, 0]} />
                <Bar dataKey="New Regime" fill="#4F46E5" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Chapter VI-A Regime Distinction Table */}
      <div className="card-surface overflow-hidden">
        <div className="border-b border-slate-100 px-6 py-4">
          <h3 className="font-display text-base font-bold text-navy-900">
            Deduction Eligibility Breakdown (Claimed vs Regime-Allowed)
          </h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                <th className="px-6 py-3 font-semibold">Section</th>
                <th className="px-6 py-3 font-semibold">Description</th>
                <th className="px-6 py-3 text-right font-semibold">Claimed</th>
                <th className="px-6 py-3 text-right font-semibold">Old Allowed</th>
                <th className="px-6 py-3 text-right font-semibold">New Allowed</th>
                <th className="px-6 py-3 font-semibold">Rule Note</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {oldR.chapter_via_breakdown.map((item) => {
                const key = item.section.startsWith("80TT") ? "80TTA / 80TTB" : item.section;
                const newItem = newDedMap[item.section] || newDedMap[key];
                return (
                  <tr key={item.section}>
                    <td className="px-6 py-3 font-semibold text-navy-900">{item.section}</td>
                    <td className="px-6 py-3 text-slate-700">{item.label}</td>
                    <td className="px-6 py-3 text-right tabular-nums text-slate-600">{formatINR(item.claimed)}</td>
                    <td className="px-6 py-3 text-right font-semibold tabular-nums text-sky-700">
                      {formatINR(item.allowed)}
                    </td>
                    <td className="px-6 py-3 text-right font-semibold tabular-nums text-indigo-700">
                      {formatINR(newItem ? newItem.allowed : 0)}
                    </td>
                    <td className="px-6 py-3 text-xs text-slate-500">{item.note}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
