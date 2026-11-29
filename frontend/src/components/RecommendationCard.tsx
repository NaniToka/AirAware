import { ShieldCheck } from "lucide-react";
import type { ExplainableRecommendation } from "../types/api";

interface RecommendationCardProps {
  item: ExplainableRecommendation;
}

export function RecommendationCard({ item }: RecommendationCardProps) {
  const priorityStyle =
    item.priority === "high"
      ? "bg-orange-500/15 text-orange-200 border-orange-500/40"
      : "bg-cyan-500/15 text-cyan-200 border-cyan-500/40";

  return (
    <article className="airaware-card rounded-2xl border border-slate-800/90 bg-[#101a2e] p-4 space-y-3">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="flex items-center gap-2">
          <ShieldCheck className="h-4 w-4 text-emerald-400 shrink-0" aria-hidden="true" />
          <h3 className="text-sm font-semibold text-slate-100">{item.title}</h3>
        </div>
        <span className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${priorityStyle}`}>
          {item.priority.toUpperCase()} PRIORITY
        </span>
      </div>

      <p className="text-sm font-medium text-emerald-200 leading-relaxed">
        {item.recommendation}
      </p>

      <dl className="grid grid-cols-1 gap-2 rounded-xl border border-slate-800 bg-[#0d1628] p-3 text-xs sm:grid-cols-2">
        <div>
          <dt className="font-semibold text-slate-400">Evidence</dt>
          <dd className="mt-0.5 text-slate-200">{item.evidence}</dd>
        </div>
        <div>
          <dt className="font-semibold text-slate-400">Why It Matters</dt>
          <dd className="mt-0.5 text-slate-200">{item.reason}</dd>
        </div>
        <div>
          <dt className="font-semibold text-slate-400">Practical Alternative</dt>
          <dd className="mt-0.5 text-cyan-200">{item.alternative}</dd>
        </div>
        <div>
          <dt className="font-semibold text-slate-400">Confidence &amp; Limitation</dt>
          <dd className="mt-0.5 text-slate-300">
            <span className="font-medium text-slate-200">{item.confidence}.</span> {item.limitation}
          </dd>
        </div>
      </dl>
    </article>
  );
}
