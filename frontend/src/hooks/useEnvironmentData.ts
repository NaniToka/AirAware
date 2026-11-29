import { useCallback, useEffect, useRef, useState } from "react";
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
  const activeControllerRef = useRef<AbortController | null>(null);

  const refresh = useCallback(
    async (externalSignal?: AbortSignal) => {
      activeControllerRef.current?.abort();
      const controller = new AbortController();
      activeControllerRef.current = controller;

      const onExternalAbort = () => controller.abort();
      if (externalSignal) {
        if (externalSignal.aborted) {
          controller.abort();
          return;
        }
        externalSignal.addEventListener("abort", onExternalAbort, { once: true });
      }

      setLoading(true);
      setError(null);
      try {
        const coords = {
          latitude: location.latitude,
          longitude: location.longitude,
          location_name: location.name,
        };
        const [aq, wx, tr, dec] = await Promise.all([
          api.getAirQuality({ ...coords, include_stations: true }, controller.signal),
          api.getWeather(coords, controller.signal),
          api.getTrends({ ...coords, hours: 48 }, controller.signal),
          api.evaluateDecision(coords, controller.signal),
        ]);
        if (controller.signal.aborted) return;
        setAirQuality(aq);
        setWeather(wx);
        setTrends(tr);
        setDecision(dec);
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(err instanceof Error ? err.message : "Failed to load environmental data.");
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
        externalSignal?.removeEventListener("abort", onExternalAbort);
      }
    },
    [location.latitude, location.longitude, location.name]
  );

  const loadWatchlist = useCallback(async (signal?: AbortSignal) => {
    try {
      const items = await api.compareLocations(
        ["delhi", "mumbai", "hyderabad", "bengaluru", "ho-chi-minh", "london"],
        signal
      );
      if (!signal?.aborted) {
        setWatchlist(items);
      }
    } catch {
      // Non-critical sidebar watchlist failure shouldn't block main telemetry
    }
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    void refresh(controller.signal);
    return () => controller.abort();
  }, [refresh]);

  useEffect(() => {
    const controller = new AbortController();
    void loadWatchlist(controller.signal);
    return () => controller.abort();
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
