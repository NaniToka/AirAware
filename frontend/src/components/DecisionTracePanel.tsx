import { Cpu } from "lucide-react";
import type { DecisionEngineOutput } from "../types/api";

interface DecisionTracePanelProps {
  decision: DecisionEngineOutput | null;
}

export function DecisionTracePanel({ decision }: DecisionTracePanelProps) {
  if (!decision) return null;

  return (
    <details className="rounded-2xl border border-cream-300 bg-white p-4 shadow-sm">
      <summary className="cursor-pointer list-none flex items-center justify-between gap-2 text-sm font-semibold text-brown-800">
        <span className="flex items-center gap-2">
          <Cpu className="h-4 w-4 text-brown-600" aria-hidden="true" />
          <span>Inspect 6-Step Contextual Environmental Decision Trace</span>
        </span>
        <span className="text-xs text-brown-600">Expand</span>
      </summary>
      <div className="mt-4 space-y-3">
        <ol className="space-y-2">
          {decision.trace_steps.map((step) => (
            <li
              key={step.step}
              className="rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs"
            >
              <span className="font-mono font-bold text-brown-700">
                Step {step.step} • {step.name}:
              </span>{" "}
              <span className="text-brown-900">{step.summary}</span>
            </li>
          ))}
        </ol>
        <div className="rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs text-brown-800">
          <p className="font-semibold text-brown-900">Active Safety Constraints</p>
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
