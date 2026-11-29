import { CloudFog, Droplets, Gauge, Thermometer, Wind } from "lucide-react";
import type { WeatherResponse } from "../types/api";

interface WeatherCardProps {
  weather: WeatherResponse | null;
}

export function WeatherCard({ weather }: WeatherCardProps) {
  const risk = weather?.stagnation_risk ?? "unknown";
  const riskBadge =
    risk === "high"
      ? "bg-red-50 text-red-900 border-red-300"
      : risk === "moderate"
      ? "bg-amber-50 text-amber-950 border-amber-300"
      : risk === "low"
      ? "bg-emerald-50 text-emerald-900 border-emerald-300"
      : "bg-cream-200 text-brown-800 border-cream-400";

  return (
    <section className="airaware-card h-full flex flex-col justify-between rounded-2xl border border-cream-300 bg-white p-5 shadow-sm">
      <div>
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div className="min-w-0">
            <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
              Weather &amp; Winter Smog Risk
            </h2>
            <p className="mt-0.5 text-xs text-brown-500">
              {weather?.weather_condition ?? "Loading weather"}
            </p>
          </div>
          <span
            className={`shrink-0 whitespace-nowrap rounded-full border px-2.5 py-1 text-[11px] font-semibold ${riskBadge}`}
          >
            Stagnation: {risk.toUpperCase()}
          </span>
        </div>

        <div className="mt-4 grid grid-cols-2 gap-3">
          <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
            <div className="flex items-center gap-1.5 text-xs text-brown-600">
              <Thermometer className="h-3.5 w-3.5 shrink-0 text-brown-600" aria-hidden="true" />
              <span className="truncate">Temperature</span>
            </div>
            <p className="mt-1 whitespace-nowrap font-mono text-lg font-bold text-brown-900">
              {weather?.temperature_c !== null && weather?.temperature_c !== undefined
                ? `${weather.temperature_c} °C`
                : "—"}
            </p>
          </div>

          <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
            <div className="flex items-center gap-1.5 text-xs text-brown-600">
              <Wind className="h-3.5 w-3.5 shrink-0 text-brown-600" aria-hidden="true" />
              <span className="truncate">Wind Speed</span>
            </div>
            <p className="mt-1 whitespace-nowrap font-mono text-lg font-bold text-brown-900">
              {weather?.wind_speed_kmh !== null && weather?.wind_speed_kmh !== undefined
                ? `${weather.wind_speed_kmh} km/h`
                : "—"}
            </p>
          </div>

          <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
            <div className="flex items-center gap-1.5 text-xs text-brown-600">
              <Droplets className="h-3.5 w-3.5 shrink-0 text-brown-600" aria-hidden="true" />
              <span className="truncate">Humidity</span>
            </div>
            <p className="mt-1 whitespace-nowrap font-mono text-lg font-bold text-brown-900">
              {weather?.humidity_percent !== null && weather?.humidity_percent !== undefined
                ? `${weather.humidity_percent}%`
                : "—"}
            </p>
          </div>

          <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
            <div className="flex items-center gap-1.5 text-xs text-brown-600">
              <Gauge className="h-3.5 w-3.5 shrink-0 text-brown-600" aria-hidden="true" />
              <span className="truncate">Pressure</span>
            </div>
            <p className="mt-1 whitespace-nowrap font-mono text-lg font-bold text-brown-900">
              {weather?.surface_pressure_hpa !== null &&
              weather?.surface_pressure_hpa !== undefined
                ? `${weather.surface_pressure_hpa} hPa`
                : "—"}
            </p>
          </div>
        </div>
      </div>

      <div className="mt-4 flex items-start gap-2.5 rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs text-brown-800">
        <CloudFog className="mt-0.5 h-4 w-4 shrink-0 text-brown-600" aria-hidden="true" />
        <p className="leading-relaxed">
          {weather?.stagnation_explanation ||
            "Atmospheric dispersion diagnostics appear when weather telemetry loads."}
        </p>
      </div>
    </section>
  );
}
