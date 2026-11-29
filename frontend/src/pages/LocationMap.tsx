import { useState } from "react";
import { MapPin, Navigation, Search } from "lucide-react";
import { LocationLeafletMap } from "../components/LocationLeafletMap";
import { WatchlistTable } from "../components/WatchlistTable";
import { api } from "../services/api";
import type { AirQualityResponse, CityComparisonItem, LocationRef } from "../types/api";
import { getAqiVisualMeta } from "../utils/aqi";

interface LocationMapPageProps {
  location: LocationRef;
  airQuality: AirQualityResponse | null;
  watchlist: CityComparisonItem[];
  onSelectLocation: (loc: LocationRef) => void;
  onAnnounce: (msg: string) => void;
}

export function LocationMapPage({
  location,
  airQuality,
  watchlist,
  onSelectLocation,
  onAnnounce,
}: LocationMapPageProps) {
  const [query, setQuery] = useState("");
  const [searchResults, setSearchResults] = useState<LocationRef[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const found = await api.searchLocations(query, 10);
      setSearchResults(found);
      onAnnounce(`Loaded ${found.length} cities matching your search.`);
    } finally {
      setLoading(false);
    }
  };

  const handleBrowserGeo = () => {
    if (!navigator.geolocation) {
      onAnnounce("Geolocation is unavailable in this browser.");
      return;
    }
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        onSelectLocation({
          id: "browser-geo",
          name: "Current Browser Location",
          country: "",
          latitude: Number(pos.coords.latitude.toFixed(4)),
          longitude: Number(pos.coords.longitude.toFixed(4)),
          timezone_name: "auto",
        });
      },
      () => onAnnounce("Browser geolocation permission denied.")
    );
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-brown-900">
            Smart Location Intelligence &amp; Spatial Map
          </h1>
          <p className="mt-1 text-sm text-brown-600">
            Inspect nearby spatial grid nodes, search global cities, or compare urban hubs without storing exact location history.
          </p>
        </div>

        <button
          type="button"
          onClick={handleBrowserGeo}
          className="min-h-[44px] inline-flex items-center gap-2 rounded-xl border border-brown-300 bg-white px-4 text-xs font-semibold text-brown-800 hover:bg-cream-200"
        >
          <Navigation className="h-4 w-4 text-brown-600" aria-hidden="true" />
          <span>Locate Me (Optional Permission)</span>
        </button>
      </div>

      <search className="block rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
        <form onSubmit={handleSearch} className="flex flex-wrap gap-3">
          <div className="flex-1 min-w-[220px]">
            <label htmlFor="map-city-search" className="block text-xs font-semibold text-brown-700 mb-1">
              Search any city worldwide
            </label>
            <input
              id="map-city-search"
              type="search"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g., Delhi, Mumbai, Hyderabad, London, Beijing..."
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3.5 text-sm text-brown-900 placeholder:text-brown-400"
            />
          </div>
          <div className="flex items-end">
            <button
              type="submit"
              disabled={loading}
              className="min-h-[46px] inline-flex items-center gap-2 rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white hover:bg-brown-700"
            >
              <Search className="h-4 w-4" aria-hidden="true" />
              <span>{loading ? "Searching..." : "Search Locations"}</span>
            </button>
          </div>
        </form>

        {searchResults.length > 0 && (
          <div className="mt-4 grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {searchResults.map((city) => (
              <button
                key={city.id}
                type="button"
                onClick={() => onSelectLocation(city)}
                className="min-h-[48px] flex items-center justify-between rounded-xl border border-cream-300 bg-cream-100 px-3.5 py-2 text-start hover:border-brown-500 hover:bg-cream-200"
              >
                <div>
                  <p className="text-sm font-semibold text-brown-900">{city.name}</p>
                  <p className="text-xs text-brown-600">
                    {city.region ? `${city.region}, ` : ""}
                    {city.country}
                  </p>
                </div>
                <MapPin className="h-4 w-4 text-brown-600 shrink-0" aria-hidden="true" />
              </button>
            ))}
          </div>
        )}
      </search>

      <LocationLeafletMap location={location} airQuality={airQuality} heightClass="h-[420px]" />

      {/* Spatial Grid Nodes */}
      <section className="space-y-3">
        <h2 className="text-base font-bold text-brown-900">
          Nearby Spatial Grid Zones Around {location.name}
        </h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
          {(airQuality?.nearby_stations ?? []).map((st) => {
            const meta = getAqiVisualMeta(st.category);
            return (
              <article
                key={st.station_id}
                className="airaware-card rounded-2xl border border-cream-300 bg-white p-3.5 shadow-sm"
              >
                <p className="text-xs font-semibold text-brown-800 truncate">{st.name}</p>
                <div className="mt-2 flex items-center justify-between">
                  <span className="font-mono text-2xl font-bold text-brown-900">
                    {st.us_aqi ?? "—"}
                  </span>
                  <span
                    className={`rounded-full border px-2 py-0.5 text-[11px] font-semibold ${meta.badgeClass}`}
                  >
                    {meta.shortLabel}
                  </span>
                </div>
                <p className="mt-1.5 text-[11px] text-brown-600 font-mono">
                  PM2.5: {st.pm25 !== null ? `${st.pm25} µg/m³` : "—"}
                </p>
              </article>
            );
          })}
        </div>
      </section>

      <WatchlistTable
        items={watchlist}
        activeLocationId={location.id}
        onSelectLocation={onSelectLocation}
      />
    </div>
  );
}
