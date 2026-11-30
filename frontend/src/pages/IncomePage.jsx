import React, { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, Building2, Briefcase, IndianRupee, Landmark, Save, TrendingUp } from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";
import { formatINR } from "../utils/formatters";

function NumberInput({ label, value, onChange, hint }) {
  return (
    <div>
      <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
        {label}
      </label>
      <div className="relative">
        <span className="pointer-events-none absolute left-3.5 top-2.5 text-sm font-semibold text-slate-400">
          ₹
        </span>
        <input
          type="number"
          min={0}
          step="100"
          value={value ?? 0}
          onChange={(e) => onChange(e.target.value === "" ? 0 : Math.max(0, Number(e.target.value)))}
          className="input-field pl-8 tabular-nums"
        />
      </div>
      {hint && <p className="mt-1 text-[11px] text-slate-400">{hint}</p>}
    </div>
  );
}

export default function IncomePage() {
  const { selectedFY, showToast } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    api
      .getIncome(selectedFY)
      .then((res) => setForm(res.income))
      .catch((err) => showToast(err.message || "Failed to load income details", "error"))
      .finally(() => setLoading(false));
  }, [selectedFY, showToast]);

  const setField = (key, val) => setForm((prev) => ({ ...prev, [key]: val }));

  const hraPreview = useMemo(() => {
    if (!form) return 0;
    const hra = Number(form.hra_received || 0);
    const basic = Number(form.basic_plus_da || 0);
    const rent = Number(form.rent_paid || 0);
    if (hra <= 0 || basic <= 0 || rent <= 0) return 0;
    const pct = form.is_metro_city ? 0.5 : 0.4;
    return Math.max(0, Math.min(hra, pct * basic, Math.max(0, rent - 0.1 * basic)));
  }, [form]);

  const grossTotal = useMemo(() => {
    if (!form) return 0;
    return (
      Number(form.gross_salary || 0) +
      Number(form.rental_income || 0) +
      Number(form.business_income || 0) +
      Number(form.stcg_111a || 0) +
      Number(form.stcg_other || 0) +
      Number(form.ltcg_112a || 0) +
      Number(form.ltcg_other || 0) +
      Number(form.savings_interest || 0) +
      Number(form.fd_interest || 0) +
      Number(form.dividend_income || 0) +
      Number(form.other_income || 0)
    );
  }, [form]);

  const handleSave = async (e, nextRoute = null) => {
    e.preventDefault();
    setError("");
    if (Number(form.basic_plus_da || 0) > Number(form.gross_salary || 0)) {
      setError("Basic + DA cannot exceed Gross Salary.");
      return;
    }
    if (Number(form.hra_received || 0) > Number(form.gross_salary || 0)) {
      setError("HRA Received cannot exceed Gross Salary.");
      return;
    }

    setSaving(true);
    try {
      const res = await api.saveIncome({ ...form, financial_year: selectedFY });
      setForm(res.income);
      showToast(`Income details saved for ${selectedFY}.`);
      if (nextRoute) navigate(nextRoute);
    } catch (err) {
      setError(err.message || "Failed to save income details.");
      showToast(err.message || "Validation error", "error");
    } finally {
      setSaving(false);
    }
  };

  if (loading || !form) return <LoadingSpinner label={`Loading income for ${selectedFY}...`} />;

  return (
    <form onSubmit={(e) => handleSave(e)} className="space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="font-display text-2xl font-bold text-navy-900">Income Details ({selectedFY})</h1>
          <p className="mt-1 text-sm text-slate-500">
            Enter annual figures across all 5 heads of income. All values are in INR (₹).
          </p>
        </div>
        <div className="rounded-2xl border border-indigo-200 bg-indigo-50/70 px-4 py-2.5 text-right">
          <p className="text-[11px] font-semibold uppercase tracking-wider text-indigo-700">
            Gross Annual Inflow
          </p>
          <p className="font-display text-xl font-bold text-navy-900 tabular-nums">
            {formatINR(grossTotal)}
          </p>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-800">
          {error}
        </div>
      )}

      {/* 1. Salary */}
      <section className="card-surface p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 pb-4">
          <div className="flex items-center gap-2.5">
            <Briefcase className="h-5 w-5 text-indigo-600" />
            <h2 className="font-display text-base font-bold text-navy-900">1. Income from Salary</h2>
          </div>
          <span className="rounded-full bg-slate-100 px-3 py-1 text-xs font-semibold text-slate-700">
            Est. Old Regime HRA Exemption: {formatINR(hraPreview)}
          </span>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          <NumberInput
            label="Gross Annual Salary"
            value={form.gross_salary}
            onChange={(v) => setField("gross_salary", v)}
            hint="Total CTC/Salary before exemptions & std deduction"
          />
          <NumberInput
            label="Basic Salary + DA"
            value={form.basic_plus_da}
            onChange={(v) => setField("basic_plus_da", v)}
            hint="Used to calculate HRA & 80CCD(2) caps"
          />
          <NumberInput
            label="HRA Received"
            value={form.hra_received}
            onChange={(v) => setField("hra_received", v)}
            hint="Exempt u/s 10(13A) in Old Regime only"
          />
          <NumberInput
            label="Annual Rent Paid"
            value={form.rent_paid}
            onChange={(v) => setField("rent_paid", v)}
          />
          <NumberInput
            label="LTA & Other Exempt Allowances"
            value={form.lta_other_exemptions}
            onChange={(v) => setField("lta_other_exemptions", v)}
            hint="Old Regime only"
          />
          <NumberInput
            label="Professional Tax Paid"
            value={form.professional_tax}
            onChange={(v) => setField("professional_tax", v)}
            hint="Max ₹2,500 u/s 16(iii), Old Regime only"
          />
        </div>

        <label className="mt-4 inline-flex items-center gap-2.5 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={Boolean(form.is_metro_city)}
            onChange={(e) => setField("is_metro_city", e.target.checked)}
            className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
          />
          Rented residence is in a Metro city (Delhi, Mumbai, Kolkata, or Chennai — 50% HRA limit)
        </label>
      </section>

      {/* 2. House Property */}
      <section className="card-surface p-6">
        <div className="mb-5 flex items-center gap-2.5 border-b border-slate-100 pb-4">
          <Building2 className="h-5 w-5 text-indigo-600" />
          <h2 className="font-display text-base font-bold text-navy-900">2. Income from House Property</h2>
        </div>

        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <NumberInput
            label="Annual Rent Received (Let-Out)"
            value={form.rental_income}
            onChange={(v) => setField("rental_income", v)}
          />
          <NumberInput
            label="Municipal Taxes Paid"
            value={form.municipal_taxes}
            onChange={(v) => setField("municipal_taxes", v)}
          />
          <NumberInput
            label="Home Loan Interest (Let-Out)"
            value={form.home_loan_interest_let_out}
            onChange={(v) => setField("home_loan_interest_let_out", v)}
          />
          <NumberInput
            label="Home Loan Interest (Self-Occupied)"
            value={form.home_loan_interest_self_occupied}
            onChange={(v) => setField("home_loan_interest_self_occupied", v)}
            hint="Capped at ₹2,00,000 in Old Regime; ₹0 in New"
          />
        </div>
      </section>

      {/* 3. Business & Capital Gains */}
      <div className="grid gap-6 lg:grid-cols-2">
        <section className="card-surface p-6">
          <div className="mb-5 flex items-center gap-2.5 border-b border-slate-100 pb-4">
            <IndianRupee className="h-5 w-5 text-indigo-600" />
            <h2 className="font-display text-base font-bold text-navy-900">3. Business / Profession</h2>
          </div>
          <NumberInput
            label="Net Profit / Presumptive Income (44AD / 44ADA)"
            value={form.business_income}
            onChange={(v) => setField("business_income", v)}
            hint="Enter taxable net profit after business expenses"
          />
        </section>

        <section className="card-surface p-6">
          <div className="mb-5 flex items-center gap-2.5 border-b border-slate-100 pb-4">
            <Landmark className="h-5 w-5 text-indigo-600" />
            <h2 className="font-display text-base font-bold text-navy-900">4. Income from Other Sources</h2>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <NumberInput
              label="Savings Bank Interest"
              value={form.savings_interest}
              onChange={(v) => setField("savings_interest", v)}
            />
            <NumberInput
              label="Fixed Deposit / RD Interest"
              value={form.fd_interest}
              onChange={(v) => setField("fd_interest", v)}
            />
            <NumberInput
              label="Dividend Income"
              value={form.dividend_income}
              onChange={(v) => setField("dividend_income", v)}
            />
            <NumberInput
              label="Other Taxable Income"
              value={form.other_income}
              onChange={(v) => setField("other_income", v)}
            />
          </div>
        </section>
      </div>

      {/* 5. Capital Gains */}
      <section className="card-surface p-6">
        <div className="mb-5 flex items-center gap-2.5 border-b border-slate-100 pb-4">
          <TrendingUp className="h-5 w-5 text-indigo-600" />
          <h2 className="font-display text-base font-bold text-navy-900">5. Capital Gains</h2>
        </div>
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          <NumberInput
            label="STCG u/s 111A (Equity/MF)"
            value={form.stcg_111a}
            onChange={(v) => setField("stcg_111a", v)}
            hint="Special rate (15%/20% per FY)"
          />
          <NumberInput
            label="Other STCG (Debt/Property)"
            value={form.stcg_other}
            onChange={(v) => setField("stcg_other", v)}
            hint="Taxed at applicable slab rate"
          />
          <NumberInput
            label="LTCG u/s 112A (Equity/MF)"
            value={form.ltcg_112a}
            onChange={(v) => setField("ltcg_112a", v)}
            hint="Exemption ₹1L (FY23-24) / ₹1.25L (FY24-25+)"
          />
          <NumberInput
            label="Other LTCG u/s 112"
            value={form.ltcg_other}
            onChange={(v) => setField("ltcg_other", v)}
            hint="Special rate per FY configuration"
          />
        </div>
      </section>

      <div className="flex flex-wrap justify-end gap-3">
        <button type="submit" disabled={saving} className="btn-secondary">
          <Save className="h-4 w-4" />
          {saving ? "Saving..." : "Save Income"}
        </button>
        <button
          type="button"
          disabled={saving}
          onClick={(e) => handleSave(e, "/app/deductions")}
          className="btn-primary"
        >
          Save &amp; Continue to Deductions
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    </form>
  );
}
