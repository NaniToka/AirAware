import { useState } from "react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { TrendsResponse } from "../types/api";

interface TrendChartProps {
  trends: TrendsResponse | null;
}

type MetricKey = "us_aqi" | "pm25" | "pm10" | "no2";

const METRIC_LABELS: Record<MetricKey, { label: string; color: string; unit: string }> = {
  us_aqi: { label: "US AQI", color: "#22d3ee", unit: "AQI" },
  pm25: { label: "PM2.5", color: "#10b981", unit: "µg/m³" },
  pm10: { label: "PM10", color: "#f59e0b", unit: "µg/m³" },
  no2: { label: "NO₂", color: "#a855f7", unit: "µg/m³" },
};

export function TrendChart({ trends }: TrendChartProps) {
  const [metric, setMetric] = useState<MetricKey>("us_aqi");
  const cfg = METRIC_LABELS[metric];

  const chartData = (trends?.points ?? []).slice(-36).map((pt) => ({
    label: pt.hour_label.replace(" UTC", ""),
    shortHour: pt.hour_label.slice(7, 12),
    us_aqi: pt.us_aqi,
    pm25: pt.pm25,
    pm10: pt.pm10,
    no2: pt.no2,
    isForecast: pt.is_forecast,
  }));

  return (
    <section className="airaware-card rounded-2xl border border-slate-800/90 bg-[#101a2e] p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Hourly Trajectory &amp; Exposure Windows
          </h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Lowest modeled exposure:{" "}
            <span className="font-medium text-emerald-300">
              {trends?.lowest_exposure_window ?? "—"}
            </span>{" "}
            • Peak:{" "}
            <span className="font-medium text-orange-300">
              {trends?.peak_pollution_window ?? "—"}
            </span>
          </p>
        </div>

        <div className="flex flex-wrap gap-1.5" role="group" aria-label="Trend metric selector">
          {(Object.keys(METRIC_LABELS) as MetricKey[]).map((key) => (
            <button
              key={key}
              type="button"
              onClick={() => setMetric(key)}
              aria-pressed={metric === key}
              className={`min-h-[36px] rounded-lg px-2.5 text-xs font-medium border ${
                metric === key
                  ? "bg-cyan-500/15 text-cyan-200 border-cyan-400/50"
                  : "bg-[#0d1628] text-slate-300 border-slate-700/80 hover:border-slate-500"
              }`}
            >
              {METRIC_LABELS[key].label}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-4 h-64 w-full min-w-0">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
              <defs>
                <linearGradient id="airawareTrendGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={cfg.color} stopOpacity={0.38} />
                  <stop offset="95%" stopColor={cfg.color} stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(148,163,184,0.14)" />
              <XAxis
                dataKey="shortHour"
                stroke="#94a3b8"
                fontSize={11}
                tickLine={false}
                minTickGap={24}
              />
              <YAxis stroke="#94a3b8" fontSize={11} tickLine={false} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#0b1220",
                  borderColor: "rgba(56,189,248,0.35)",
                  borderRadius: "0.75rem",
                  color: "#f1f5f9",
                  fontSize: "12px",
                }}
                formatter={(val: any) => [`${val ?? "—"} ${cfg.unit}`, cfg.label]}
                labelFormatter={(_l, payload) => payload?.[0]?.payload?.label ?? ""}
              />
              <Area
                type="monotone"
                dataKey={metric}
                stroke={cfg.color}
                strokeWidth={2.2}
                fill="url(#airawareTrendGrad)"
                connectNulls
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full items-center justify-center rounded-xl border border-dashed border-slate-800 text-sm text-slate-400">
            Hourly pollution timeline unavailable for this location.
          </div>
        )}
      </div>
    </section>
  );
}
