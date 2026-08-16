/**
 * Number and Currency Formatting Utilities (INR ₹ formatting).
 */

export function formatCurrencyINR(amount) {
  if (amount === undefined || amount === null || isNaN(amount)) return "₹0";

  const num = Number(amount);

  // Large business revenue values in Crores
  if (num >= 10000000) {
    const crores = num / 10000000;
    return `₹${crores.toLocaleString("en-IN", { maximumFractionDigits: 2 })} Cr`;
  }

  // Large business values in Lakhs
  if (num >= 100000) {
    const lakhs = num / 100000;
    return `₹${lakhs.toLocaleString("en-IN", { maximumFractionDigits: 2 })} L`;
  }

  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 2,
  }).format(num);
}

export function formatPercent(val, decimals = 1) {
  if (val === undefined || val === null || isNaN(val)) return "0.0%";
  const num = Number(val);
  // If decimal between 0 and 1, convert to %
  const pct = num <= 1.0 && num >= 0.0 ? num * 100 : num;
  return `${pct.toFixed(decimals)}%`;
}

export function formatNumber(val) {
  if (val === undefined || val === null || isNaN(val)) return "0";
  return Number(val).toLocaleString("en-IN");
}
