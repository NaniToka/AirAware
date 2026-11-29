import { useCallback, useEffect, useRef, useState } from "react";
import { CalendarCheck2, Clock, RefreshCw } from "lucide-react";
import { DecisionTracePanel } from "../components/DecisionTracePanel";
import { api } from "../services/api";
import type {
  DailyPlannerResponse,
  LocationRef,
  SupportedLanguage,
  UserPreferencesPayload,
} from "../types/api";
import { getAqiVisualMeta } from "../utils/aqi";

interface DailyPlannerPageProps {
  location: LocationRef;
  preferences: UserPreferencesPayload;
  language: SupportedLanguage;
  onAnnounce: (msg: string) => void;
}

const PERSONA_OPTIONS = [
  { id: "student", label: "College Student" },
  { id: "family", label: "Family with Children" },
  { id: "working_professional", label: "Working Professional" },
  { id: "older_adult", label: "Older Adult" },
  { id: "community_organizer", label: "Community Organizer" },
];

export function DailyPlannerPage({
  location,
  preferences,
  language,
  onAnnounce,
}: DailyPlannerPageProps) {
  const [persona, setPersona] = useState(preferences.persona);
  const [commuteMode, setCommuteMode] = useState(preferences.commute_mode);
  const [startHour, setStartHour] = useState(preferences.work_schedule.start_hour ?? 9);
  const [endHour, setEndHour] = useState(preferences.work_schedule.end_hour ?? 17);
  const [duration, setDuration] = useState(preferences.commute_duration_minutes);
  const [activityPref, setActivityPref] = useState("jogging");
  const [hasPurifier, setHasPurifier] = useState(preferences.indoor_resources.has_air_purifier);
  const [plan, setPlan] = useState<DailyPlannerResponse | null>(null);
  const [loading, setLoading] = useState(false);

  const generate = useCallback(async () => {
    setLoading(true);
    try {
      const res = await api.generatePlan({
        latitude: location.latitude,
        longitude: location.longitude,
        location_name: location.name,
        persona,
        work_start_hour: startHour,
        work_end_hour: endHour,
        commute_mode: commuteMode,
        commute_duration_minutes: duration,
        outdoor_activity_preference: activityPref,
        has_air_purifier: hasPurifier,
        language,
      });
      setPlan(res);
      onAnnounce(`Generated personalized daily plan for ${location.name}.`);
    } catch {
      onAnnounce("Failed to generate daily plan. Please retry.");
    } finally {
      setLoading(false);
    }
  }, [
    location.latitude,
    location.longitude,
    location.name,
    persona,
    startHour,
    endHour,
    commuteMode,
    duration,
    activityPref,
    hasPurifier,
    language,
    onAnnounce,
  ]);

  const lastLocationIdRef = useRef<string | null>(null);

  useEffect(() => {
    if (lastLocationIdRef.current !== location.id) {
      lastLocationIdRef.current = location.id;
      void generate();
    }
  }, [location.id, generate]);

  const badge = getAqiVisualMeta(plan?.aqi_category ?? "unknown");

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-brown-900">
          AI Personalized Daily Routine Planner
        </h1>
        <p className="mt-1 text-sm text-brown-600">
          Tailors morning, commute, workout, and evening routines for {location.name} based on live air quality, winter stagnation, and your schedule.
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void generate();
        }}
        className="rounded-2xl border border-cream-300 bg-white p-5 space-y-4 shadow-sm"
      >
        <fieldset className="space-y-2">
          <legend className="text-xs font-bold uppercase tracking-wider text-brown-600">
            Select Persona Profile
          </legend>
          <div className="flex flex-wrap gap-2">
            {PERSONA_OPTIONS.map((opt) => (
              <label
                key={opt.id}
                className={`min-h-[42px] cursor-pointer inline-flex items-center gap-2 rounded-xl border px-3.5 text-xs font-semibold ${
                  persona === opt.id
                    ? "border-brown-700 bg-brown-600 text-white"
                    : "border-cream-400 bg-cream-100 text-brown-800 hover:bg-cream-200"
                }`}
              >
                <input
                  type="radio"
                  name="planner-persona"
                  value={opt.id}
                  checked={persona === opt.id}
                  onChange={() => setPersona(opt.id)}
                />
                <span>{opt.label}</span>
              </label>
            ))}
          </div>
        </fieldset>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="planner-commute" className="block text-xs font-semibold text-brown-700 mb-1">
              Primary Commute Mode
            </label>
            <select
              id="planner-commute"
              value={commuteMode}
              onChange={(e) => setCommuteMode(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            >
              <option value="two_wheeler">Two-Wheeler / Scooter</option>
              <option value="public_bus">Public Bus</option>
              <option value="metro_rail">Urban Metro / Rail</option>
              <option value="petrol_car_solo">Solo Petrol Car</option>
              <option value="carpool_3_people">Carpool</option>
              <option value="bicycle">Bicycle</option>
              <option value="walking">Walking</option>
            </select>
          </div>

          <div>
            <label htmlFor="planner-activity" className="block text-xs font-semibold text-brown-700 mb-1">
              Outdoor Activity Preference
            </label>
            <select
              id="planner-activity"
              value={activityPref}
              onChange={(e) => setActivityPref(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            >
              <option value="jogging">Morning Jog / Run</option>
              <option value="brisk_walk">Brisk Evening Walk</option>
              <option value="children_play">Children&apos;s Outdoor Play</option>
              <option value="cycling">Outdoor Cycling</option>
              <option value="light_errands">Light Errands Only</option>
            </select>
          </div>

          <div>
            <label htmlFor="planner-start" className="block text-xs font-semibold text-brown-700 mb-1">
              Work / Study Hours ({startHour}:00 – {endHour}:00)
            </label>
            <div className="flex gap-2">
              <input
                id="planner-start"
                type="number"
                min={5}
                max={14}
                value={startHour}
                onChange={(e) => setStartHour(Number(e.target.value))}
                aria-label="Start hour"
                className="w-1/2 min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
              />
              <input
                type="number"
                min={12}
                max={22}
                value={endHour}
                onChange={(e) => setEndHour(Number(e.target.value))}
                aria-label="End hour"
                className="w-1/2 min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
              />
            </div>
          </div>

          <div>
            <label htmlFor="planner-duration" className="block text-xs font-semibold text-brown-700 mb-1">
              Commute One-Way (min)
            </label>
            <input
              id="planner-duration"
              type="number"
              min={0}
              max={240}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-100 px-3 text-sm text-brown-900"
            />
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
          <label className="inline-flex min-h-[44px] cursor-pointer items-center gap-2 text-sm text-brown-800">
            <input
              type="checkbox"
              checked={hasPurifier}
              onChange={(e) => setHasPurifier(e.target.checked)}
            />
            <span>Home has a HEPA air purifier</span>
          </label>

          <button
            type="submit"
            disabled={loading}
            className="min-h-[46px] inline-flex items-center gap-2 rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white hover:bg-brown-700"
          >
            <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} aria-hidden="true" />
            <span>{loading ? "Generating Plan..." : "Regenerate Personalized Plan"}</span>
          </button>
        </div>
      </form>

      {plan && (
        <section className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
            <div className="flex items-start gap-3">
              <CalendarCheck2 className="mt-0.5 h-5 w-5 text-brown-600 shrink-0" aria-hidden="true" />
              <div>
                <h2 className="text-base font-bold text-brown-900">{plan.summary}</h2>
                <p className="mt-0.5 text-xs text-brown-600">{plan.disclaimer}</p>
              </div>
            </div>
            <span className={`rounded-full border px-3 py-1 text-xs font-semibold ${badge.badgeClass}`}>
              AQI: {plan.aqi_snapshot ?? "Unavailable"} ({badge.shortLabel})
            </span>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {plan.slots.map((slot) => (
              <article
                key={slot.phase}
                className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 space-y-2.5 shadow-sm"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 font-mono text-xs font-bold text-brown-700">
                    <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                    <span>{slot.time_window}</span>
                  </span>
                  <span className="rounded-full border border-cream-300 bg-cream-100 px-2.5 py-0.5 text-[11px] font-medium text-brown-700">
                    {slot.phase}
                  </span>
                </div>
                <h3 className="text-sm font-bold text-brown-900">{slot.action_title}</h3>
                <p className="text-sm text-brown-800 leading-relaxed">{slot.guidance}</p>
                <div className="rounded-xl border border-cream-300 bg-cream-100 p-2.5 text-xs">
                  <p className="text-brown-800">
                    <strong>Low-emission swap:</strong> {slot.low_emission_alternative}
                  </p>
                  <p className="mt-1 text-brown-600">{slot.evidence_note}</p>
                </div>
              </article>
            ))}
          </div>

          <DecisionTracePanel decision={plan.decision_output} />
        </section>
      )}
    </div>
  );
}
