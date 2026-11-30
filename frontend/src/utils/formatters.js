/**
 * Indian Rupee and percentage formatting utilities.
 */

export function formatINR(value) {
  const num = Number(value || 0);
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(Math.round(num));
}

export function formatNumberIN(value) {
  const num = Number(value || 0);
  return new Intl.NumberFormat("en-IN", {
    maximumFractionDigits: 0,
  }).format(Math.round(num));
}

export function formatPercent(value) {
  const num = Number(value || 0);
  return `${num.toFixed(1)}%`;
}

export function formatDateTime(isoString) {
  if (!isoString) return "-";
  const normalized = isoString.includes("T") ? isoString : isoString.replace(" ", "T") + "Z";
  const date = new Date(normalized);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleString("en-IN", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
