import { useCallback, useEffect, useState } from "react";
import { api, getStoredToken, setStoredToken } from "../services/api";
import type {
  AuthSessionResponse,
  LocationRef,
  SupportedLanguage,
  UserPreferencesPayload,
} from "../types/api";

const DEFAULT_PREFERENCES: UserPreferencesPayload = {
  preferred_language: "en",
  preferred_location: {
    id: "delhi",
    name: "New Delhi",
    country: "India",
    region: "Delhi NCR",
    latitude: 28.6139,
    longitude: 77.209,
    timezone_name: "Asia/Kolkata",
  },
  persona: "family",
  commute_mode: "public_bus",
  commute_duration_minutes: 35,
  work_schedule: { start_hour: 9, end_hour: 17, days: "mon-fri" },
  activity_preferences: {
    outdoor_frequency: "daily",
    preferred_window: "morning",
    intensity: "moderate",
    household_size: 3,
  },
  indoor_resources: {
    has_air_purifier: false,
    has_kitchen_exhaust: true,
    housing_type: "apartment",
    can_control_windows: true,
    cooking_smoke_level: "moderate",
    uses_incense_or_candles: false,
  },
  accessibility_preferences: {
    simple_language: true,
    high_contrast_charts: false,
  },
};

export function useAirAwareSession() {
  const [session, setSession] = useState<AuthSessionResponse | null>(null);
  const [preferences, setPreferences] = useState<UserPreferencesPayload>(DEFAULT_PREFERENCES);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const bootstrap = useCallback(async () => {
    try {
      const token = getStoredToken();
      let activeSession: AuthSessionResponse;
      if (token) {
        try {
          activeSession = await api.getMe();
        } catch {
          activeSession = await api.createSession("en");
        }
      } else {
        activeSession = await api.createSession("en");
      }
      setStoredToken(activeSession.access_token);
      setSession(activeSession);
      const prefs = await api.getPreferences();
      setPreferences(prefs);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not initialize workspace session.");
    } finally {
      setReady(true);
    }
  }, []);

  useEffect(() => {
    void bootstrap();
  }, [bootstrap]);

  const savePreferences = useCallback(async (nextPrefs: UserPreferencesPayload) => {
    setPreferences(nextPrefs);
    try {
      const updated = await api.updatePreferences(nextPrefs);
      setPreferences(updated);
      return updated;
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save preferences.");
      return nextPrefs;
    }
  }, []);

  const selectLocation = useCallback(
    async (loc: LocationRef) => {
      const next: UserPreferencesPayload = {
        ...preferences,
        preferred_location: loc,
      };
      return savePreferences(next);
    },
    [preferences, savePreferences]
  );

  const setLanguage = useCallback(
    async (lang: SupportedLanguage) => {
      const next: UserPreferencesPayload = {
        ...preferences,
        preferred_language: lang,
      };
      return savePreferences(next);
    },
    [preferences, savePreferences]
  );

  return {
    session,
    preferences,
    ready,
    error,
    savePreferences,
    selectLocation,
    setLanguage,
    refreshSession: bootstrap,
  };
}
