import type {
  AirQualityResponse,
  AssistantChatResponse,
  AuthSessionResponse,
  CityComparisonItem,
  DailyPlannerResponse,
  DecisionEngineOutput,
  EmissionFactorInfo,
  ImpactCalculateResponse,
  IndoorGuidanceResponse,
  KnowledgeSourceCitation,
  LocationRef,
  SupportedLanguage,
  SustainableAlternativeCard,
  TrendsResponse,
  UserPreferencesPayload,
  WeatherResponse,
} from "../types/api";

const TOKEN_STORAGE_KEY = "airaware_session_token";
const API_BASE = "/api/v1";

export class ApiClientError extends Error {
  status: number;
  code: string;

  constructor(message: string, status = 500, code = "api_error", options?: ErrorOptions) {
    super(message, options);
    this.name = "ApiClientError";
    this.status = status;
    this.code = code;
  }
}

export function getStoredToken(): string | null {
  try {
    return window.localStorage.getItem(TOKEN_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function setStoredToken(token: string | null): void {
  try {
    if (token) {
      window.localStorage.setItem(TOKEN_STORAGE_KEY, token);
    } else {
      window.localStorage.removeItem(TOKEN_STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors in restricted browsing contexts
  }
}

async function requestJson<T>(
  path: string,
  options: {
    method?: string;
    body?: unknown;
    query?: Record<string, string | number | boolean | undefined>;
    timeoutMs?: number;
    signal?: AbortSignal;
  } = {}
): Promise<T> {
  const url = new URL(`${API_BASE}${path}`, window.location.origin);
  if (options.query) {
    for (const [key, val] of Object.entries(options.query)) {
      if (val !== undefined && val !== null && val !== "") {
        url.searchParams.set(key, String(val));
      }
    }
  }

  const deadline =
    typeof AbortSignal.timeout === "function"
      ? AbortSignal.timeout(options.timeoutMs ?? 15000)
      : undefined;
  const signal =
    options.signal && deadline && typeof AbortSignal.any === "function"
      ? AbortSignal.any([options.signal, deadline])
      : options.signal ?? deadline;

  const headers: Record<string, string> = {
    Accept: "application/json",
  };
  if (options.body !== undefined) {
    headers["Content-Type"] = "application/json";
  }
  const token = getStoredToken();
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response: Response;
  try {
    response = await fetch(url.toString(), {
      method: options.method ?? "GET",
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      signal,
    });
  } catch (err) {
    throw new ApiClientError(
      "Network request failed or timed out while contacting AirAware API.",
      0,
      "network_error",
      { cause: err }
    );
  }

  if (!response.ok) {
    let message =
      response.status >= 500
        ? `Backend API unavailable (${response.status}). Ensure FastAPI is running on port 8000.`
        : `Request failed (${response.status})`;
    let code = "http_error";
    try {
      const payload = await response.json();
      if (payload?.error?.message) {
        message = payload.error.message;
        code = payload.error.code ?? code;
      }
    } catch {
      // Keep fallback status message when proxy fails without JSON payload
    }
    throw new ApiClientError(message, response.status, code);
  }

  return (await response.json()) as T;
}

export const api = {
  createSession: (preferredLanguage: SupportedLanguage = "en") =>
    requestJson<AuthSessionResponse>("/auth/session", {
      method: "POST",
      query: { preferred_language: preferredLanguage },
    }),

  register: (payload: {
    email: string;
    password: string;
    display_name: string;
    preferred_language: SupportedLanguage;
  }) =>
    requestJson<AuthSessionResponse>("/auth/register", {
      method: "POST",
      body: payload,
    }),

  login: (payload: { email: string; password: string }) =>
    requestJson<AuthSessionResponse>("/auth/login", {
      method: "POST",
      body: payload,
    }),

  getMe: () => requestJson<AuthSessionResponse>("/auth/me"),

  getPreferences: () => requestJson<UserPreferencesPayload>("/preferences"),

  updatePreferences: (payload: UserPreferencesPayload) =>
    requestJson<UserPreferencesPayload>("/preferences", {
      method: "PUT",
      body: payload,
    }),

  getAirQuality: (
    loc: {
      latitude: number;
      longitude: number;
      location_name?: string;
      include_stations?: boolean;
    },
    signal?: AbortSignal
  ) =>
    requestJson<AirQualityResponse>("/air-quality", {
      query: {
        latitude: loc.latitude,
        longitude: loc.longitude,
        location_name: loc.location_name,
        include_stations: loc.include_stations ?? true,
      },
      signal,
    }),

  getWeather: (
    loc: { latitude: number; longitude: number; location_name?: string },
    signal?: AbortSignal
  ) =>
    requestJson<WeatherResponse>("/weather", {
      query: {
        latitude: loc.latitude,
        longitude: loc.longitude,
        location_name: loc.location_name,
      },
      signal,
    }),

  getTrends: (
    loc: { latitude: number; longitude: number; location_name?: string; hours?: number },
    signal?: AbortSignal
  ) =>
    requestJson<TrendsResponse>("/trends", {
      query: {
        latitude: loc.latitude,
        longitude: loc.longitude,
        location_name: loc.location_name,
        hours: loc.hours ?? 48,
      },
      signal,
    }),

  evaluateDecision: (
    loc: { latitude: number; longitude: number; location_name?: string },
    signal?: AbortSignal
  ) =>
    requestJson<DecisionEngineOutput>("/decision-evaluate", {
      query: {
        latitude: loc.latitude,
        longitude: loc.longitude,
        location_name: loc.location_name,
      },
      signal,
    }),

  searchLocations: (q: string, limit = 8) =>
    requestJson<LocationRef[]>("/locations/search", {
      query: { q, limit },
    }),

  compareLocations: (cities?: string[], signal?: AbortSignal) =>
    requestJson<CityComparisonItem[]>("/locations/compare", {
      query: { cities: cities?.join(",") },
      signal,
    }),

  generatePlan: (payload: {
    latitude: number;
    longitude: number;
    location_name?: string;
    persona: string;
    work_start_hour: number;
    work_end_hour: number;
    commute_mode: string;
    commute_duration_minutes: number;
    outdoor_activity_preference: string;
    priority?: string;
    has_air_purifier: boolean;
    language: SupportedLanguage;
  }) =>
    requestJson<DailyPlannerResponse>("/planner/generate", {
      method: "POST",
      body: payload,
    }),

  getTodayPlan: () => requestJson<DailyPlannerResponse>("/planner/today"),

  getIndoorGuidance: (payload: {
    latitude: number;
    longitude: number;
    location_name?: string;
    has_air_purifier: boolean;
    has_kitchen_exhaust: boolean;
    housing_type: string;
    can_control_windows: boolean;
    cooking_smoke_level: string;
    uses_incense_or_candles: boolean;
    household_size: number;
    language: SupportedLanguage;
  }) =>
    requestJson<IndoorGuidanceResponse>("/indoor/guidance", {
      method: "POST",
      body: payload,
    }),

  getEmissionFactors: () => requestJson<EmissionFactorInfo[]>("/impact/factors"),

  getAlternatives: (domain = "all") =>
    requestJson<SustainableAlternativeCard[]>("/impact/alternatives", {
      query: { domain },
    }),

  calculateImpact: (payload: {
    current_mode: string;
    alternative_mode: string;
    distance_km: number;
    trips_per_week: number;
    save_estimate?: boolean;
    language: SupportedLanguage;
  }) =>
    requestJson<ImpactCalculateResponse>("/impact/calculate", {
      method: "POST",
      body: payload,
    }),

  chatAssistant: (payload: {
    message: string;
    session_id?: string | null;
    latitude?: number;
    longitude?: number;
    location_name?: string;
    language?: SupportedLanguage;
  }) =>
    requestJson<AssistantChatResponse>("/assistant/chat", {
      method: "POST",
      body: payload,
      timeoutMs: 25000,
    }),

  listChatSessions: () =>
    requestJson<Array<{ id: string; title: string; created_at: string }>>("/assistant/sessions"),

  searchKnowledge: (q: string) =>
    requestJson<KnowledgeSourceCitation[]>("/knowledge/search", {
      query: { q },
    }),
};
