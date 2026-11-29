# Environmental Data Sources, Standards & Limitations

## 1. External Telemetry Sources

| Domain | Provider | Endpoint | Notes |
| :--- | :--- | :--- | :--- |
| Air Quality & Spatial Grid | Open-Meteo Air Quality API (CAMS / Global Models) | `https://air-quality-api.open-meteo.com/v1/air-quality` | Hourly & current `us_aqi`, `european_aqi`, `pm2_5`, `pm10`, `no2`, `so2`, `o3`, `co`. |
| Weather & Stagnation | Open-Meteo Weather Forecast API | `https://api.open-meteo.com/v1/forecast` | Temperature, apparent temperature, humidity, 10m wind speed/direction, surface pressure, precipitation. |
| Location Geocoding | Open-Meteo Geocoding API | `https://geocoding-api.open-meteo.com/v1/search` | Global city search with timezone and coordinates, paired with a curated metro catalog. |

## 2. AQI Standard Integrity

- AirAware AI **preserves the upstream source's AQI value and scale** (`US EPA AQI`).
- It **never computes a synthetic AQI by averaging raw pollutant concentrations**, because AQI scales use pollutant-specific breakpoints and averaging intervals.
- When `us_aqi` is unavailable from the upstream feed, `aqi` stays `null` (`—` in the UI) and individual pollutant readings are shown separately alongside explicit notice.
- Regional standards such as India's **CPCB National AQI (NAQI)** and **US EPA AQI** differ in breakpoints and categories; citations and explanations always identify the scale in use.

## 3. Data Freshness States

Every response attaches an explicit `DataStatus`:
- `current`: Observation timestamp is within 3 hours.
- `delayed`: Observation timestamp is 3–12 hours old or unverified.
- `stale`: Observation timestamp is >12 hours old or served from degraded cache fallback during an upstream outage.
- `unavailable`: No measurement is available from upstream or fallback cache.
- `estimated`: Modeled or derived estimates (such as transport CO₂e savings).

## 4. Documented Limitations

- **Curbside micro-environments**: Gridded atmospheric models represent neighborhood/urban zones rather than immediate exhaust plumes beside idling traffic intersections.
- **No indoor home sensors**: Without a physical indoor monitor inside a user's home, AirAware AI cannot measure actual indoor PM2.5; all indoor advice is explicitly labeled as context-aware guidance.
- **Emission factor boundaries**: Transport savings are calculated with `Estimated emissions = Distance × Emission factor` using UK DESNZ / DEFRA 2024 & WRI/IPCC operational passenger-km benchmarks. Personal commute shifts do not measurably alter city-wide ambient AQI on their own.
