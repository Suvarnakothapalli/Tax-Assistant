import React from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bot,
  Calculator,
  CheckCircle2,
  FileText,
  GitCompare,
  IndianRupee,
  Lightbulb,
  ShieldCheck,
  Sparkles,
} from "lucide-react";
import { useAuth } from "../context/AuthContext";

const FEATURES = [
  {
    icon: IndianRupee,
    title: "5-Head Income Aggregation",
    desc: "Capture Salary (with HRA & Basic+DA), House Property, Business/Profession, Capital Gains, and Other Sources with built-in statutory checks.",
  },
  {
    icon: GitCompare,
    title: "Old vs New Regime Engine",
    desc: "Compare both regimes side-by-side using the exact same inputs—factoring in slab differences, 87A rebates, marginal relief, surcharge, and 4% cess.",
  },
  {
    icon: Calculator,
    title: "FY-Configurable Tax Rules",
    desc: "Tax slabs and caps live in isolated financial-year rule configurations (FY 2023-24, 2024-25, 2025-26) with explicit notices for unverified years.",
  },
  {
    icon: Lightbulb,
    title: "Deterministic Tax Optimiser",
    desc: "Pinpoint unused headroom across 80C, 80CCD(1B), 80CCD(2), 80D, HRA, and 80TTA/80TTB with exact rupee savings calculated via rule simulation.",
  },
  {
    icon: Bot,
    title: "Modular AI Tax Advisor",
    desc: "Ask questions about your entered income and deductions in plain English. Powered locally by a clean, API-ready mock service layer.",
  },
  {
    icon: FileText,
    title: "PDF Reports & Saved History",
    desc: "Export polished executive PDF tax summaries and revisit timestamped past tax computations anytime from your private dashboard.",
  },
];

const STEPS = [
  {
    step: "01",
    title: "Set Taxpayer Profile & FY",
    desc: "Choose your financial year, age category, residential status, and employment profile.",
  },
  {
    step: "02",
    title: "Enter Income & Deductions",
    desc: "Input salary, rent, home loan interest, capital gains, and Chapter VI-A investments.",
  },
  {
    step: "03",
    title: "Compare Old vs New Regime",
    desc: "Run deterministic calculations across slabs, rebates, surcharge, and 4% cess.",
  },
  {
    step: "04",
    title: "Optimise & Export PDF",
    desc: "Review tax-saving opportunities, consult the advisor, and download your summary report.",
  },
];

export default function LandingPage() {
  const { user } = useAuth();

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Header */}
      <header className="sticky top-0 z-30 border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-navy-700 to-indigo-600 text-white shadow-sm">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <span className="font-display text-lg font-bold tracking-tight text-navy-900">
                TaxNova
              </span>
              <span className="ml-2 hidden rounded-full bg-indigo-50 px-2 py-0.5 text-[11px] font-semibold text-indigo-700 sm:inline-block">
                India Tax Assistant
              </span>
            </div>
          </Link>

          <nav className="hidden items-center gap-7 text-sm font-medium text-slate-600 md:flex">
            <a href="#features" className="hover:text-navy-700">
              Features
            </a>
            <a href="#how-it-works" className="hover:text-navy-700">
              How It Works
            </a>
            <a href="#architecture" className="hover:text-navy-700">
              Calculation Integrity
            </a>
          </nav>

          <div className="flex items-center gap-3">
            {user ? (
              <Link to="/app/dashboard" className="btn-primary">
                Open Dashboard
                <ArrowRight className="h-4 w-4" />
              </Link>
            ) : (
              <>
                <Link to="/login" className="btn-secondary">
                  Log in
                </Link>
                <Link to="/register" className="btn-primary">
                  Get Started
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </>
            )}
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-b from-white via-indigo-50/40 to-slate-50 pt-14 pb-20 sm:pt-20 sm:pb-24">
        <div className="mx-auto grid max-w-7xl items-center gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-indigo-200 bg-indigo-50 px-3.5 py-1.5 text-xs font-semibold text-indigo-700">
              <Sparkles className="h-3.5 w-3.5" />
              AI-Powered Tax Planning &amp; Optimisation for Indian Taxpayers
            </div>
            <h1 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-navy-900 sm:text-5xl lg:text-[3.25rem] lg:leading-[1.12]">
              Plan smarter, compare{" "}
              <span className="bg-gradient-to-r from-navy-700 to-indigo-600 bg-clip-text text-transparent">
                Old vs New Regime
              </span>{" "}
              with total clarity.
            </h1>
            <p className="mt-5 max-w-2xl text-base leading-relaxed text-slate-600 sm:text-lg">
              TaxNova combines a deterministic Python income tax engine—configured separately per
              financial year—with regime-specific deduction rules, tax-saving simulation, PDF reports,
              and a conversational Tax Advisor.
            </p>

            <div className="mt-8 flex flex-wrap items-center gap-4">
              <Link to={user ? "/app/dashboard" : "/register"} className="btn-primary px-6 py-3 text-base shadow-glow">
                {user ? "Go to My Dashboard" : "Start Free Tax Assessment"}
                <ArrowRight className="h-4 w-4" />
              </Link>
              <Link to="/login" className="btn-secondary px-6 py-3 text-base">
                Try Demo / Sign In
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap gap-x-6 gap-y-2 text-xs font-medium text-slate-600">
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                Deterministic Slab &amp; 87A Arithmetic
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                FY 2023-24, 2024-25 &amp; 2025-26 Verified
              </span>
              <span className="inline-flex items-center gap-1.5">
                <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                Private User-Scoped Records
              </span>
            </div>
          </div>

          {/* Illustrative Dashboard Card */}
          <div className="lg:col-span-5">
            <div className="card-surface overflow-hidden border-indigo-100 bg-white p-6">
              <div className="flex items-center justify-between border-b border-slate-100 pb-4">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Illustrative Regime Comparison
                  </p>
                  <p className="mt-0.5 font-display text-lg font-bold text-navy-900">
                    FY 2025-26 Assessment
                  </p>
                </div>
                <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-semibold text-emerald-700 ring-1 ring-emerald-200">
                  Deterministic Engine
                </span>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-3.5">
                <div className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
                  <p className="text-xs font-semibold text-slate-500">Old Tax Regime</p>
                  <p className="mt-1.5 font-display text-xl font-bold text-slate-900 tabular-nums">
                    ₹2,04,360
                  </p>
                  <p className="mt-1 text-[11px] text-slate-500">With 80C, 80D, HRA &amp; 24(b)</p>
                </div>
                <div className="rounded-xl border-2 border-indigo-500 bg-indigo-50/50 p-4">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-semibold text-indigo-700">New Tax Regime</p>
                    <span className="rounded bg-indigo-600 px-1.5 py-0.5 text-[10px] font-bold text-white">
                      BEST
                    </span>
                  </div>
                  <p className="mt-1.5 font-display text-xl font-bold text-navy-900 tabular-nums">
                    ₹1,41,960
                  </p>
                  <p className="mt-1 text-[11px] text-indigo-700">₹75K Std Ded + 80CCD(2)</p>
                </div>
              </div>

              <div className="mt-4 rounded-xl bg-gradient-to-r from-navy-900 to-indigo-900 p-4 text-white">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-indigo-200">Potential Tax Savings</span>
                  <span className="font-display text-lg font-bold text-emerald-300 tabular-nums">
                    ₹62,400 / yr
                  </span>
                </div>
                <p className="mt-1.5 text-[11px] text-slate-300">
                  All figures inside your account are computed live from your entered income &amp; deductions.
                </p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-widest text-indigo-600">
              Platform Capabilities
            </p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-navy-900">
              Built for accuracy across Indian tax provisions
            </h2>
            <p className="mt-3 text-sm text-slate-600 sm:text-base">
              Every module separates statutory tax rules from UI presentation so deductions,
              rebates, and slabs remain transparent and auditable.
            </p>
          </div>

          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map(({ icon: Icon, title, desc }) => (
              <div
                key={title}
                className="card-surface p-6 transition hover:-translate-y-0.5 hover:border-indigo-200"
              >
                <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 font-display text-base font-bold text-navy-900">{title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="border-y border-slate-200 bg-white py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-xs font-bold uppercase tracking-widest text-indigo-600">
              Simple Workflow
            </p>
            <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-navy-900">
              How TaxNova optimises your tax plan
            </h2>
          </div>

          <div className="mt-12 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            {STEPS.map((item) => (
              <div key={item.step} className="rounded-2xl border border-slate-200 bg-slate-50/60 p-6">
                <span className="font-display text-2xl font-extrabold text-indigo-600">
                  {item.step}
                </span>
                <h3 className="mt-3 font-display text-base font-bold text-navy-900">{item.title}</h3>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Calculation Integrity */}
      <section id="architecture" className="py-20">
        <div className="mx-auto max-w-5xl px-4 sm:px-6 lg:px-8">
          <div className="rounded-3xl bg-gradient-to-br from-navy-900 via-navy-800 to-indigo-900 p-8 text-white shadow-xl sm:p-12">
            <div className="grid items-center gap-8 md:grid-cols-3">
              <div className="md:col-span-2">
                <span className="inline-block rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-indigo-200">
                  Zero-Guesswork Architecture
                </span>
                <h2 className="mt-3 font-display text-2xl font-bold sm:text-3xl">
                  Deterministic Python arithmetic. Isolated AI advisor layer.
                </h2>
                <p className="mt-3 text-sm leading-relaxed text-slate-300">
                  Unlike chatbots that hallucinate slab calculations, TaxNova computes every rupee
                  of HRA, Section 80C/80D/80CCD(2), 87A rebate, marginal relief, surcharge, and
                  4% cess in modular Python rules—and clearly warns when a future FY is unverified.
                </p>
              </div>
              <div className="flex flex-col gap-3">
                <Link
                  to="/register"
                  className="inline-flex items-center justify-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-bold text-navy-900 transition hover:bg-indigo-50"
                >
                  Create Free Account
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/login"
                  className="inline-flex items-center justify-center rounded-xl border border-white/25 px-5 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
                >
                  Sign In to Dashboard
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white py-10">
        <div className="mx-auto flex max-w-7xl flex-col items-start justify-between gap-4 px-4 text-xs text-slate-500 sm:flex-row sm:items-center sm:px-6 lg:px-8">
          <div className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-navy-700" />
            <span className="font-semibold text-slate-700">
              TaxNova — AI-Powered Tax Planning &amp; Optimisation System
            </span>
          </div>
          <p>
            For educational &amp; tax-planning estimation under Indian Income Tax laws. Consult a qualified CA before filing ITR.
          </p>
        </div>
      </footer>
    </div>
  );
}
