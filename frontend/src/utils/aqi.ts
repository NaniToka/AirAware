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
    hex: "#059669",
    badgeClass: "bg-emerald-50 text-emerald-900 border-emerald-300",
    borderClass: "border-emerald-300",
    textClass: "text-emerald-800",
    iconSymbol: "●",
  },
  moderate: {
    label: "Moderate",
    shortLabel: "Moderate",
    hex: "#b45309",
    badgeClass: "bg-amber-50 text-amber-950 border-amber-300",
    borderClass: "border-amber-300",
    textClass: "text-amber-900",
    iconSymbol: "◐",
  },
  sensitive: {
    label: "Unhealthy (Sensitive)",
    shortLabel: "Sensitive",
    hex: "#c2410c",
    badgeClass: "bg-orange-50 text-orange-950 border-orange-300",
    borderClass: "border-orange-300",
    textClass: "text-orange-900",
    iconSymbol: "▲",
  },
  poor: {
    label: "Unhealthy",
    shortLabel: "Unhealthy",
    hex: "#dc2626",
    badgeClass: "bg-red-50 text-red-900 border-red-300",
    borderClass: "border-red-300",
    textClass: "text-red-800",
    iconSymbol: "◆",
  },
  very_poor: {
    label: "Very Unhealthy",
    shortLabel: "Very Poor",
    hex: "#7e22ce",
    badgeClass: "bg-purple-50 text-purple-950 border-purple-300",
    borderClass: "border-purple-300",
    textClass: "text-purple-900",
    iconSymbol: "⬢",
  },
  severe: {
    label: "Hazardous",
    shortLabel: "Hazardous",
    hex: "#be123c",
    badgeClass: "bg-rose-100 text-rose-950 border-rose-400",
    borderClass: "border-rose-400",
    textClass: "text-rose-900",
    iconSymbol: "⚠",
  },
  unknown: {
    label: "Unavailable",
    shortLabel: "Unknown",
    hex: "#765c4d",
    badgeClass: "bg-brown-50 text-brown-800 border-cream-300",
    borderClass: "border-cream-300",
    textClass: "text-brown-700",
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
        className: "bg-emerald-50 text-emerald-900 border-emerald-300",
      };
    case "delayed":
      return {
        label: "Delayed",
        className: "bg-amber-50 text-amber-950 border-amber-300",
      };
    case "stale":
      return {
        label: "Stale",
        className: "bg-orange-50 text-orange-950 border-orange-300",
      };
    case "estimated":
      return {
        label: "Estimated",
        className: "bg-brown-100 text-brown-900 border-brown-300",
      };
    default:
      return {
        label: "Unavailable",
        className: "bg-cream-200 text-brown-800 border-cream-400",
      };
  }
}
