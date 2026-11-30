import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Calculator,
  Clock,
  IndianRupee,
  Lightbulb,
  PiggyBank,
  TrendingDown,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import RegimeBadge from "../components/RegimeBadge";
import RuleNoticeBanner from "../components/RuleNoticeBanner";
import StatCard from "../components/StatCard";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatDateTime, formatINR } from "../utils/formatters";

const PIE_COLORS = ["#1E3A8A", "#4F46E5", "#0EA5E9", "#10B981", "#F59E0B"];

export default function DashboardPage() {
  const { selectedFY, showToast } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    setLoading(true);
    api
      .getDashboard(selectedFY)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        showToast(err.message || "Failed to load dashboard.", "error");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedFY, showToast]);

  if (loading) return <LoadingSpinner label={`Loading ${selectedFY} overview...`} />;

  const comparison = data?.comparison;
  const opportunities = data?.opportunities || [];
  const history = data?.recent_history || [];
  const oldR = comparison?.old_regime;
  const newR = comparison?.new_regime;
  const grossIncome = oldR?.gross_total_income || 0;
  const bestTax = comparison ? Math.min(oldR.total_tax, newR.total_tax) : 0;

  const incBreakdown = oldR?.income_breakdown;
  const pieData = incBreakdown
    ? [
        { name: "Salary", value: incBreakdown.gross_salary },
        { name: "House Property", value: incBreakdown.house_property.rental_income },
        { name: "Business", value: incBreakdown.business_income },
        { name: "Capital Gains", value: incBreakdown.capital_gains.total },
        { name: "Other Sources", value: incBreakdown.other_sources.total },
      ].filter((d) => d.value > 0)
    : [];

  const regimeChartData = comparison
    ? [
        {
          name: "Old Regime",
          "Taxable Income": oldR.total_taxable_income,
          "Estimated Tax": oldR.total_tax,
        },
        {
          name: "New Regime",
          "Taxable Income": newR.total_taxable_income,
          "Estimated Tax": newR.total_tax,
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <span className="inline-flex items-center rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
            Active Assessment: {selectedFY} {comparison?.assessment_year ? `(${comparison.assessment_year})` : ""}
          </span>
          <h1 className="mt-2 font-display text-2xl font-bold text-navy-900 sm:text-3xl">
            Tax Planning Dashboard
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Real-time deterministic summary of your income, regime comparison, and savings opportunities.
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5">
          <Link to="/app/income" className="btn-secondary">
            Edit Income
          </Link>
          <Link to="/app/comparison" className="btn-primary">
            <Calculator className="h-4 w-4" />
            Compare Regimes
          </Link>
        </div>
      </div>

      {data?.rule_notice && <RuleNoticeBanner financialYear={selectedFY} notice={data.rule_notice} />}

      {/* KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Annual Gross Income"
          value={formatINR(grossIncome)}
          subtitle={selectedFY}
          icon={IndianRupee}
          accent="navy"
        />
        <StatCard
          title="Best Estimated Tax"
          value={comparison ? formatINR(bestTax) : "—"}
          subtitle={
            comparison
              ? `Effective rate: ${
                  comparison.recommended_regime === "new"
                    ? newR.effective_tax_rate
                    : oldR.effective_tax_rate
                }%`
              : "Rules required"
          }
          icon={TrendingDown}
          accent="indigo"
        />
        <StatCard
          title="Recommended Regime"
          value={comparison ? (comparison.recommended_regime === "new" ? "New Regime" : "Old Regime") : "—"}
          subtitle={
            comparison
              ? `Saves ${formatINR(comparison.potential_savings)}`
              : "Select verified FY"
          }
          icon={PiggyBank}
          accent="emerald"
          badge={comparison ? <RegimeBadge regime={comparison.recommended_regime} /> : null}
        />
        <StatCard
          title="Tax-Saving Ideas"
          value={`${opportunities.length}`}
          subtitle="Rule-based opportunities"
          icon={Lightbulb}
          accent="amber"
        />
      </div>

      {!data?.rule_notice && grossIncome === 0 ? (
        <EmptyState
          icon={IndianRupee}
          title={`No income details entered for ${selectedFY} yet`}
          description="Start by entering your salary, rental income, capital gains, or bank interest. Our engine will automatically compare Old vs New regimes and surface saving opportunities."
          actionLabel="Enter Income Details"
          actionTo="/app/income"
        />
      ) : null}

      {/* Charts Section */}
      {comparison && grossIncome > 0 && (
        <div className="grid gap-6 lg:grid-cols-12">
          <div className="card-surface p-6 lg:col-span-7">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="font-display text-base font-bold text-navy-900">
                  Old vs New Regime Comparison
                </h2>
                <p className="text-xs text-slate-500">Taxable income vs total estimated tax ({selectedFY})</p>
              </div>
              <Link to="/app/comparison" className="text-xs font-semibold text-indigo-600 hover:underline">
                Full breakdown →
              </Link>
            </div>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={regimeChartData} barGap={8}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
                  <XAxis dataKey="name" tick={{ fill: "#475569", fontSize: 12 }} axisLine={false} />
                  <YAxis
                    tick={{ fill: "#475569", fontSize: 11 }}
                    tickFormatter={(v) => `₹${(v / 100000).toFixed(1)}L`}
                    axisLine={false}
                  />
                  <Tooltip formatter={(val) => formatINR(val)} />
                  <Bar dataKey="Taxable Income" fill="#CBD5E1" radius={[8, 8, 0, 0]} />
                  <Bar dataKey="Estimated Tax" fill="#4F46E5" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="card-surface p-6 lg:col-span-5">
            <div className="mb-4">
              <h2 className="font-display text-base font-bold text-navy-900">Income Breakdown</h2>
              <p className="text-xs text-slate-500">Composition across 5 Indian tax heads</p>
            </div>
            <div className="h-52 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={pieData}
                    dataKey="value"
                    nameKey="name"
                    cx="50%"
                    cy="50%"
                    innerRadius={48}
                    outerRadius={80}
                    paddingAngle={3}
                  >
                    {pieData.map((entry, idx) => (
                      <Cell key={entry.name} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(val) => formatINR(val)} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="mt-2 grid grid-cols-2 gap-2">
              {pieData.map((entry, idx) => (
                <div key={entry.name} className="flex items-center justify-between text-xs">
                  <span className="flex items-center gap-1.5 text-slate-600">
                    <span
                      className="h-2.5 w-2.5 rounded-full"
                      style={{ backgroundColor: PIE_COLORS[idx % PIE_COLORS.length] }}
                    />
                    {entry.name}
                  </span>
                  <span className="font-semibold text-slate-900 tabular-nums">{formatINR(entry.value)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Opportunities & Recent Activity */}
      <div className="grid gap-6 lg:grid-cols-12">
        <div className="card-surface p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-base font-bold text-navy-900">
                Top Tax-Saving Opportunities
              </h2>
              <p className="text-xs text-slate-500">
                Deterministic recommendations based on your saved profile
              </p>
            </div>
            <Link to="/app/opportunities" className="text-xs font-semibold text-indigo-600 hover:underline">
              View all →
            </Link>
          </div>
          {opportunities.length === 0 ? (
            <p className="py-6 text-sm text-slate-500">
              No pending tax-saving actions detected yet. Enter income and deductions to run analysis.
            </p>
          ) : (
            <div className="space-y-3">
              {opportunities.slice(0, 3).map((opp) => (
                <div
                  key={opp.id}
                  className="rounded-xl border border-slate-200/80 bg-slate-50/70 p-4 transition hover:border-indigo-200"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="text-sm font-semibold text-navy-900">{opp.title}</span>
                    {opp.savings_calculable && opp.estimated_savings ? (
                      <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-xs font-bold text-emerald-700 ring-1 ring-emerald-200">
                        Save {formatINR(opp.estimated_savings)}
                      </span>
                    ) : (
                      <span className="rounded-full bg-slate-200/70 px-2.5 py-0.5 text-[11px] font-medium text-slate-600">
                        {opp.applicable_regime}
                      </span>
                    )}
                  </div>
                  <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{opp.reason}</p>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="card-surface p-6 lg:col-span-5">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h2 className="font-display text-base font-bold text-navy-900">Recent Calculations</h2>
              <p className="text-xs text-slate-500">Saved snapshots in your account</p>
            </div>
            <Link to="/app/history" className="text-xs font-semibold text-indigo-600 hover:underline">
              Full history →
            </Link>
          </div>

          {history.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-8 text-center text-slate-500">
              <Clock className="h-8 w-8 text-slate-300" />
              <p className="mt-2 text-sm">No saved calculations yet.</p>
              <Link to="/app/calculator" className="mt-2 text-xs font-semibold text-indigo-600 hover:underline">
                Run Tax Calculator <ArrowRight className="inline h-3 w-3" />
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {history.slice(0, 4).map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between rounded-xl border border-slate-200/80 px-4 py-3"
                >
                  <div>
                    <p className="text-sm font-semibold text-slate-900">{item.label || item.financial_year}</p>
                    <p className="text-xs text-slate-500">
                      {item.financial_year} • {formatDateTime(item.created_at)}
                    </p>
                  </div>
                  <div className="text-right">
                    <RegimeBadge regime={item.recommended_regime} />
                    <p className="mt-1 text-xs font-bold text-navy-900 tabular-nums">
                      {formatINR(
                        item.recommended_regime === "new" ? item.new_total_tax : item.old_total_tax
                      )}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
