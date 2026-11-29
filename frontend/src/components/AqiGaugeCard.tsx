import { AlertTriangle, Clock } from "lucide-react";
import type { AirQualityResponse } from "../types/api";
import { getAqiVisualMeta, getStatusBadgeMeta } from "../utils/aqi";
import { formatTimestamp } from "../utils/formatters";

interface AqiGaugeCardProps {
  data: AirQualityResponse | null;
  loading: boolean;
}

export function AqiGaugeCard({ data, loading }: AqiGaugeCardProps) {
  const category = data?.aqi_category ?? "unknown";
  const visual = getAqiVisualMeta(category);
  const statusMeta = getStatusBadgeMeta(data?.status ?? "unavailable");
  const aqiVal = data?.aqi ?? null;

  // Map AQI 0-350 onto semi-circular gauge stroke dasharray
  const radius = 72;
  const circumference = Math.PI * radius;
  const ratio = aqiVal !== null ? Math.min(Math.max(aqiVal / 350, 0.04), 1) : 0;
  const dashOffset = circumference * (1 - ratio);

  return (
    <section className="airaware-card h-full flex flex-col justify-between rounded-2xl border border-slate-800/90 bg-[#101a2e] p-5 shadow-lg">
      <div>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Live Air Quality Index
            </h2>
            <p className="mt-0.5 text-xs text-slate-400">
              {data?.aqi_standard ?? "US EPA AQI (Open-Meteo)"}
            </p>
          </div>
          <span
            className={`inline-flex shrink-0 items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-medium ${statusMeta.className}`}
          >
            <Clock className="h-3 w-3" aria-hidden="true" />
            <span>{loading ? "Syncing..." : statusMeta.label}</span>
          </span>
        </div>

        <div className="mt-4 flex flex-col items-center">
          <div className="relative flex flex-col items-center">
            <svg
              viewBox="0 0 180 104"
              className="h-32 w-56"
              role="img"
              aria-label={
                aqiVal !== null
                  ? `Air Quality Index ${aqiVal}, ${visual.label}`
                  : "Air Quality Index unavailable"
              }
            >
              <path
                d="M 18 92 A 72 72 0 0 1 162 92"
                fill="none"
                stroke="rgba(148,163,184,0.18)"
                strokeWidth="12"
                strokeLinecap="round"
              />
              {aqiVal !== null && (
                <path
                  d="M 18 92 A 72 72 0 0 1 162 92"
                  fill="none"
                  stroke={visual.hex}
                  strokeWidth="12"
                  strokeLinecap="round"
                  strokeDasharray={circumference}
                  strokeDashoffset={dashOffset}
                />
              )}
            </svg>
            <div className="-mt-12 flex flex-col items-center text-center">
              <p className="font-mono text-4xl font-bold leading-none tracking-tight text-slate-100">
                {aqiVal !== null ? aqiVal : "—"}
              </p>
              <span
                className={`mt-2.5 inline-flex items-center justify-center gap-1.5 rounded-full border px-3 py-1 text-center text-xs font-semibold ${visual.badgeClass}`}
              >
                <span aria-hidden="true">{visual.iconSymbol}</span>
                <span>{data?.category_label ?? "Unavailable"}</span>
              </span>
            </div>
          </div>
        </div>

        <p className="mt-4 text-sm text-slate-300 leading-relaxed">
          {data?.health_advisory_summary ??
            "Connect to live telemetry to inspect air quality guidance."}
        </p>

        {data?.data_notice && (
          <div className="mt-3 flex items-start gap-2 rounded-xl border border-amber-500/30 bg-amber-500/10 p-2.5 text-xs text-amber-200">
            <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
            <span>{data.data_notice}</span>
          </div>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-800 pt-3 text-xs text-slate-400">
        <span>
          Observed: {formatTimestamp(data?.observation_timestamp, data?.location.timezone_name)}
        </span>
        {data?.dominant_pollutant && (
          <span className="font-mono text-cyan-300">
            Driver: {data.dominant_pollutant.replace("_", ".")}
          </span>
        )}
      </div>
    </section>
  );
}
