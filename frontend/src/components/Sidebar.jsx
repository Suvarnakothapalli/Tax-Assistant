import React from "react";
import { NavLink } from "react-router-dom";
import {
  Bot,
  Calculator,
  FileText,
  GitCompare,
  History,
  IndianRupee,
  LayoutDashboard,
  Lightbulb,
  Receipt,
  Settings,
  ShieldCheck,
  UserCircle,
  X,
} from "lucide-react";

const NAV_ITEMS = [
  { to: "/app/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/app/profile", label: "Taxpayer Profile", icon: UserCircle },
  { to: "/app/income", label: "Income Details", icon: IndianRupee },
  { to: "/app/deductions", label: "Deductions & HRA", icon: Receipt },
  { to: "/app/calculator", label: "Tax Calculator", icon: Calculator },
  { to: "/app/comparison", label: "Old vs New Regime", icon: GitCompare },
  { to: "/app/opportunities", label: "Tax Optimisation", icon: Lightbulb },
  { to: "/app/advisor", label: "AI Tax Advisor", icon: Bot },
  { to: "/app/reports", label: "PDF Reports", icon: FileText },
  { to: "/app/history", label: "History", icon: History },
  { to: "/app/settings", label: "Settings", icon: Settings },
];

export default function Sidebar({ mobileOpen, onClose }) {
  const content = (
    <div className="flex h-full flex-col bg-navy-900 text-slate-200">
      <div className="flex items-center justify-between border-b border-white/10 px-5 py-5">
        <NavLink to="/" className="flex items-center gap-2.5" onClick={onClose}>
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-blue-600 text-white shadow-glow">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <span className="block font-display text-base font-bold tracking-tight text-white">
              TaxNova
            </span>
            <span className="block text-[10px] font-medium uppercase tracking-widest text-indigo-300">
              India Tax Planner
            </span>
          </div>
        </NavLink>
        <button
          onClick={onClose}
          className="rounded-lg p-1.5 text-slate-400 hover:bg-white/10 hover:text-white lg:hidden"
          aria-label="Close sidebar"
        >
          <X className="h-5 w-5" />
        </button>
      </div>

      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onClose}
            className={({ isActive }) =>
              `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition ${
                isActive
                  ? "bg-gradient-to-r from-indigo-600 to-indigo-500 text-white shadow-sm"
                  : "text-slate-300 hover:bg-white/5 hover:text-white"
              }`
            }
          >
            <Icon className="h-4 w-4 shrink-0" />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-white/10 p-4">
        <div className="rounded-xl bg-white/5 p-3 text-xs text-slate-300">
          <p className="font-semibold text-white">Deterministic Tax Engine</p>
          <p className="mt-0.5 text-[11px] leading-relaxed text-slate-400">
            All computations follow statutory FY rule tables. AI Advisor runs in offline mock mode.
          </p>
        </div>
      </div>
    </div>
  );

  return (
    <>
      <aside className="hidden w-64 shrink-0 lg:block">{content}</aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-40 flex lg:hidden">
          <div className="fixed inset-0 bg-slate-900/60 backdrop-blur-sm" onClick={onClose} />
          <aside className="relative z-50 w-72 max-w-[85vw]">{content}</aside>
        </div>
      )}
    </>
  );
}
