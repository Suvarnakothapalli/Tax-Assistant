import React from "react";

export default function RegimeBadge({ regime }) {
  const isNew = regime === "new";
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${
        isNew
          ? "bg-indigo-50 text-indigo-700 ring-1 ring-indigo-200"
          : "bg-sky-50 text-sky-800 ring-1 ring-sky-200"
      }`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${isNew ? "bg-indigo-600" : "bg-sky-600"}`} />
      {isNew ? "New Regime" : "Old Regime"}
    </span>
  );
}
