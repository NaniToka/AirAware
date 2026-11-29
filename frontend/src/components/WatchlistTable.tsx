import type { CityComparisonItem, LocationRef } from "../types/api";
import { getAqiVisualMeta } from "../utils/aqi";

interface WatchlistTableProps {
  items: CityComparisonItem[];
  activeLocationId: string;
  onSelectLocation: (loc: LocationRef) => void;
}

export function WatchlistTable({
  items,
  activeLocationId,
  onSelectLocation,
}: WatchlistTableProps) {
  return (
    <section className="airaware-card rounded-2xl border border-slate-800/90 bg-[#101a2e] p-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
            Global Urban Watchlist
          </h2>
          <p className="mt-0.5 text-xs text-slate-400">
            Click any city row to inspect live telemetry &amp; recommendations.
          </p>
        </div>
      </div>

      <div
        className="watchlist-table-container"
        tabIndex={0}
        role="region"
        aria-labelledby="watchlist-caption"
      >
        <table className="watchlist-table text-start text-sm">
          <caption id="watchlist-caption" className="visually-hidden">
            Comparison of live AQI, PM2.5, temperature, and wind across monitored cities
          </caption>
          <thead>
            <tr className="border-b border-slate-800 text-xs uppercase tracking-wider text-slate-400">
              <th scope="col" className="py-2.5 pe-4 text-start font-medium">
                City
              </th>
              <th scope="col" className="py-2.5 px-3 text-start font-medium">
                US AQI
              </th>
              <th scope="col" className="py-2.5 px-3 text-start font-medium">
                PM2.5
              </th>
              <th scope="col" className="py-2.5 px-3 text-start font-medium">
                Temp
              </th>
              <th scope="col" className="py-2.5 ps-3 text-start font-medium">
                Wind
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/70">
            {items.map((row) => {
              const visual = getAqiVisualMeta(row.aqi_category);
              const isSelected = row.location.id === activeLocationId;
              return (
                <tr
                  key={row.location.id}
                  className={isSelected ? "bg-emerald-500/10" : "hover:bg-slate-800/40"}
                >
                  <td data-label="City" className="py-2.5 pe-4 font-medium text-slate-100">
                    <button
                      type="button"
                      onClick={() => onSelectLocation(row.location)}
                      className="text-start hover:text-cyan-300 focus-visible:underline"
                    >
                      {row.location.name}
                      <span className="ms-1.5 text-xs text-slate-400">
                        {row.location.country}
                      </span>
                    </button>
                  </td>
                  <td data-label="US AQI" className="py-2.5 px-3">
                    <span
                      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 font-mono text-xs font-semibold ${visual.badgeClass}`}
                    >
                      <span aria-hidden="true">{visual.iconSymbol}</span>
                      <span>{row.aqi ?? "—"}</span>
                    </span>
                  </td>
                  <td data-label="PM2.5" className="py-2.5 px-3 font-mono text-slate-300">
                    {row.pm25 !== null ? `${row.pm25.toFixed(1)} µg/m³` : "—"}
                  </td>
                  <td data-label="Temp" className="py-2.5 px-3 font-mono text-slate-300">
                    {row.temperature_c !== null ? `${row.temperature_c} °C` : "—"}
                  </td>
                  <td data-label="Wind" className="py-2.5 ps-3 font-mono text-slate-300">
                    {row.wind_speed_kmh !== null ? `${row.wind_speed_kmh} km/h` : "—"}
                  </td>
                </tr>
              );
            })}
            {items.length === 0 && (
              <tr>
                <td colSpan={5} className="py-6 text-center text-sm text-slate-400">
                  Loading city comparison telemetry...
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
