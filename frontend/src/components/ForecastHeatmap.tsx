import type { TrendsResponse } from "../types/api";

interface ForecastHeatmapProps {
  trends: TrendsResponse | null;
}

function cellTone(aqi: number | null): { bg: string; text: string } {
  if (aqi === null) return { bg: "bg-slate-800/60", text: "text-slate-400" };
  if (aqi <= 50) return { bg: "bg-emerald-500/25 border-emerald-500/40", text: "text-emerald-200" };
  if (aqi <= 100) return { bg: "bg-amber-500/25 border-amber-400/40", text: "text-amber-200" };
  if (aqi <= 150) return { bg: "bg-orange-500/25 border-orange-500/40", text: "text-orange-200" };
  if (aqi <= 200) return { bg: "bg-red-500/30 border-red-500/45", text: "text-red-100" };
  return { bg: "bg-purple-500/35 border-purple-500/50", text: "text-purple-100" };
}

export function ForecastHeatmap({ trends }: ForecastHeatmapProps) {
  const recent = (trends?.points ?? []).slice(-24);

  return (
    <section className="airaware-card rounded-2xl border border-slate-800/90 bg-[#101a2e] p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            24-Hour Exposure Matrix
          </h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Scan hourly US AQI intensity to time errands &amp; ventilation windows.
          </p>
        </div>
        <div className="flex items-center gap-2 text-[11px] text-slate-400">
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-emerald-500/60" aria-hidden="true" />
            ≤50
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-amber-400/60" aria-hidden="true" />
            51–100
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-orange-500/60" aria-hidden="true" />
            101–150
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-red-500/70" aria-hidden="true" />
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
                <p className="text-[10px] font-medium text-slate-300">
                  {pt.hour_label.slice(7, 12)}
                </p>
                <p className={`mt-0.5 font-mono text-sm font-bold ${tone.text}`}>
                  {pt.us_aqi ?? "—"}
                </p>
                <p className="text-[10px] text-slate-400">
                  {pt.is_forecast ? "Fcst" : "Obs"}
                </p>
              </div>
            );
          })}
        </div>
      ) : (
        <p className="mt-4 text-sm text-slate-400">Hourly forecast matrix unavailable.</p>
      )}
    </section>
  );
}
