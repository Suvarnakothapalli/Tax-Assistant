import React, { useCallback, useEffect, useState } from "react";
import { Download, History, Trash2 } from "lucide-react";
import EmptyState from "../components/EmptyState";
import LoadingSpinner from "../components/LoadingSpinner";
import RegimeBadge from "../components/RegimeBadge";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatDateTime, formatINR } from "../utils/formatters";

export default function HistoryPage() {
  const { showToast } = useAuth();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  const loadHistory = useCallback(() => {
    setLoading(true);
    api
      .getHistory()
      .then((res) => setHistory(res.history || []))
      .catch((err) => showToast(err.message || "Failed to load history.", "error"))
      .finally(() => setLoading(false));
  }, [showToast]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const handleDelete = async (id) => {
    try {
      await api.deleteHistory(id);
      setHistory((prev) => prev.filter((item) => item.id !== id));
      showToast("History snapshot deleted.");
    } catch (err) {
      showToast(err.message || "Could not delete entry.", "error");
    }
  };

  const handleDownloadSnapshotPdf = async (entry) => {
    try {
      const blob = await api.downloadReportPdf(entry.financial_year, entry.id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `Tax_Report_${entry.financial_year.replace(/\s+/g, "_")}_${entry.id}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
      showToast("Snapshot PDF downloaded.");
    } catch (err) {
      showToast(err.message || "PDF download failed.", "error");
    }
  };

  if (loading) return <LoadingSpinner label="Loading calculation history..." />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-navy-900">Calculation History</h1>
        <p className="mt-1 text-sm text-slate-500">
          Private audit log of your saved tax computations across financial years.
        </p>
      </div>

      {history.length === 0 ? (
        <EmptyState
          icon={History}
          title="No saved calculations yet"
          description="Run the Tax Calculator to save snapshots of your Old vs New Regime assessments here."
          actionLabel="Open Tax Calculator"
          actionTo="/app/calculator"
        />
      ) : (
        <div className="card-surface overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs uppercase text-slate-500">
                  <th className="px-6 py-3.5 font-semibold">Snapshot</th>
                  <th className="px-6 py-3.5 font-semibold">FY</th>
                  <th className="px-6 py-3.5 text-right font-semibold">Gross Income</th>
                  <th className="px-6 py-3.5 text-right font-semibold">Old Tax</th>
                  <th className="px-6 py-3.5 text-right font-semibold">New Tax</th>
                  <th className="px-6 py-3.5 font-semibold">Recommended</th>
                  <th className="px-6 py-3.5 text-right font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {history.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50/60">
                    <td className="px-6 py-4">
                      <p className="font-semibold text-navy-900">{item.label || "Tax Calculation"}</p>
                      <p className="text-xs text-slate-400">{formatDateTime(item.created_at)}</p>
                    </td>
                    <td className="px-6 py-4 font-medium text-slate-700">{item.financial_year}</td>
                    <td className="px-6 py-4 text-right tabular-nums text-slate-800">
                      {formatINR(item.gross_income)}
                    </td>
                    <td className="px-6 py-4 text-right tabular-nums text-slate-700">
                      {formatINR(item.old_total_tax)}
                    </td>
                    <td className="px-6 py-4 text-right tabular-nums text-slate-700">
                      {formatINR(item.new_total_tax)}
                    </td>
                    <td className="px-6 py-4">
                      <RegimeBadge regime={item.recommended_regime} />
                      {item.potential_savings > 0 && (
                        <span className="mt-1 block text-[11px] font-medium text-emerald-700">
                          Saves {formatINR(item.potential_savings)}
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <div className="inline-flex items-center gap-2">
                        <button
                          onClick={() => handleDownloadSnapshotPdf(item)}
                          title="Download PDF"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-indigo-50 hover:text-indigo-700"
                        >
                          <Download className="h-4 w-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(item.id)}
                          title="Delete snapshot"
                          className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-rose-50 hover:text-rose-700"
                        >
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
