import React, { useEffect, useState } from "react";
import { Save, UserCircle } from "lucide-react";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAuth } from "../context/AuthContext";
import { api } from "../services/api";

export default function ProfilePage() {
  const { updateActiveProfile, showToast } = useAuth();
  const [form, setForm] = useState(null);
  const [financialYears, setFinancialYears] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api
      .getProfile()
      .then((res) => {
        setForm(res.profile);
        setFinancialYears(res.financial_years || []);
      })
      .catch((err) => showToast(err.message || "Failed to load profile", "error"))
      .finally(() => setLoading(false));
  }, [showToast]);

  const handleChange = (field, value) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const res = await api.updateProfile(form);
      updateActiveProfile(res.profile);
      setForm(res.profile);
      showToast("Taxpayer profile saved successfully.");
    } catch (err) {
      setError(err.message || "Failed to update profile.");
      showToast(err.message || "Validation failed", "error");
    } finally {
      setSaving(false);
    }
  };

  if (loading || !form) return <LoadingSpinner label="Loading taxpayer profile..." />;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-navy-900">Taxpayer Profile</h1>
        <p className="mt-1 text-sm text-slate-500">
          Your age, residential status, and active financial year determine your applicable Indian tax slabs, Section 87A rebate, and 80D/80TTB caps.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card-surface space-y-6 p-6 sm:p-8">
        <div className="flex items-center gap-3 border-b border-slate-100 pb-4">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
            <UserCircle className="h-6 w-6" />
          </div>
          <div>
            <h2 className="font-display text-base font-bold text-navy-900">Personal &amp; Tax Residency Details</h2>
            <p className="text-xs text-slate-500">Stored securely in your private account</p>
          </div>
        </div>

        {error && (
          <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm font-medium text-rose-800">
            {error}
          </div>
        )}

        <div className="grid gap-5 sm:grid-cols-2">
          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Full Name *
            </label>
            <input
              type="text"
              required
              value={form.full_name || ""}
              onChange={(e) => handleChange("full_name", e.target.value)}
              className="input-field"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Email Address *
            </label>
            <input
              type="email"
              required
              value={form.email || ""}
              onChange={(e) => handleChange("email", e.target.value)}
              className="input-field"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              PAN (Optional)
            </label>
            <input
              type="text"
              maxLength={10}
              value={form.pan || ""}
              onChange={(e) => handleChange("pan", e.target.value.toUpperCase())}
              placeholder="ABCDE1234F"
              className="input-field uppercase"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Age (Years) *
            </label>
            <input
              type="number"
              min={18}
              max={120}
              required
              value={form.age ?? 30}
              onChange={(e) => handleChange("age", Number(e.target.value))}
              className="input-field"
            />
            <p className="mt-1 text-[11px] text-slate-400">
              60+ unlocks Senior Citizen Old Regime slabs &amp; 80TTB; 80+ unlocks Super Senior slabs.
            </p>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Financial Year *
            </label>
            <select
              value={form.financial_year || "FY 2025-26"}
              onChange={(e) => handleChange("financial_year", e.target.value)}
              className="input-field"
            >
              {financialYears.map((fy) => (
                <option key={fy.financial_year} value={fy.financial_year}>
                  {fy.financial_year} ({fy.assessment_year}) {fy.verified ? "— Verified" : "— Unverified"}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Residential Status *
            </label>
            <select
              value={form.residential_status || "Resident"}
              onChange={(e) => handleChange("residential_status", e.target.value)}
              className="input-field"
            >
              <option value="Resident">Resident</option>
              <option value="Resident but Not Ordinarily Resident (RNOR)">
                Resident but Not Ordinarily Resident (RNOR)
              </option>
              <option value="Non-Resident (NRI)">Non-Resident (NRI)</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Employment Type *
            </label>
            <select
              value={form.employment_type || "Salaried"}
              onChange={(e) => handleChange("employment_type", e.target.value)}
              className="input-field"
            >
              <option value="Salaried">Salaried</option>
              <option value="Self-Employed / Business">Self-Employed / Business</option>
              <option value="Freelancer / Professional">Freelancer / Professional</option>
              <option value="Pensioner">Pensioner</option>
            </select>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold uppercase tracking-wider text-slate-600">
              Preferred Regime View
            </label>
            <select
              value={form.preferred_regime || "auto"}
              onChange={(e) => handleChange("preferred_regime", e.target.value)}
              className="input-field"
            >
              <option value="auto">Auto-Recommend Lowest Tax</option>
              <option value="new">New Tax Regime (u/s 115BAC)</option>
              <option value="old">Old Tax Regime</option>
            </select>
          </div>
        </div>

        <label className="flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 px-4 py-3 text-sm">
          <input
            type="checkbox"
            checked={Boolean(form.is_govt_employee)}
            onChange={(e) => handleChange("is_govt_employee", e.target.checked)}
            className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
          />
          <span className="text-slate-700">
            Central / State Government employee (applies 14% employer NPS cap u/s 80CCD(2) under Old Regime)
          </span>
        </label>

        <div className="flex justify-end pt-2">
          <button type="submit" disabled={saving} className="btn-primary px-6">
            <Save className="h-4 w-4" />
            {saving ? "Saving..." : "Save Taxpayer Profile"}
          </button>
        </div>
      </form>
    </div>
  );
}
