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
  us_aqi: { label: "US AQI", color: "#7c4222", unit: "AQI" },
  pm25: { label: "PM2.5", color: "#935a36", unit: "µg/m³" },
  pm10: { label: "PM10", color: "#b45309", unit: "µg/m³" },
  no2: { label: "NO₂", color: "#633219", unit: "µg/m³" },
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
    <section className="airaware-card h-full flex flex-col justify-between rounded-2xl border border-cream-300 bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
            Hourly Trajectory &amp; Exposure Windows
          </h2>
          <p className="mt-0.5 text-xs text-brown-600">
            Lowest exposure:{" "}
            <span className="font-semibold text-emerald-800">
              {trends?.lowest_exposure_window ?? "—"}
            </span>{" "}
            • Peak:{" "}
            <span className="font-semibold text-brown-800">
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
              className={`min-h-[36px] rounded-lg px-2.5 text-xs font-semibold border transition-colors ${
                metric === key
                  ? "bg-brown-600 text-white border-brown-700"
                  : "bg-cream-100 text-brown-800 border-cream-300 hover:bg-cream-200"
              }`}
            >
              {METRIC_LABELS[key].label}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-4 flex-1 min-h-[260px] w-full min-w-0">
        {chartData.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
              <defs>
                <linearGradient id="airawareTrendGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={cfg.color} stopOpacity={0.32} />
                  <stop offset="95%" stopColor={cfg.color} stopOpacity={0.03} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(124,66,34,0.12)" />
              <XAxis
                dataKey="shortHour"
                stroke="#765c4d"
                fontSize={11}
                tickLine={false}
                minTickGap={24}
              />
              <YAxis stroke="#765c4d" fontSize={11} tickLine={false} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#ffffff",
                  borderColor: "#d1bfa9",
                  borderRadius: "0.75rem",
                  color: "#2c1b12",
                  fontSize: "12px",
                  boxShadow: "0 10px 25px rgba(44,27,18,0.12)",
                }}
                formatter={(val: any) => [`${val ?? "—"} ${cfg.unit}`, cfg.label]}
                labelFormatter={(_l, payload) => payload?.[0]?.payload?.label ?? ""}
              />
              <Area
                type="monotone"
                dataKey={metric}
                stroke={cfg.color}
                strokeWidth={2.4}
                fill="url(#airawareTrendGrad)"
                connectNulls
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full min-h-[240px] items-center justify-center rounded-xl border border-dashed border-cream-300 text-sm text-brown-600">
            Hourly pollution timeline unavailable for this location.
          </div>
        )}
      </div>
    </section>
  );
}
