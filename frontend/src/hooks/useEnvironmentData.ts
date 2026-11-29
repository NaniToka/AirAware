import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api";
import type {
  AirQualityResponse,
  CityComparisonItem,
  DecisionEngineOutput,
  LocationRef,
  TrendsResponse,
  WeatherResponse,
} from "../types/api";

export function useEnvironmentData(location: LocationRef) {
  const [airQuality, setAirQuality] = useState<AirQualityResponse | null>(null);
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [trends, setTrends] = useState<TrendsResponse | null>(null);
  const [decision, setDecision] = useState<DecisionEngineOutput | null>(null);
  const [watchlist, setWatchlist] = useState<CityComparisonItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const coords = {
        latitude: location.latitude,
        longitude: location.longitude,
        location_name: location.name,
      };
      const [aq, wx, tr, dec] = await Promise.all([
        api.getAirQuality({ ...coords, include_stations: true }),
        api.getWeather(coords),
        api.getTrends({ ...coords, hours: 48 }),
        api.evaluateDecision(coords),
      ]);
      setAirQuality(aq);
      setWeather(wx);
      setTrends(tr);
      setDecision(dec);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load environmental data.");
    } finally {
      setLoading(false);
    }
  }, [location.latitude, location.longitude, location.name]);

  const loadWatchlist = useCallback(async () => {
    try {
      const items = await api.compareLocations([
        "delhi",
        "mumbai",
        "hyderabad",
        "bengaluru",
        "ho-chi-minh",
        "london",
      ]);
      setWatchlist(items);
    } catch {
      // Non-critical sidebar watchlist failure shouldn't block main telemetry
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    void loadWatchlist();
  }, [loadWatchlist]);

  return {
    airQuality,
    weather,
    trends,
    decision,
    watchlist,
    loading,
    error,
    refresh,
  };
}
