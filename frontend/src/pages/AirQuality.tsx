import { useState } from "react";
import { BookOpen, Info } from "lucide-react";
import { AqiGaugeCard } from "../components/AqiGaugeCard";
import { ForecastHeatmap } from "../components/ForecastHeatmap";
import { PollutantGrid } from "../components/PollutantGrid";
import { TrendChart } from "../components/TrendChart";
import { api } from "../services/api";
import type { AirQualityResponse, KnowledgeSourceCitation, TrendsResponse } from "../types/api";

interface AirQualityPageProps {
  airQuality: AirQualityResponse | null;
  trends: TrendsResponse | null;
  loading: boolean;
  onExplainPollutant: (question: string) => void;
}

const POLLUTANT_EXPLAINERS: Array<{ code: string; name: string; origin: string; query: string }> = [
  {
    code: "PM2.5",
    name: "Fine Particulate Matter (≤ 2.5 µm)",
    origin: "Vehicle exhaust, biomass burning, industrial combustion, secondary winter smog aerosols.",
    query: "Explain PM2.5 in simple language and what today's level means.",
  },
  {
    code: "PM10",
    name: "Coarse Particulate Matter (≤ 10 µm)",
    origin: "Road dust resuspension, construction activity, pollen, dry soil windblown dust.",
    query: "Explain PM10 and how it differs from PM2.5.",
  },
  {
    code: "NO₂",
    name: "Nitrogen Dioxide",
    origin: "Diesel and petrol traffic corridors, gas stoves indoors, power generation.",
    query: "Explain NO2 pollution and commuting exposure.",
  },
  {
    code: "O₃",
    name: "Ground-Level Ozone",
    origin: "Photochemical reaction between sunlight, NOx, and volatile organic compounds.",
    query: "Explain ground-level ozone O3 and afternoon exposure.",
  },
];

export function AirQualityPage({
  airQuality,
  trends,
  loading,
  onExplainPollutant,
}: AirQualityPageProps) {
  const [sources, setSources] = useState<KnowledgeSourceCitation[]>([]);

  const loadSources = async () => {
    try {
      const items = await api.searchKnowledge("aqi pm2.5 standard");
      setSources(items);
    } catch {
      // ignore optional load
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-brown-900">
            Air Quality Telemetry &amp; Pollutant Breakdown
          </h1>
          <p className="mt-1 text-sm text-brown-600">
            Source-verified AQI and individual pollutant readings without synthetic index averaging.
          </p>
        </div>
        <button
          type="button"
          onClick={loadSources}
          className="min-h-[44px] inline-flex items-center gap-2 rounded-xl border border-brown-300 bg-white px-4 text-xs font-semibold text-brown-800 hover:bg-cream-200"
        >
          <BookOpen className="h-4 w-4 text-brown-600" aria-hidden="true" />
          <span>Inspect Methodology &amp; Standards</span>
        </button>
      </div>

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12 lg:items-stretch">
        <div className="lg:col-span-4">
          <AqiGaugeCard data={airQuality} loading={loading} />
        </div>
        <div className="lg:col-span-8">
          <TrendChart trends={trends} />
        </div>
      </div>

      <section className="space-y-3">
        <h2 className="text-base font-bold text-brown-900">
          All Monitored Pollutants ({airQuality?.location.name ?? "Selected Location"})
        </h2>
        <PollutantGrid pollutants={airQuality?.pollutants ?? []} />
      </section>

      <ForecastHeatmap trends={trends} />

      <section className="space-y-3">
        <h2 className="text-base font-bold text-brown-900">
          Plain-Language Pollutant Explainers
        </h2>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {POLLUTANT_EXPLAINERS.map((item) => (
            <article
              key={item.code}
              className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 shadow-sm flex flex-col justify-between gap-3"
            >
              <div>
                <div className="flex items-center gap-2">
                  <span className="rounded-lg bg-brown-100 border border-brown-300 px-2.5 py-1 font-mono text-xs font-bold text-brown-800">
                    {item.code}
                  </span>
                  <h3 className="text-sm font-bold text-brown-900">{item.name}</h3>
                </div>
                <p className="mt-2 text-xs text-brown-700 leading-relaxed">
                  <strong>Common urban sources:</strong> {item.origin}
                </p>
              </div>
              <button
                type="button"
                onClick={() => onExplainPollutant(item.query)}
                className="self-start min-h-[40px] inline-flex items-center gap-1.5 rounded-xl border border-brown-300 bg-cream-100 px-3 text-xs font-semibold text-brown-800 hover:bg-cream-200"
              >
                <Info className="h-3.5 w-3.5 text-brown-600" aria-hidden="true" />
                <span>Ask AI to explain {item.code}</span>
              </button>
            </article>
          ))}
        </div>
      </section>

      {sources.length > 0 && (
        <section className="rounded-2xl border border-cream-300 bg-white p-5 space-y-3 shadow-sm">
          <h2 className="text-xs font-bold uppercase tracking-wider text-brown-600">
            Authoritative Air Quality References
          </h2>
          <ul className="space-y-2 text-xs">
            {sources.map((src) => (
              <li
                key={src.id}
                className="rounded-xl border border-cream-300 bg-cream-100 p-3 flex flex-wrap items-center justify-between gap-2"
              >
                <div>
                  <p className="font-semibold text-brown-900">{src.title}</p>
                  <p className="text-brown-600">
                    {src.source} • {src.applicable_standard} ({src.published_or_updated})
                  </p>
                </div>
                <a
                  href={src.reference_url}
                  target="_blank"
                  rel="noreferrer"
                  className="font-semibold text-brown-700 hover:underline"
                >
                  View source
                </a>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
