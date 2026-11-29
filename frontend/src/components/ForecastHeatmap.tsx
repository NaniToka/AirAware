import type { TrendsResponse } from "../types/api";

interface ForecastHeatmapProps {
  trends: TrendsResponse | null;
}

function cellTone(aqi: number | null): { bg: string; text: string } {
  if (aqi === null) return { bg: "bg-cream-100 border-cream-300", text: "text-brown-600" };
  if (aqi <= 50) return { bg: "bg-emerald-50 border-emerald-300", text: "text-emerald-900" };
  if (aqi <= 100) return { bg: "bg-amber-50 border-amber-300", text: "text-amber-950" };
  if (aqi <= 150) return { bg: "bg-orange-50 border-orange-300", text: "text-orange-950" };
  if (aqi <= 200) return { bg: "bg-red-50 border-red-300", text: "text-red-900" };
  return { bg: "bg-purple-50 border-purple-300", text: "text-purple-950" };
}

export function ForecastHeatmap({ trends }: ForecastHeatmapProps) {
  const recent = (trends?.points ?? []).slice(-24);

  return (
    <section className="airaware-card rounded-2xl border border-cream-300 bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
            24-Hour Exposure Matrix
          </h2>
          <p className="mt-0.5 text-xs text-brown-500">
            Scan hourly US AQI intensity to time errands &amp; ventilation windows.
          </p>
        </div>
        <div className="flex items-center gap-2.5 text-[11px] font-medium text-brown-700">
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-emerald-500" aria-hidden="true" />
            ≤50
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-amber-500" aria-hidden="true" />
            51–100
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-orange-500" aria-hidden="true" />
            101–150
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-red-600" aria-hidden="true" />
            151+
          </span>
        </div>
      </div>

      {recent.length > 0 ? (
        <div className="mt-4 grid grid-cols-4 gap-2 sm:grid-cols-6 md:grid-cols-8 xl:grid-cols-12">
          {recent.map((pt) => {
            const tone = cellTone(pt.us_aqi);
            return (
              <div
                key={pt.timestamp}
                className={`rounded-xl border px-2 py-2 text-center ${tone.bg}`}
                title={`${pt.hour_label}: AQI ${pt.us_aqi ?? "Unavailable"}, PM2.5 ${pt.pm25 ?? "—"} µg/m³`}
              >
                <p className="text-[10px] font-semibold text-brown-700">
                  {pt.hour_label.slice(7, 12)}
                </p>
                <p className={`mt-0.5 font-mono text-sm font-bold ${tone.text}`}>
                  {pt.us_aqi ?? "—"}
                </p>
                <p className="text-[10px] text-brown-500">
                  {pt.is_forecast ? "Fcst" : "Obs"}
                </p>
              </div>
            );
          })}
        </div>
      ) : (
        <p className="mt-4 text-sm text-brown-600">Hourly forecast matrix unavailable.</p>
      )}
    </section>
  );
}
