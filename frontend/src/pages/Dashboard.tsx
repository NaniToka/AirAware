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
          <h1 className="text-2xl font-bold tracking-tight text-brown-900 sm:text-3xl">
            {t.dashboardGreeting}
          </h1>
          <p className="mt-1 text-sm text-brown-600">{t.dashboardSubtitle}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => onNavigate("daily-planner")}
            className="min-h-[44px] inline-flex items-center gap-2 rounded-xl bg-brown-600 px-4 text-sm font-semibold text-white shadow-sm hover:bg-brown-700"
          >
            <CalendarClock className="h-4 w-4" aria-hidden="true" />
            <span>{t.generatePlan}</span>
          </button>
          <button
            type="button"
            onClick={() => onNavigate("assistant")}
            className="min-h-[44px] inline-flex items-center gap-2 rounded-xl border border-brown-300 bg-white px-4 text-sm font-semibold text-brown-800 hover:bg-cream-200"
          >
            <Bot className="h-4 w-4 text-brown-600" aria-hidden="true" />
            <span>{t.nav.assistant}</span>
          </button>
        </div>
      </div>

      {/* Row 1: Map + Live AQI + Weather */}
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

      {/* Row 2: 2x2 Pollutants + Quick AI Ask */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12 xl:items-stretch">
        <div className="xl:col-span-8 flex flex-col justify-between gap-3">
          <div className="flex items-center justify-between">
            <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
              Key Pollutants vs WHO 2021 Guidelines
            </h2>
            <button
              type="button"
              onClick={() => onNavigate("air-quality")}
              className="text-xs font-semibold text-brown-700 hover:text-brown-900 hover:underline inline-flex items-center gap-1"
            >
              <span>Inspect all pollutants</span>
              <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          </div>
          <PollutantGrid pollutants={airQuality?.pollutants ?? []} compact />
        </div>

        <section className="xl:col-span-4 airaware-card rounded-2xl border border-brown-300 bg-gradient-to-br from-white to-cream-200 p-5 shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2 text-brown-700">
              <Sparkles className="h-4 w-4 text-brown-600" aria-hidden="true" />
              <h2 className="text-xs font-bold uppercase tracking-wider">
                {t.askQuickLabel}
              </h2>
            </div>
            <p className="mt-2 text-xs text-brown-700 leading-relaxed">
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
                  className="rounded-full border border-brown-300 bg-white px-3 py-1 text-xs font-medium text-brown-800 hover:bg-brown-100"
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
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-white px-3.5 text-sm text-brown-900 placeholder:text-brown-400"
            />
            <button
              type="submit"
              className="w-full min-h-[44px] rounded-xl bg-brown-600 text-sm font-semibold text-white hover:bg-brown-700"
            >
              Ask Context-Aware Assistant
            </button>
          </form>
        </section>
      </div>

      {/* Row 3: Equal-height TrendChart + Compact WatchlistTable */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12 xl:items-stretch">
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

      {/* Row 4: Full-width 24-Hour Exposure Matrix */}
      <ForecastHeatmap trends={trends} />

      {/* Row 5: Explainable Recommendations */}
      <section className="space-y-4">
        <div>
          <h2 className="text-lg font-bold text-brown-900">
            Explainable Recommendations for {location.name}
          </h2>
          <p className="text-xs text-brown-600">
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
