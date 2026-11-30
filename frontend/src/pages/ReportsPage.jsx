import React, { useEffect, useState } from "react";
import { Download, FileText } from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import RegimeBadge from "../components/RegimeBadge";
import RuleNoticeBanner from "../components/RuleNoticeBanner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatINR } from "../utils/formatters";

export default function ReportsPage() {
  const { selectedFY, showToast } = useAuth();
  const [summary, setSummary] = useState(null);
  const [ruleNotice, setRuleNotice] = useState("");
  const [loading, setLoading] = useState(true);
  const [downloading, setDownloading] = useState(false);

  useEffect(() => {
    setLoading(true);
    setRuleNotice("");
    api
      .getReportSummary(selectedFY)
      .then((res) => setSummary(res))
      .catch((err) => {
        if (err.payload?.unconfigured_fy) {
          setRuleNotice(err.payload.notice);
          setSummary(null);
        } else {
          showToast(err.message || "Failed to load report preview.", "error");
        }
      })
      .finally(() => setLoading(false));
  }, [selectedFY, showToast]);

  const handleDownloadPdf = async () => {
    setDownloading(true);
    try {
      const blob = await api.downloadReportPdf(selectedFY);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Tax_Report_${selectedFY.replace(/\s+/g, "_")}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      showToast(`Downloaded PDF report for ${selectedFY}.`);
    } catch (err) {
      showToast(err.message || "Failed to generate PDF report.", "error");
    } finally {
      setDownloading(false);
    }
  };

  if (loading) return <LoadingSpinner label="Preparing report preview..." />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">
            Tax Summary Report ({selectedFY})
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Preview your structured annual summary and export an executive PDF document.
          </p>
        </div>
        {!ruleNotice && (
          <button onClick={handleDownloadPdf} disabled={downloading} className="btn-primary">
            <Download className="h-4 w-4" />
            {downloading ? "Generating PDF..." : "Download PDF Report"}
          </button>
        )}
      </div>

      {ruleNotice && <RuleNoticeBanner financialYear={selectedFY} notice={ruleNotice} />}

      {summary && (
        <div className="card-surface space-y-6 p-6 sm:p-8">
          <div className="flex flex-col justify-between gap-4 border-b border-slate-200 pb-5 sm:flex-row sm:items-center">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-navy-900 text-white">
                <FileText className="h-5 w-5" />
              </div>
              <div>
                <h2 className="font-display text-lg font-bold text-navy-900">
                  {summary.profile.full_name} — {summary.comparison.financial_year}
                </h2>
                <p className="text-xs text-slate-500">
                  {summary.comparison.assessment_year} • {summary.profile.residential_status} • Age{" "}
                  {summary.profile.age}
                </p>
              </div>
            </div>
            <RegimeBadge regime={summary.comparison.recommended_regime} />
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <div className="rounded-xl bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase text-slate-500">Gross Income</p>
              <p className="mt-1 font-display text-xl font-bold text-navy-900 tabular-nums">
                {formatINR(summary.comparison.old_regime.gross_total_income)}
              </p>
            </div>
            <div className="rounded-xl bg-slate-50 p-4">
              <p className="text-xs font-semibold uppercase text-slate-500">Old Regime Tax</p>
              <p className="mt-1 font-display text-xl font-bold text-slate-900 tabular-nums">
                {formatINR(summary.comparison.old_regime.total_tax)}
              </p>
            </div>
            <div className="rounded-xl bg-indigo-50 p-4">
              <p className="text-xs font-semibold uppercase text-indigo-700">New Regime Tax</p>
              <p className="mt-1 font-display text-xl font-bold text-indigo-700 tabular-nums">
                {formatINR(summary.comparison.new_regime.total_tax)}
              </p>
            </div>
          </div>

          <div>
            <h3 className="mb-3 font-display text-sm font-bold uppercase tracking-wider text-slate-600">
              Included in PDF Export
            </h3>
            <ul className="grid gap-2 text-sm text-slate-600 sm:grid-cols-2">
              <li>• Taxpayer personal &amp; residency details</li>
              <li>• 5-head income aggregation breakdown</li>
              <li>• Regime-wise deductions (Old vs New allowed)</li>
              <li>• Full slab tax, 87A rebate, surcharge &amp; 4% cess</li>
              <li>• Recommended regime &amp; rupee savings verdict</li>
              <li>• Prioritized deterministic tax-saving opportunities</li>
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
