import { ShieldCheck } from "lucide-react";
import type { ExplainableRecommendation } from "../types/api";

interface RecommendationCardProps {
  item: ExplainableRecommendation;
}

export function RecommendationCard({ item }: RecommendationCardProps) {
  const priorityStyle =
    item.priority === "high"
      ? "bg-orange-50 text-orange-950 border-orange-300"
      : "bg-brown-100 text-brown-900 border-brown-300";

  return (
    <article className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 space-y-3 shadow-sm">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <ShieldCheck className="h-4 w-4 text-brown-600 shrink-0" aria-hidden="true" />
          <h3 className="text-sm font-bold text-brown-900">{item.title}</h3>
        </div>
        <span className={`rounded-full border px-2.5 py-0.5 text-[11px] font-semibold ${priorityStyle}`}>
          {item.priority.toUpperCase()} PRIORITY
        </span>
      </div>

      <p className="text-sm font-semibold text-brown-700 leading-relaxed">
        {item.recommendation}
      </p>

      <dl className="grid grid-cols-1 gap-2.5 rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs sm:grid-cols-2">
        <div>
          <dt className="font-semibold text-brown-600">Evidence</dt>
          <dd className="mt-0.5 text-brown-900">{item.evidence}</dd>
        </div>
        <div>
          <dt className="font-semibold text-brown-600">Why It Matters</dt>
          <dd className="mt-0.5 text-brown-900">{item.reason}</dd>
        </div>
        <div>
          <dt className="font-semibold text-brown-600">Practical Alternative</dt>
          <dd className="mt-0.5 font-medium text-brown-700">{item.alternative}</dd>
        </div>
        <div>
          <dt className="font-semibold text-brown-600">Confidence &amp; Limitation</dt>
          <dd className="mt-0.5 text-brown-800">
            <span className="font-semibold text-brown-900">{item.confidence}.</span> {item.limitation}
          </dd>
        </div>
      </dl>
    </article>
  );
}
