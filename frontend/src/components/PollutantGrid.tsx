import type { PollutantReading } from "../types/api";
import { getStatusBadgeMeta } from "../utils/aqi";
import { formatPollutantValue } from "../utils/formatters";

interface PollutantGridProps {
  pollutants: PollutantReading[];
  compact?: boolean;
}

export function PollutantGrid({ pollutants, compact = false }: PollutantGridProps) {
  const list = compact ? pollutants.slice(0, 4) : pollutants;

  return (
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3">
      {list.map((item) => {
        const hasVal = item.value !== null && item.value !== undefined;
        const guideline = item.who_24h_guideline;
        const ratio =
          hasVal && guideline
            ? Math.min(Math.round(((item.value as number) / guideline) * 100), 100)
            : 0;
        const statusMeta = getStatusBadgeMeta(item.status);

        return (
          <article
            key={item.code}
            className="airaware-card rounded-2xl border border-slate-800/90 bg-[#101a2e] p-4"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  {item.label}
                </h3>
                <p className="mt-1.5 font-mono text-2xl font-bold text-slate-100">
                  {formatPollutantValue(item.value, item.unit)}
                </p>
              </div>
              <span
                className={`rounded-full border px-2 py-0.5 text-[11px] font-medium ${statusMeta.className}`}
              >
                {item.exceeds_who_guideline === true
                  ? "Above WHO"
                  : item.exceeds_who_guideline === false
                  ? "Within WHO"
                  : statusMeta.label}
              </span>
            </div>

            {guideline !== null && (
              <div className="mt-3">
                <div className="flex items-center justify-between text-[11px] text-slate-400">
                  <span>WHO 24h benchmark: {guideline} {item.unit}</span>
                  {hasVal && (
                    <span className="font-mono">
                      {((item.value as number) / guideline).toFixed(1)}×
                    </span>
                  )}
                </div>
                <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
                  <div
                    className={`h-full rounded-full ${
                      item.exceeds_who_guideline ? "bg-orange-400" : "bg-emerald-400"
                    }`}
                    style={{ width: `${hasVal ? Math.max(ratio, 8) : 0}%` }}
                  />
                </div>
              </div>
            )}
          </article>
        );
      })}
    </div>
  );
}
