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
      center: [28.6139, 77.209],
      zoom: 11,
      zoomControl: true,
    });

    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 19,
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
        html: `<div style="background:${meta.hex};color:#ffffff;font-weight:700;font-size:11px;min-width:32px;height:26px;padding:0 6px;border-radius:9999px;display:flex;align-items:center;justify-content:center;border:2px solid #ffffff;box-shadow:0 3px 10px rgba(44,27,18,0.35);">${badgeLabel}</div>`,
        iconSize: [36, 28],
        iconAnchor: [18, 14],
      });

      const marker = L.marker([st.latitude, st.longitude], { icon });
      marker.bindPopup(
        `<div style="font-family:system-ui,sans-serif;min-width:160px;color:#2c1b12;">
          <strong>${st.name}</strong><br/>
          <span>US AQI: <strong>${badgeLabel}</strong> (${meta.label})</span><br/>
          <span>PM2.5: ${st.pm25 !== null ? `${st.pm25} µg/m³` : "Unavailable"}</span><br/>
          <small style="color:#765c4d;">Source: ${st.source_type}</small>
        </div>`
      );
      marker.addTo(group);
    }
  }, [location, airQuality]);

  return (
    <div className="relative isolate flex h-full flex-col overflow-hidden rounded-2xl border border-cream-300 bg-white shadow-sm">
      <div
        ref={containerRef}
        className={`w-full flex-1 ${heightClass}`}
        role="region"
        aria-label={`Interactive air quality map centered on ${location.name}`}
      />
      <div className="flex flex-wrap items-center justify-between gap-2 border-t border-cream-300 bg-cream-100 px-4 py-2.5 text-[11px] font-medium text-brown-700">
        <span>Open-Meteo spatial grid nodes around {location.name}.</span>
        <div className="flex flex-wrap items-center gap-3">
          <span className="text-emerald-800 whitespace-nowrap">● Good (0–50)</span>
          <span className="text-amber-800 whitespace-nowrap">◐ Mod (51–100)</span>
          <span className="text-orange-800 whitespace-nowrap">▲ USG (101–150)</span>
          <span className="text-red-800 whitespace-nowrap">◆ Unhealthy (151+)</span>
        </div>
      </div>
    </div>
  );
}
