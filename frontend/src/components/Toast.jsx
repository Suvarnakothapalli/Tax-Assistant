import React from "react";
import { AlertCircle, CheckCircle2, X } from "lucide-react";
import { useAuth } from "../context/AuthContext";

export default function Toast() {
  const { toast, setToast } = useAuth();
  if (!toast) return null;

  const isError = toast.type === "error";

  return (
    <div className="fixed bottom-5 right-5 z-50 max-w-sm animate-fade-in">
      <div
        className={`flex items-start gap-3 rounded-2xl border px-4 py-3.5 shadow-lg ${
          isError
            ? "border-rose-200 bg-rose-50 text-rose-900"
            : "border-emerald-200 bg-emerald-50 text-emerald-900"
        }`}
      >
        {isError ? (
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
        ) : (
          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-emerald-600" />
        )}
        <p className="text-sm font-medium leading-snug">{toast.message}</p>
        <button
          onClick={() => setToast(null)}
          className="ml-2 rounded-lg p-1 text-slate-500 hover:bg-white/60 hover:text-slate-700"
          aria-label="Dismiss notification"
        >
          <X className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}
