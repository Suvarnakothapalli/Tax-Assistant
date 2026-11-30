import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, CheckCircle2, Info, Lock, Save } from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

function RegimePill({ type }) {
  if (type === "both") {
    return (
      <span className="rounded-full bg-emerald-50 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-700 ring-1 ring-emerald-200">
        Eligible in Both Regimes
      </span>
    );
  }
  return (
    <span className="rounded-full bg-amber-50 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800 ring-1 ring-amber-200">
      Old Regime Only
    </span>
  );
}

export default function DeductionsPage() {
  const { profile, selectedFY, showToast } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setLoading(true);
    api
      .getDeductions(selectedFY)
      .then((res) => setForm(res.deductions))
      .catch((err) => showToast(err.message || "Failed to load deductions", "error"))
      .finally(() => setLoading(false));
  }, [selectedFY, showToast]);

  const setField = (key, val) => setForm((prev) => ({ ...prev, [key]: val }));

  const handleSave = async (e, nextRoute = null) => {
    e.preventDefault();
    setSaving(true);
    try {
      const res = await api.saveDeductions({ ...form, financial_year: selectedFY });
      setForm(res.deductions);
      showToast(`Deductions saved for ${selectedFY}.`);
      if (nextRoute) navigate(nextRoute);
    } catch (err) {
      showToast(err.message || "Failed to save deductions", "error");
    } finally {
      setSaving(false);
    }
  };

  if (loading || !form) return <LoadingSpinner label={`Loading deductions for ${selectedFY}...`} />;

  const isSenior = (profile?.age || 30) >= 60 && profile?.residential_status === "Resident";
  const self80DCap = isSenior ? "₹50,000" : "₹25,000";
  const parents80DCap = form.parents_senior_citizen ? "₹50,000" : "₹25,000";
  const interestCap = isSenior ? "₹50,000 (80TTB)" : "₹10,000 (80TTA)";

  return (
    <form onSubmit={(e) => handleSave(e)} className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">
            Deductions &amp; Exemptions ({selectedFY})
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Enter your Chapter VI-A deductions. Statutory caps and regime eligibility are enforced automatically by the Python tax engine.
          </p>
        </div>
      </div>

      {/* Regime Distinction Notice */}
      <div className="rounded-2xl border border-indigo-200 bg-indigo-50/70 p-4 text-sm text-navy-900">
        <div className="flex items-start gap-3">
          <Info className="mt-0.5 h-5 w-5 shrink-0 text-indigo-600" />
          <div className="space-y-1 text-xs leading-relaxed text-slate-700 sm:text-sm">
            <p className="font-semibold text-navy-900">
              How Regime Eligibility Works in {selectedFY}:
            </p>
            <p>
              <strong>New Tax Regime (u/s 115BAC):</strong> Automatically grants Standard Deduction
              (₹75,000 for FY 2024-25/2025-26; ₹50,000 for FY 2023-24) and allows{" "}
              <strong>Section 80CCD(2) Employer NPS</strong>. Sections 80C, 80CCD(1B), 80D, 80E, 80G,
              80TTA/80TTB, HRA, and Self-Occupied Home Loan Interest are{" "}
              <strong>disallowed in the New Regime</strong> and automatically excluded when computing New Regime tax.
            </p>
          </div>
        </div>
      </div>

      {/* Eligible in Both Regimes */}
      <section className="card-surface p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="h-5 w-5 text-emerald-600" />
            <h2 className="font-display text-base font-bold text-navy-900">
              Deductions Allowed in Both Old &amp; New Regimes
            </h2>
          </div>
          <RegimePill type="both" />
        </div>

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80CCD(2) — Employer NPS Contribution
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">
                ₹
              </span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80ccd_2 ?? 0}
                onChange={(e) =>
                  setField("section_80ccd_2", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))
                }
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-500">
              Cap: 14% of Basic+DA in New Regime (FY 2024-25+) / 10% in Old Regime (non-govt). Requires Basic+DA in Income Details.
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4 text-xs text-slate-600">
            <p className="font-semibold text-slate-800">Automatic Salary Standard Deduction u/s 16(ia)</p>
            <p className="mt-1 leading-relaxed">
              Applied automatically whenever Gross Salary &gt; ₹0: ₹50,000 in Old Regime, and ₹75,000 in New Regime (FY 2024-25 &amp; FY 2025-26). No manual entry needed.
            </p>
          </div>
        </div>
      </section>

      {/* Old Regime Only */}
      <section className="card-surface p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2">
            <Lock className="h-5 w-5 text-amber-600" />
            <h2 className="font-display text-base font-bold text-navy-900">
              Chapter VI-A Deductions (Old Tax Regime Only)
            </h2>
          </div>
          <RegimePill type="old" />
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80C (EPF, PPF, ELSS, LIC, Principal)
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80c ?? 0}
                onChange={(e) => setField("section_80c", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">Statutory cap: ₹1,50,000</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80CCD(1B) — Self NPS Contribution
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80ccd_1b ?? 0}
                onChange={(e) => setField("section_80ccd_1b", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">Statutory cap: ₹50,000 (over &amp; above 80C)</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80D — Health Insurance (Self &amp; Family)
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80d_self ?? 0}
                onChange={(e) => setField("section_80d_self", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">Cap based on your age: {self80DCap}</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80D — Health Insurance (Parents)
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80d_parents ?? 0}
                onChange={(e) => setField("section_80d_parents", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">Parents cap: {parents80DCap}</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80E — Education Loan Interest
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80e ?? 0}
                onChange={(e) => setField("section_80e", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">No upper monetary cap (100% interest)</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Section 80G — Qualifying Donations
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80g ?? 0}
                onChange={(e) => setField("section_80g", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">Enter net deductible amount (50%/100%)</p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              {isSenior ? "Section 80TTB — Senior Deposit Interest" : "Section 80TTA — Savings Interest"}
            </label>
            <div className="relative">
              <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">₹</span>
              <input
                type="number"
                min={0}
                step="500"
                value={form.section_80tta_ttb ?? 0}
                onChange={(e) => setField("section_80tta_ttb", e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
                className="input-field pl-8 tabular-nums"
              />
            </div>
            <p className="mt-1 text-[11px] text-slate-400">
              Capped at {interestCap} and actual eligible bank interest
            </p>
          </div>
        </div>

        <label className="mt-5 inline-flex items-center gap-2.5 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={Boolean(form.parents_senior_citizen)}
            onChange={(e) => setField("parents_senior_citizen", e.target.checked)}
            className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
          />
          One or both parents are Senior Citizens (60+ years) — increases parent 80D cap to ₹50,000
        </label>
      </section>

      <div className="flex flex-wrap justify-end gap-3">
        <button type="submit" disabled={saving} className="btn-secondary">
          <Save className="h-4 w-4" />
          {saving ? "Saving..." : "Save Deductions"}
        </button>
        <button
          type="button"
          disabled={saving}
          onClick={(e) => handleSave(e, "/app/calculator")}
          className="btn-primary"
        >
          Save &amp; Calculate Tax
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    </form>
  );
}
