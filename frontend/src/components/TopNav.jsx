import React from "react";
import { Calendar, LogOut, Menu } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function TopNav({ onOpenMenu }) {
  const { user, profile, selectedFY, financialYears, changeFinancialYear, logout, showToast } = useAuth();
  const navigate = useNavigate();

  const activeFyMeta = financialYears.find((f) => f.financial_year === selectedFY);

  const handleFyChange = async (e) => {
    try {
      await changeFinancialYear(e.target.value);
    } catch (err) {
      showToast(err.message || "Could not switch financial year", "error");
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-slate-200 bg-white/90 px-4 backdrop-blur-md sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onOpenMenu}
          className="rounded-xl border border-slate-200 p-2 text-slate-600 hover:bg-slate-100 lg:hidden"
          aria-label="Open navigation menu"
        >
          <Menu className="h-5 w-5" />
        </button>

        <div className="flex items-center gap-2">
          <Calendar className="h-4 w-4 text-indigo-600" />
          <select
            aria-label="Active Financial Year"
            value={selectedFY}
            onChange={handleFyChange}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-800 focus:border-indigo-500 focus:outline-none sm:text-sm"
          >
            {(financialYears.length
              ? financialYears
              : [{ financial_year: selectedFY, verified: true }]
            ).map((fy) => (
              <option key={fy.financial_year} value={fy.financial_year}>
                {fy.financial_year} {fy.verified ? "(Verified)" : "(Unverified)"}
              </option>
            ))}
          </select>
          {activeFyMeta && !activeFyMeta.verified && (
            <span className="hidden rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-semibold text-amber-800 sm:inline-block">
              Rules Pending
            </span>
          )}
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="hidden text-right sm:block">
          <p className="text-sm font-semibold text-slate-800">{profile?.full_name || user?.name}</p>
          <p className="text-xs text-slate-500">{user?.email}</p>
        </div>
        <button
          onClick={handleLogout}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-100"
        >
          <LogOut className="h-3.5 w-3.5" />
          <span className="hidden sm:inline">Logout</span>
        </button>
      </div>
    </header>
  );
}
