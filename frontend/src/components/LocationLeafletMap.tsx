import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import type { AirQualityResponse, LocationRef, StationReading } from "../types/api";
import { getAqiVisualMeta } from "../utils/aqi";

interface LocationLeafletMapProps {
  location: LocationRef;
  airQuality: AirQualityResponse | null;
  heightClass?: string;
}

export function LocationLeafletMap({
  location,
  airQuality,
  heightClass = "h-80",
}: LocationLeafletMapProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);
  const layerGroupRef = useRef<L.LayerGroup | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;
    const map = L.map(containerRef.current, {
      center: [location.latitude, location.longitude],
      zoom: 11,
      zoomControl: true,
    });

    L.tileLayer("https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png", {
      attribution: "&copy; OpenStreetMap contributors &copy; CARTO",
      maxZoom: 18,
    }).addTo(map);

    layerGroupRef.current = L.layerGroup().addTo(map);
    mapRef.current = map;

    return () => {
      map.remove();
      mapRef.current = null;
      layerGroupRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    const group = layerGroupRef.current;
    if (!map || !group) return;

    map.setView([location.latitude, location.longitude], 11, { animate: true });
    group.clearLayers();

    const stations: StationReading[] =
      airQuality?.nearby_stations && airQuality.nearby_stations.length > 0
        ? airQuality.nearby_stations
        : [
            {
              station_id: location.id,
              name: location.name,
              latitude: location.latitude,
              longitude: location.longitude,
              us_aqi: airQuality?.aqi ?? null,
              pm25:
                airQuality?.pollutants.find((p) => p.code === "pm2_5")?.value ?? null,
              category: airQuality?.aqi_category ?? "unknown",
              source_type: "primary_location",
            },
          ];

    for (const st of stations) {
      const meta = getAqiVisualMeta(st.category);
      const badgeLabel = st.us_aqi !== null ? String(st.us_aqi) : "—";
      const icon = L.divIcon({
        className: "airaware-map-pin",
        html: `<div style="background:${meta.hex};color:#07101f;font-weight:700;font-size:11px;min-width:32px;height:26px;padding:0 6px;border-radius:9999px;display:flex;align-items:center;justify-content:center;border:2px solid #0b1220;box-shadow:0 4px 12px rgba(0,0,0,0.45);">${badgeLabel}</div>`,
        iconSize: [36, 28],
        iconAnchor: [18, 14],
      });

      const marker = L.marker([st.latitude, st.longitude], { icon });
      marker.bindPopup(
        `<div style="font-family:system-ui,sans-serif;min-width:160px;">
          <strong>${st.name}</strong><br/>
          <span>US AQI: <strong>${badgeLabel}</strong> (${meta.label})</span><br/>
          <span>PM2.5: ${st.pm25 !== null ? `${st.pm25} µg/m³` : "Unavailable"}</span><br/>
          <small style="color:#64748b;">Source: ${st.source_type}</small>
        </div>`
      );
      marker.addTo(group);
    }
  }, [location, airQuality]);

  return (
    <div className="relative overflow-hidden rounded-2xl border border-slate-800/90 bg-[#09111f]">
      <div
        ref={containerRef}
        className={`w-full ${heightClass}`}
        role="region"
        aria-label={`Interactive air quality map centered on ${location.name}`}
      />
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-800 bg-[#0b1220] px-4 py-2 text-[11px] text-slate-400">
        <span>Map markers display Open-Meteo spatial grid AQI nodes around {location.name}.</span>
        <div className="flex items-center gap-3">
          <span className="text-emerald-300">● Good (0–50)</span>
          <span className="text-amber-300">◐ Mod (51–100)</span>
          <span className="text-orange-300">▲ USG (101–150)</span>
          <span className="text-red-300">◆ Unhealthy (151+)</span>
        </div>
      </div>
    </div>
  );
}
