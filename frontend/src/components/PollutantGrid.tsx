import type { PollutantReading } from "../types/api";
import { getStatusBadgeMeta } from "../utils/aqi";
import { formatPollutantValue } from "../utils/formatters";

interface PollutantGridProps {
  pollutants: PollutantReading[];
  compact?: boolean;
}

export function PollutantGrid({ pollutants, compact = false }: PollutantGridProps) {
  const list = compact ? pollutants.slice(0, 4) : pollutants;
  const gridCols = compact
    ? "grid-cols-1 sm:grid-cols-2"
    : "grid-cols-1 sm:grid-cols-2 xl:grid-cols-3";

  return (
    <div className={`grid gap-3 ${gridCols}`}>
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
            className="airaware-card rounded-2xl border border-cream-300 bg-white p-4 shadow-sm"
          >
            <div className="flex items-start justify-between gap-2">
              <div>
                <h3 className="text-xs font-bold uppercase tracking-wider text-brown-600">
                  {item.label}
                </h3>
                <p className="mt-1.5 font-mono text-2xl font-bold text-brown-900">
                  {formatPollutantValue(item.value, item.unit)}
                </p>
              </div>
              <span
                className={`shrink-0 rounded-full border px-2 py-0.5 text-[11px] font-semibold ${
                  item.exceeds_who_guideline === true
                    ? "bg-orange-50 text-orange-950 border-orange-300"
                    : item.exceeds_who_guideline === false
                    ? "bg-emerald-50 text-emerald-900 border-emerald-300"
                    : statusMeta.className
                }`}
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
                <div className="flex items-center justify-between text-[11px] text-brown-600">
                  <span>WHO 24h benchmark: {guideline} {item.unit}</span>
                  {hasVal && (
                    <span className="font-mono font-semibold text-brown-800">
                      {((item.value as number) / guideline).toFixed(1)}×
                    </span>
                  )}
                </div>
                <div className="mt-1.5 h-2 w-full overflow-hidden rounded-full bg-cream-200">
                  <div
                    className={`h-full rounded-full ${
                      item.exceeds_who_guideline ? "bg-brown-600" : "bg-emerald-600"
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
