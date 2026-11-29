import { Cpu } from "lucide-react";
import type { DecisionEngineOutput } from "../types/api";

interface DecisionTracePanelProps {
  decision: DecisionEngineOutput | null;
}

export function DecisionTracePanel({ decision }: DecisionTracePanelProps) {
  if (!decision) return null;

  return (
    <details className="rounded-2xl border border-slate-800 bg-[#0d1628] p-4">
      <summary className="cursor-pointer list-none flex items-center justify-between gap-2 text-sm font-semibold text-cyan-200">
        <span className="flex items-center gap-2">
          <Cpu className="h-4 w-4 text-cyan-300" aria-hidden="true" />
          <span>Inspect 6-Step Contextual Environmental Decision Trace</span>
        </span>
        <span className="text-xs text-slate-400">Expand</span>
      </summary>
      <div className="mt-4 space-y-3">
        <ol className="space-y-2">
          {decision.trace_steps.map((step) => (
            <li
              key={step.step}
              className="rounded-xl border border-slate-800 bg-[#101a2e] p-3 text-xs"
            >
              <span className="font-mono font-semibold text-emerald-300">
                Step {step.step} • {step.name}:
              </span>{" "}
              <span className="text-slate-300">{step.summary}</span>
            </li>
          ))}
        </ol>
        <div className="rounded-xl border border-slate-800 bg-[#101a2e] p-3 text-xs text-slate-300">
          <p className="font-semibold text-slate-200">Active Safety Constraints</p>
          <ul className="mt-1.5 list-disc space-y-1 ps-5">
            {decision.safety_constraints.map((rule) => (
              <li key={rule}>{rule}</li>
            ))}
          </ul>
        </div>
      </div>
    </details>
  );
}
