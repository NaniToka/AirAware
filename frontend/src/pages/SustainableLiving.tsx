import { useEffect, useState } from "react";
import { Leaf } from "lucide-react";
import { api } from "../services/api";
import type { NavSection, SustainableAlternativeCard } from "../types/api";

interface SustainableLivingPageProps {
  onNavigate: (section: NavSection, quickPrompt?: string) => void;
}

export function SustainableLivingPage({ onNavigate }: SustainableLivingPageProps) {
  const [domain, setDomain] = useState("all");
  const [cards, setCards] = useState<SustainableAlternativeCard[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    api
      .getAlternatives(domain)
      .then(setCards)
      .catch(() => setCards([]))
      .finally(() => setLoading(false));
  }, [domain]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-brown-950">
            Sustainable Living &amp; Practical Alternatives
          </h1>
          <p className="mt-1 text-sm text-brown-700">
            Realistic, affordable habits across daily transit, household cooking, and community clean-air action.
          </p>
        </div>

        <button
          type="button"
          onClick={() => onNavigate("environmental-impact")}
          className="min-h-[44px] rounded-xl bg-brown-600 px-4 text-sm font-semibold text-white shadow-sm hover:bg-brown-700"
        >
          Compare Commute Emissions
        </button>
      </div>

      <div className="flex flex-wrap gap-2" role="group" aria-label="Filter alternatives by domain">
        {[
          { id: "all", label: "All Categories" },
          { id: "transport", label: "Transportation" },
          { id: "household", label: "Household & Energy" },
          { id: "community", label: "Community Clean Air" },
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setDomain(tab.id)}
            aria-pressed={domain === tab.id}
            className={`min-h-[42px] rounded-xl border px-4 text-xs font-medium transition-colors ${
              domain === tab.id
                ? "border-brown-600 bg-brown-600 text-white"
                : "border-cream-300 bg-white text-brown-800 hover:border-brown-400 hover:bg-cream-50"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {loading ? (
        <p className="text-sm text-brown-600">Loading practical alternatives...</p>
      ) : (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
          {cards.map((card) => (
            <article
              key={card.id}
              className="airaware-card rounded-2xl border border-cream-300 bg-white p-5 shadow-sm flex flex-col justify-between gap-4"
            >
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 rounded-full border border-brown-200 bg-brown-50 px-2.5 py-0.5 text-[11px] font-medium uppercase text-brown-800">
                    <Leaf className="h-3 w-3 text-brown-600" aria-hidden="true" />
                    <span>{card.domain}</span>
                  </span>
                  <span className="text-xs font-medium text-brown-700">{card.cost_level}</span>
                </div>
                <h2 className="text-base font-semibold text-brown-950">{card.title}</h2>
                <p className="text-sm text-brown-800 leading-relaxed">{card.description}</p>
              </div>

              <div className="rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs space-y-1.5">
                <p className="text-brown-900">
                  <strong>Potential impact:</strong> {card.estimated_benefit_note}
                </p>
                <p className="text-brown-800">
                  <strong>Best when:</strong> {card.best_when}
                </p>
                <p className="text-brown-600">
                  <strong>Assumption:</strong> {card.assumptions}
                </p>
              </div>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}
