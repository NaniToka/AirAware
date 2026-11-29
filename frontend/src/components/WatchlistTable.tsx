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
    <section className="airaware-card h-full flex flex-col justify-between rounded-2xl border border-cream-300 bg-white p-5 shadow-sm">
      <div>
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
              Global Urban Watchlist
            </h2>
            <p className="mt-0.5 text-xs text-brown-500">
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
          <table className="watchlist-table text-start text-xs sm:text-sm">
            <caption id="watchlist-caption" className="visually-hidden">
              Comparison of live AQI, PM2.5, temperature, and wind across monitored cities
            </caption>
            <thead>
              <tr className="border-b border-cream-300 text-[11px] uppercase tracking-wider text-brown-600">
                <th scope="col" className="py-2 pe-2 text-start font-semibold">
                  City
                </th>
                <th scope="col" className="py-2 px-2 text-start font-semibold">
                  US AQI
                </th>
                <th scope="col" className="py-2 px-2 text-start font-semibold">
                  PM2.5
                </th>
                <th scope="col" className="py-2 px-2 text-start font-semibold">
                  Temp
                </th>
                <th scope="col" className="py-2 ps-2 text-start font-semibold">
                  Wind
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-cream-200">
              {items.map((row) => {
                const visual = getAqiVisualMeta(row.aqi_category);
                const isSelected = row.location.id === activeLocationId;
                return (
                  <tr
                    key={row.location.id}
                    className={
                      isSelected ? "bg-brown-100/80" : "hover:bg-cream-100"
                    }
                  >
                    <td data-label="City" className="py-2.5 pe-2 font-medium text-brown-900">
                      <button
                        type="button"
                        onClick={() => onSelectLocation(row.location)}
                        className="text-start font-semibold hover:text-brown-600 focus-visible:underline"
                      >
                        {row.location.name}
                        <span className="ms-1 text-[11px] font-normal text-brown-500">
                          {row.location.country}
                        </span>
                      </button>
                    </td>
                    <td data-label="US AQI" className="py-2.5 px-2 whitespace-nowrap">
                      <span
                        className={`inline-flex items-center gap-1 rounded-full border px-2 py-0.5 font-mono text-xs font-semibold ${visual.badgeClass}`}
                      >
                        <span aria-hidden="true">{visual.iconSymbol}</span>
                        <span>{row.aqi ?? "—"}</span>
                      </span>
                    </td>
                    <td
                      data-label="PM2.5"
                      className="py-2.5 px-2 whitespace-nowrap font-mono text-xs text-brown-800"
                    >
                      {row.pm25 !== null ? `${row.pm25.toFixed(1)} µg/m³` : "—"}
                    </td>
                    <td
                      data-label="Temp"
                      className="py-2.5 px-2 whitespace-nowrap font-mono text-xs text-brown-800"
                    >
                      {row.temperature_c !== null ? `${row.temperature_c} °C` : "—"}
                    </td>
                    <td
                      data-label="Wind"
                      className="py-2.5 ps-2 whitespace-nowrap font-mono text-xs text-brown-800"
                    >
                      {row.wind_speed_kmh !== null ? `${row.wind_speed_kmh} km/h` : "—"}
                    </td>
                  </tr>
                );
              })}
              {items.length === 0 && (
                <tr>
                  <td colSpan={5} className="py-6 text-center text-sm text-brown-600">
                    Loading city comparison telemetry...
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}
