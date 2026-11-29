import { useCallback, useEffect, useRef, useState } from "react";
import { AlertCircle, Home, ShieldAlert } from "lucide-react";
import { api } from "../services/api";
import type {
  IndoorGuidanceResponse,
  LocationRef,
  SupportedLanguage,
  UserPreferencesPayload,
} from "../types/api";

interface IndoorAirPageProps {
  location: LocationRef;
  preferences: UserPreferencesPayload;
  language: SupportedLanguage;
  onAnnounce: (msg: string) => void;
}

export function IndoorAirPage({
  location,
  preferences,
  language,
  onAnnounce,
}: IndoorAirPageProps) {
  const [hasPurifier, setHasPurifier] = useState(preferences.indoor_resources.has_air_purifier);
  const [hasExhaust, setHasExhaust] = useState(preferences.indoor_resources.has_kitchen_exhaust);
  const [canWindows, setCanWindows] = useState(preferences.indoor_resources.can_control_windows);
  const [usesIncense, setUsesIncense] = useState(preferences.indoor_resources.uses_incense_or_candles);
  const [housingType, setHousingType] = useState(preferences.indoor_resources.housing_type);
  const [cookingSmoke, setCookingSmoke] = useState(preferences.indoor_resources.cooking_smoke_level);
  const [householdSize, setHouseholdSize] = useState(preferences.activity_preferences.household_size);
  const [guidance, setGuidance] = useState<IndoorGuidanceResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const evaluate = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.getIndoorGuidance({
        latitude: location.latitude,
        longitude: location.longitude,
        location_name: location.name,
        has_air_purifier: hasPurifier,
        has_kitchen_exhaust: hasExhaust,
        housing_type: housingType,
        can_control_windows: canWindows,
        cooking_smoke_level: cookingSmoke,
        uses_incense_or_candles: usesIncense,
        household_size: householdSize,
        language,
      });
      setGuidance(res);
      onAnnounce("Updated indoor air quality guidance.");
    } catch {
      onAnnounce("Unable to compute indoor guidance right now.");
    } finally {
      setLoading(false);
    }
  }, [
    location.latitude,
    location.longitude,
    location.name,
    hasPurifier,
    hasExhaust,
    housingType,
    canWindows,
    cookingSmoke,
    usesIncense,
    householdSize,
    language,
    onAnnounce,
  ]);

  const lastLocationIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (lastLocationIdRef.current !== location.id) {
      lastLocationIdRef.current = location.id;
      void evaluate();
    }
  }, [location.id, evaluate]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-brown-900">
          Indoor Air Quality Assistant
        </h1>
        <p className="mt-1 text-sm text-brown-600">
          Practical ventilation timing, cooking smoke reduction, filtration, and dust control adapted to {location.name}&apos;s outdoor conditions.
        </p>
      </div>

      {/* Explicit Non-Sensor Transparency Banner */}
      <div className="flex items-start gap-3 rounded-2xl border border-amber-300 bg-amber-50 p-4 text-xs text-amber-950">
        <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-amber-700" aria-hidden="true" />
        <p className="leading-relaxed font-medium">
          {guidance?.sensor_limitation_notice ??
            "Important limitation: Without indoor air-quality sensors inside your home, AirAware AI provides context-aware indoor guidance rather than measured indoor PM2.5 readings."}
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void evaluate();
        }}
        className="rounded-2xl border border-cream-300 bg-white p-5 space-y-4 shadow-sm"
      >
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div>
            <label htmlFor="indoor-housing" className="block text-xs font-semibold text-brown-700 mb-1">
              Housing Type
            </label>
            <select
              id="indoor-housing"
              value={housingType}
              onChange={(e) => setHousingType(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            >
              <option value="apartment">Apartment / Flat</option>
              <option value="independent_house">Independent House</option>
              <option value="hostel_dorm">Hostel / Shared Room</option>
            </select>
          </div>

          <div>
            <label htmlFor="indoor-cooking" className="block text-xs font-semibold text-brown-700 mb-1">
              Daily Cooking Smoke Level
            </label>
            <select
              id="indoor-cooking"
              value={cookingSmoke}
              onChange={(e) => setCookingSmoke(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            >
              <option value="low">Low (Steaming / Induction)</option>
              <option value="moderate">Moderate (Daily Home Cooking)</option>
              <option value="high">High (Frequent Frying / Tawa Smoke)</option>
            </select>
          </div>

          <div>
            <label htmlFor="indoor-size" className="block text-xs font-semibold text-brown-700 mb-1">
              Household Members
            </label>
            <input
              id="indoor-size"
              type="number"
              min={1}
              max={20}
              value={householdSize}
              onChange={(e) => setHouseholdSize(Number(e.target.value))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            />
          </div>
        </div>

        <fieldset className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
          <legend className="text-xs font-bold uppercase tracking-wider text-brown-600 mb-1">
            Household Equipment &amp; Habits
          </legend>
          <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-cream-300 bg-cream-100 px-3.5 text-sm text-brown-900">
            <input
              type="checkbox"
              checked={hasPurifier}
              onChange={(e) => setHasPurifier(e.target.checked)}
            />
            <span>Have a HEPA Air Purifier</span>
          </label>
          <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-cream-300 bg-cream-100 px-3.5 text-sm text-brown-900">
            <input
              type="checkbox"
              checked={hasExhaust}
              onChange={(e) => setHasExhaust(e.target.checked)}
            />
            <span>Have Kitchen Exhaust / Chimney</span>
          </label>
          <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-cream-300 bg-cream-100 px-3.5 text-sm text-brown-900">
            <input
              type="checkbox"
              checked={canWindows}
              onChange={(e) => setCanWindows(e.target.checked)}
            />
            <span>Can Control Exterior Windows</span>
          </label>
          <label className="flex min-h-[44px] cursor-pointer items-center gap-2.5 rounded-xl border border-cream-300 bg-cream-100 px-3.5 text-sm text-brown-900">
            <input
              type="checkbox"
              checked={usesIncense}
              onChange={(e) => setUsesIncense(e.target.checked)}
            />
            <span>Burn Incense, Candles, or Coils Indoors</span>
          </label>
        </fieldset>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="min-h-[46px] rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white hover:bg-brown-700"
          >
            {loading ? "Evaluating..." : "Update Indoor Air Guidance"}
          </button>
        </div>
      </form>

      {guidance && (
        <section className="space-y-4">
          <div className="rounded-2xl border border-brown-300 bg-white p-4 flex flex-wrap items-center justify-between gap-3 shadow-sm">
            <div className="flex items-start gap-3">
              <Home className="mt-0.5 h-5 w-5 text-brown-600 shrink-0" aria-hidden="true" />
              <div>
                <h2 className="text-base font-bold text-brown-900">
                  {guidance.ventilation_verdict}
                </h2>
                <p className="mt-0.5 text-xs text-brown-600">
                  Outdoor AQI: {guidance.outdoor_aqi ?? "Unavailable"} • PM2.5:{" "}
                  {guidance.outdoor_pm25 !== null ? `${guidance.outdoor_pm25} µg/m³` : "—"}
                  {guidance.recommended_ventilation_window
                    ? ` • Cleaner window: ${guidance.recommended_ventilation_window}`
                    : ""}
                </p>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {guidance.guidance_items.map((item) => (
              <article
                key={item.topic}
                className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 space-y-2.5 shadow-sm"
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-bold text-brown-900">{item.title}</h3>
                  <span className="rounded-full border border-brown-300 bg-brown-100 px-2.5 py-0.5 text-[11px] font-semibold uppercase text-brown-800">
                    {item.priority}
                  </span>
                </div>
                <p className="text-sm font-medium text-brown-700">{item.recommendation}</p>
                <p className="text-xs text-brown-700 leading-relaxed">
                  <strong>Timing:</strong> {item.timing_advice}
                </p>
                <div className="rounded-xl border border-cream-300 bg-cream-100 p-2.5 text-xs space-y-1">
                  <p className="text-brown-800 flex items-start gap-1.5">
                    <AlertCircle className="h-3.5 w-3.5 mt-0.5 text-brown-600 shrink-0" aria-hidden="true" />
                    <span>
                      <strong>Low-cost hack:</strong> {item.low_cost_hack}
                    </span>
                  </p>
                  <p className="text-brown-600">{item.reason}</p>
                </div>
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
