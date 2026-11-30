import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { Calendar, CheckCircle2, LogOut, ShieldAlert, UserCircle } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function SettingsPage() {
  const { user, profile, selectedFY, financialYears, changeFinancialYear, logout, showToast } = useAuth();
  const navigate = useNavigate();

  const handleSelectFy = async (fy) => {
    try {
      await changeFinancialYear(fy);
    } catch (err) {
      showToast(err.message || "Could not update financial year.", "error");
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div>
        <h1 className="font-display text-2xl font-bold text-navy-900">Settings</h1>
        <p className="mt-1 text-sm text-slate-500">
          Manage your active financial year, taxpayer profile, and session security.
        </p>
      </div>

      {/* Financial Year Configuration */}
      <section className="card-surface p-6">
        <div className="mb-4 flex items-center gap-2.5 border-b border-slate-100 pb-4">
          <Calendar className="h-5 w-5 text-indigo-600" />
          <div>
            <h2 className="font-display text-base font-bold text-navy-900">Financial Year Selection</h2>
            <p className="text-xs text-slate-500">
              Tax slabs and caps update immediately based on the selected year&apos;s rule configuration.
            </p>
          </div>
        </div>

        <div className="grid gap-3 sm:grid-cols-2">
          {financialYears.map((fy) => {
            const active = fy.financial_year === selectedFY;
            return (
              <button
                key={fy.financial_year}
                type="button"
                onClick={() => handleSelectFy(fy.financial_year)}
                className={`flex flex-col items-start rounded-2xl border p-4 text-left transition ${
                  active
                    ? "border-indigo-600 bg-indigo-50/60 ring-2 ring-indigo-500/20"
                    : "border-slate-200 bg-white hover:border-slate-300"
                }`}
              >
                <div className="flex w-full items-center justify-between">
                  <span className="font-display text-base font-bold text-navy-900">
                    {fy.financial_year}
                  </span>
                  {fy.verified ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[11px] font-semibold text-emerald-700">
                      <CheckCircle2 className="h-3 w-3" /> Verified
                    </span>
                  ) : (
                    <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 px-2 py-0.5 text-[11px] font-semibold text-amber-800">
                      <ShieldAlert className="h-3 w-3" /> Unverified
                    </span>
                  )}
                </div>
                <span className="mt-1 text-xs text-slate-500">{fy.assessment_year}</span>
                <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
                  {fy.verified ? fy.notes : fy.notice}
                </p>
              </button>
            );
          })}
        </div>
      </section>

      {/* Profile Summary */}
      <section className="card-surface flex flex-col justify-between gap-4 p-6 sm:flex-row sm:items-center">
        <div className="flex items-center gap-3.5">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <UserCircle className="h-7 w-7" />
          </div>
          <div>
            <p className="font-display text-base font-bold text-navy-900">
              {profile?.full_name || user?.name}
            </p>
            <p className="text-xs text-slate-500">
              {user?.email} • {profile?.residential_status || "Resident"} • Age {profile?.age || 30}
            </p>
          </div>
        </div>
        <Link to="/app/profile" className="btn-secondary">
          Edit Taxpayer Profile
        </Link>
      </section>

      {/* Session / Logout */}
      <section className="card-surface flex flex-col justify-between gap-4 border-rose-100 p-6 sm:flex-row sm:items-center">
        <div>
          <h2 className="font-display text-base font-bold text-navy-900">Session Management</h2>
          <p className="text-xs text-slate-500">
            Sign out of TaxNova on this browser. Your saved records remain encrypted/isolated in SQLite.
          </p>
        </div>
        <button
          onClick={handleLogout}
          className="inline-flex items-center justify-center gap-2 rounded-xl bg-rose-600 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-rose-700"
        >
          <LogOut className="h-4 w-4" />
          Sign Out
        </button>
      </section>
    </div>
  );
}
