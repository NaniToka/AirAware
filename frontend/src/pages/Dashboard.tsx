import { useState } from "react";
import { ArrowRight, Bot, CalendarClock, Sparkles } from "lucide-react";
import { AqiGaugeCard } from "../components/AqiGaugeCard";
import { DecisionTracePanel } from "../components/DecisionTracePanel";
import { ForecastHeatmap } from "../components/ForecastHeatmap";
import { LocationLeafletMap } from "../components/LocationLeafletMap";
import { PollutantGrid } from "../components/PollutantGrid";
import { RecommendationCard } from "../components/RecommendationCard";
import { TrendChart } from "../components/TrendChart";
import { WatchlistTable } from "../components/WatchlistTable";
import { WeatherCard } from "../components/WeatherCard";
import { TRANSLATIONS } from "../i18n/translations";
import type {
  AirQualityResponse,
  CityComparisonItem,
  DecisionEngineOutput,
  LocationRef,
  NavSection,
  SupportedLanguage,
  TrendsResponse,
  WeatherResponse,
} from "../types/api";

interface DashboardProps {
  location: LocationRef;
  language: SupportedLanguage;
  airQuality: AirQualityResponse | null;
  weather: WeatherResponse | null;
  trends: TrendsResponse | null;
  decision: DecisionEngineOutput | null;
  watchlist: CityComparisonItem[];
  loading: boolean;
  onSelectLocation: (loc: LocationRef) => void;
  onNavigate: (section: NavSection, quickPrompt?: string) => void;
}

export function Dashboard({
  location,
  language,
  airQuality,
  weather,
  trends,
  decision,
  watchlist,
  loading,
  onSelectLocation,
  onNavigate,
}: DashboardProps) {
  const t = TRANSLATIONS[language];
  const [quickQuestion, setQuickQuestion] = useState("");

  const handleQuickAsk = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = quickQuestion.trim();
    onNavigate("assistant", cleaned || t.askQuickPlaceholder);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-100 sm:text-3xl">
            {t.dashboardGreeting}
          </h1>
          <p className="mt-1 text-sm text-slate-400">{t.dashboardSubtitle}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => onNavigate("daily-planner")}
            className="min-h-[44px] inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-4 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
          >
            <CalendarClock className="h-4 w-4" aria-hidden="true" />
            <span>{t.generatePlan}</span>
          </button>
          <button
            type="button"
            onClick={() => onNavigate("assistant")}
            className="min-h-[44px] inline-flex items-center gap-2 rounded-xl border border-cyan-500/40 bg-cyan-500/10 px-4 text-sm font-medium text-cyan-200 hover:bg-cyan-500/20"
          >
            <Bot className="h-4 w-4" aria-hidden="true" />
            <span>{t.nav.assistant}</span>
          </button>
        </div>
      </div>

      {/* Top Hero Grid: Map + Live AQI + Weather */}
      <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-12 xl:items-stretch">
        <div className="md:col-span-2 xl:col-span-4">
          <LocationLeafletMap
            location={location}
            airQuality={airQuality}
            heightClass="min-h-[300px]"
          />
        </div>
        <div className="xl:col-span-4">
          <AqiGaugeCard data={airQuality} loading={loading} />
        </div>
        <div className="xl:col-span-4">
          <WeatherCard weather={weather} />
        </div>
      </div>

      {/* Pollutants + Quick AI Ask */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
        <div className="xl:col-span-8 space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-400">
              Key Pollutants vs WHO 2021 Guidelines
            </h2>
            <button
              type="button"
              onClick={() => onNavigate("air-quality")}
              className="text-xs font-medium text-cyan-300 hover:underline inline-flex items-center gap-1"
            >
              <span>Inspect all pollutants</span>
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          </div>
          <PollutantGrid pollutants={airQuality?.pollutants ?? []} compact />
        </div>

        <section className="xl:col-span-4 airaware-card rounded-2xl border border-cyan-500/30 bg-gradient-to-br from-[#101a2e] to-[#0b1628] p-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 text-cyan-300">
              <Sparkles className="h-4 w-4" aria-hidden="true" />
              <h2 className="text-sm font-semibold uppercase tracking-wider">
                {t.askQuickLabel}
              </h2>
            </div>
            <p className="mt-2 text-xs text-slate-300 leading-relaxed">
              Ask about jogging outdoors, opening windows, indoor cooking smoke, or low-emission commutes grounded in {location.name}&apos;s live data.
            </p>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {[
                "Should I exercise outdoors?",
                "Should I open my windows?",
                "Explain PM2.5 simply",
              ].map((chip) => (
                <button
                  key={chip}
                  type="button"
                  onClick={() => onNavigate("assistant", chip)}
                  className="rounded-full border border-emerald-500/35 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-200 hover:bg-emerald-500/20"
                >
                  {chip}
                </button>
              ))}
            </div>
          </div>

          <form onSubmit={handleQuickAsk} className="mt-4 space-y-2">
            <label htmlFor="quick-ai-input" className="visually-hidden">
              {t.askQuickLabel}
            </label>
            <input
              id="quick-ai-input"
              type="text"
              value={quickQuestion}
              onChange={(e) => setQuickQuestion(e.target.value)}
              placeholder={t.askQuickPlaceholder}
              className="w-full min-h-[46px] rounded-xl border border-slate-700 bg-[#080f1d] px-3.5 text-sm text-slate-100 placeholder:text-slate-400"
            />
            <button
              type="submit"
              className="w-full min-h-[44px] rounded-xl bg-cyan-400 text-sm font-semibold text-slate-950 hover:bg-cyan-300"
            >
              Ask Context-Aware Assistant
            </button>
          </form>
        </section>
      </div>

      {/* Trends + Heatmap */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
        <div className="xl:col-span-7">
          <TrendChart trends={trends} />
        </div>
        <div className="xl:col-span-5">
          <WatchlistTable
            items={watchlist}
            activeLocationId={location.id}
            onSelectLocation={onSelectLocation}
          />
        </div>
      </div>

      <ForecastHeatmap trends={trends} />

      {/* Decision Engine Explainable Recommendations */}
      <section className="space-y-4">
        <div>
          <h2 className="text-lg font-semibold text-slate-100">
            Explainable Recommendations for {location.name}
          </h2>
          <p className="text-xs text-slate-400">
            Generated deterministically before GenAI prose so recommendations stay grounded in measured telemetry.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {(decision?.recommendations ?? []).map((item) => (
            <RecommendationCard key={item.rule_id} item={item} />
          ))}
        </div>

        <DecisionTracePanel decision={decision} />
      </section>
    </div>
  );
}
