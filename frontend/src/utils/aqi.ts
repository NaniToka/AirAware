import type { AqiCategory, DataStatus } from "../types/api";

export interface AqiVisualMeta {
  label: string;
  shortLabel: string;
  hex: string;
  badgeClass: string;
  borderClass: string;
  textClass: string;
  iconSymbol: string;
}

const CATEGORY_META: Record<AqiCategory, AqiVisualMeta> = {
  good: {
    label: "Good",
    shortLabel: "Good",
    hex: "#10b981",
    badgeClass: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
    borderClass: "border-emerald-500/40",
    textClass: "text-emerald-300",
    iconSymbol: "●",
  },
  moderate: {
    label: "Moderate",
    shortLabel: "Moderate",
    hex: "#eab308",
    badgeClass: "bg-amber-500/15 text-amber-200 border-amber-400/40",
    borderClass: "border-amber-400/40",
    textClass: "text-amber-200",
    iconSymbol: "◐",
  },
  sensitive: {
    label: "Unhealthy (Sensitive)",
    shortLabel: "Sensitive",
    hex: "#f97316",
    badgeClass: "bg-orange-500/15 text-orange-200 border-orange-500/40",
    borderClass: "border-orange-500/40",
    textClass: "text-orange-200",
    iconSymbol: "▲",
  },
  poor: {
    label: "Unhealthy",
    shortLabel: "Unhealthy",
    hex: "#ef4444",
    badgeClass: "bg-red-500/15 text-red-200 border-red-500/40",
    borderClass: "border-red-500/40",
    textClass: "text-red-200",
    iconSymbol: "◆",
  },
  very_poor: {
    label: "Very Unhealthy",
    shortLabel: "Very Poor",
    hex: "#a855f7",
    badgeClass: "bg-purple-500/15 text-purple-200 border-purple-500/40",
    borderClass: "border-purple-500/40",
    textClass: "text-purple-200",
    iconSymbol: "⬢",
  },
  severe: {
    label: "Hazardous",
    shortLabel: "Hazardous",
    hex: "#f43f5e",
    badgeClass: "bg-rose-600/20 text-rose-200 border-rose-500/50",
    borderClass: "border-rose-500/50",
    textClass: "text-rose-200",
    iconSymbol: "⚠",
  },
  unknown: {
    label: "Unavailable",
    shortLabel: "Unknown",
    hex: "#64748b",
    badgeClass: "bg-slate-600/20 text-slate-300 border-slate-500/40",
    borderClass: "border-slate-500/40",
    textClass: "text-slate-300",
    iconSymbol: "○",
  },
};

export function getAqiVisualMeta(category: AqiCategory): AqiVisualMeta {
  return CATEGORY_META[category] ?? CATEGORY_META.unknown;
}

export function getStatusBadgeMeta(status: DataStatus): { label: string; className: string } {
  switch (status) {
    case "current":
      return {
        label: "Current",
        className: "bg-emerald-500/15 text-emerald-300 border-emerald-500/40",
      };
    case "delayed":
      return {
        label: "Delayed",
        className: "bg-amber-500/15 text-amber-200 border-amber-400/40",
      };
    case "stale":
      return {
        label: "Stale",
        className: "bg-orange-500/15 text-orange-200 border-orange-500/40",
      };
    case "estimated":
      return {
        label: "Estimated",
        className: "bg-cyan-500/15 text-cyan-200 border-cyan-500/40",
      };
    default:
      return {
        label: "Unavailable",
        className: "bg-slate-600/25 text-slate-300 border-slate-500/40",
      };
  }
}
