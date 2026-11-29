import { useCallback, useEffect, useRef, useState } from "react";
import { Info, Scale } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../services/api";
import type {
  EmissionFactorInfo,
  ImpactCalculateResponse,
  SupportedLanguage,
} from "../types/api";

interface EnvironmentalImpactPageProps {
  language: SupportedLanguage;
  onAnnounce: (msg: string) => void;
}

export function EnvironmentalImpactPage({
  language,
  onAnnounce,
}: EnvironmentalImpactPageProps) {
  const [factors, setFactors] = useState<EmissionFactorInfo[]>([]);
  const [currentMode, setCurrentMode] = useState("petrol_car_solo");
  const [altMode, setAltMode] = useState("metro_rail");
  const [distanceKm, setDistanceKm] = useState(12);
  const [tripsPerWeek, setTripsPerWeek] = useState(10);
  const [result, setResult] = useState<ImpactCalculateResponse | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.getEmissionFactors().then(setFactors).catch(() => {});
  }, []);

  const calculate = useCallback(async () => {
    if (distanceKm <= 0) return;
    setLoading(true);
    try {
      const res = await api.calculateImpact({
        current_mode: currentMode,
        alternative_mode: altMode,
        distance_km: distanceKm,
        trips_per_week: tripsPerWeek,
        save_estimate: true,
        language,
      });
      setResult(res);
      onAnnounce("Calculated travel emissions comparison.");
    } catch {
      onAnnounce("Unable to calculate impact. Check input values.");
    } finally {
      setLoading(false);
    }
  }, [currentMode, altMode, distanceKm, tripsPerWeek, language, onAnnounce]);

  const didInitRef = useRef(false);

  useEffect(() => {
    if (!didInitRef.current) {
      didInitRef.current = true;
      void calculate();
    }
  }, [calculate]);

  const chartData = result
    ? [
        {
          name: "Current Option",
          label: result.current_option.label,
          weeklyKg: result.current_option.weekly_emissions_kg,
          color: "#b45309",
        },
        {
          name: "Alternative Option",
          label: result.alternative_option.label,
          weeklyKg: result.alternative_option.weekly_emissions_kg,
          color: "#7c4222",
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-brown-950">
          Environmental Impact Calculator
        </h1>
        <p className="mt-1 text-sm text-brown-700">
          Compare two daily travel options using transparent emission factors, consistent units, and explicit assumptions.
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void calculate();
        }}
        className="rounded-2xl border border-cream-300 bg-white p-5 shadow-sm space-y-4"
      >
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label htmlFor="impact-current" className="block text-xs font-medium text-brown-800 mb-1">
              Option A (Current Mode)
            </label>
            <select
              id="impact-current"
              value={currentMode}
              onChange={(e) => setCurrentMode(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            >
              {factors.map((f) => (
                <option key={f.mode} value={f.mode}>
                  {f.label} ({f.kg_co2e_per_pkm.toFixed(3)} kg/km)
                </option>
              ))}
              {factors.length === 0 && (
                <option value="petrol_car_solo">Solo Petrol Car</option>
              )}
            </select>
          </div>

          <div>
            <label htmlFor="impact-alt" className="block text-xs font-medium text-brown-800 mb-1">
              Option B (Alternative Mode)
            </label>
            <select
              id="impact-alt"
              value={altMode}
              onChange={(e) => setAltMode(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            >
              {factors.map((f) => (
                <option key={f.mode} value={f.mode}>
                  {f.label} ({f.kg_co2e_per_pkm.toFixed(3)} kg/km)
                </option>
              ))}
              {factors.length === 0 && <option value="metro_rail">Urban Metro</option>}
            </select>
          </div>

          <div>
            <label htmlFor="impact-dist" className="block text-xs font-medium text-brown-800 mb-1">
              One-Way Trip Distance (km)
            </label>
            <input
              id="impact-dist"
              type="number"
              min={0.5}
              max={500}
              step={0.5}
              required
              value={distanceKm}
              onChange={(e) => setDistanceKm(Number(e.target.value))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            />
          </div>

          <div>
            <label htmlFor="impact-trips" className="block text-xs font-medium text-brown-800 mb-1">
              Trips per Week
            </label>
            <input
              id="impact-trips"
              type="number"
              min={1}
              max={50}
              required
              value={tripsPerWeek}
              onChange={(e) => setTripsPerWeek(Number(e.target.value))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            />
          </div>
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={loading}
            className="min-h-[46px] inline-flex items-center gap-2 rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white shadow-sm hover:bg-brown-700"
          >
            <Scale className="h-4 w-4" aria-hidden="true" />
            <span>{loading ? "Calculating..." : "Calculate Estimated Difference"}</span>
          </button>
        </div>
      </form>

      {result && (
        <div className="space-y-5">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <article className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-brown-600">
                Per-Trip Difference
              </h2>
              <p className="mt-1.5 font-mono text-2xl font-bold text-emerald-700">
                {result.savings_per_trip_kg >= 0 ? "−" : "+"}
                {Math.abs(result.savings_per_trip_kg).toFixed(2)} kg CO₂e
              </p>
              <p className="mt-1 text-xs text-brown-600">
                {result.percent_reduction}% change per trip ({result.current_option.distance_km} km)
              </p>
            </article>

            <article className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-brown-600">
                Weekly Difference ({tripsPerWeek} trips)
              </h2>
              <p className="mt-1.5 font-mono text-2xl font-bold text-brown-700">
                {result.weekly_savings_kg >= 0 ? "−" : "+"}
                {Math.abs(result.weekly_savings_kg).toFixed(2)} kg CO₂e
              </p>
              <p className="mt-1 text-xs text-brown-600">
                {result.current_option.weekly_emissions_kg} → {result.alternative_option.weekly_emissions_kg} kg/wk
              </p>
            </article>

            <article className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
              <h2 className="text-xs font-semibold uppercase tracking-wider text-brown-600">
                Annualized Estimate (52 wks)
              </h2>
              <p className="mt-1.5 font-mono text-2xl font-bold text-brown-950">
                {result.annual_savings_kg >= 0 ? "−" : "+"}
                {Math.abs(result.annual_savings_kg).toFixed(1)} kg CO₂e
              </p>
              <p className="mt-1 text-xs text-brown-600">
                Formula: Distance × Emission factor
              </p>
            </article>
          </div>

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
            <section className="lg:col-span-6 airaware-card rounded-2xl border border-cream-300 bg-white p-5 shadow-sm">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-brown-600">
                Weekly Operational Emissions (kg CO₂e)
              </h2>
              <div className="mt-4 h-60 w-full min-w-0">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData} margin={{ top: 10, right: 16, left: -8, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(124,66,34,0.12)" />
                    <XAxis dataKey="name" stroke="#765c4d" fontSize={12} />
                    <YAxis stroke="#765c4d" fontSize={12} />
                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#ffffff",
                        borderColor: "#d1bfa9",
                        borderRadius: "0.75rem",
                        color: "#2c1b12",
                        boxShadow: "0 4px 12px rgba(44, 27, 18, 0.08)",
                      }}
                      formatter={(val) => [`${val ?? "—"} kg CO₂e / week`, "Estimated"]}
                    />
                    <Bar dataKey="weeklyKg" radius={[8, 8, 0, 0]}>
                      {chartData.map((entry) => (
                        <Cell key={entry.name} fill={entry.color} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="lg:col-span-6 airaware-card rounded-2xl border border-cream-300 bg-white p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-semibold uppercase tracking-wider text-brown-600">
                Transparent Calculation &amp; Assumptions
              </h2>
              <p className="rounded-xl border border-cream-300 bg-cream-100 p-2.5 font-mono text-brown-800">
                {result.formula}
              </p>
              <ul className="list-disc space-y-1.5 ps-5 text-brown-800">
                {result.assumptions.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
              <div className="flex items-start gap-2 rounded-xl border border-amber-300 bg-amber-50 p-3 text-amber-950">
                <Info className="h-4 w-4 shrink-0 mt-0.5 text-amber-700" aria-hidden="true" />
                <p>{result.aqi_scope_disclaimer}</p>
              </div>
            </section>
          </div>
        </div>
      )}
    </div>
  );
}
