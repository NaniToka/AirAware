import { useEffect, useId, useRef, useState } from "react";
import { Wind, X } from "lucide-react";
import type { LocationRef, SupportedLanguage } from "../types/api";
import { api } from "../services/api";

interface OnboardingDialogProps {
  open: boolean;
  initialLanguage: SupportedLanguage;
  initialPersona: string;
  initialLocation: LocationRef;
  onComplete: (config: {
    language: SupportedLanguage;
    persona: string;
    location: LocationRef;
  }) => void;
  onClose: () => void;
}

const PERSONAS = [
  { id: "family", label: "Family with Children" },
  { id: "student", label: "College Student" },
  { id: "working_professional", label: "Working Professional" },
  { id: "older_adult", label: "Older Adult" },
  { id: "community_organizer", label: "Community Organizer" },
];

export function OnboardingDialog({
  open,
  initialLanguage,
  initialPersona,
  initialLocation,
  onComplete,
  onClose,
}: OnboardingDialogProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [language, setLanguage] = useState<SupportedLanguage>(initialLanguage);
  const [persona, setPersona] = useState<string>(initialPersona);
  const [selectedLoc, setSelectedLoc] = useState<LocationRef>(initialLocation);
  const [cities, setCities] = useState<LocationRef[]>([initialLocation]);

  useEffect(() => {
    api.searchLocations("").then(setCities).catch(() => {});
  }, []);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby={titleId}
      onCancel={onClose}
      className="airaware-dialog"
    >
      <div className="p-6 space-y-5">
        <div className="flex items-start justify-between gap-4 border-b border-slate-700/60 pb-4">
          <div className="flex items-center gap-3">
            <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-emerald-300">
              <Wind className="h-5 w-5" aria-hidden="true" />
            </span>
            <div>
              <h1 id={titleId} className="text-xl font-semibold text-slate-100">
                Welcome to AirAware AI
              </h1>
              <p className="text-sm text-slate-400">
                Understand the air. Make smarter choices. Breathe better.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close setup dialog"
            className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-lg border border-slate-700/70 text-slate-300 hover:bg-slate-800"
          >
            <X className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        <p className="text-sm text-slate-300 leading-relaxed">
          AirAware AI combines verified air-quality and weather data with a deterministic decision engine and GenAI explanations so you can adapt outdoor plans, indoor ventilation, and commutes during urban smog.
        </p>

        <form
          onSubmit={(e) => {
            e.preventDefault();
            onComplete({ language, persona, location: selectedLoc });
          }}
          className="space-y-4"
        >
          <fieldset className="space-y-2">
            <legend className="text-sm font-medium text-slate-200">Preferred Language</legend>
            <div className="grid grid-cols-3 gap-2">
              {(
                [
                  { code: "en", label: "English" },
                  { code: "hi", label: "हिन्दी (Hindi)" },
                  { code: "te", label: "తెలుగు (Telugu)" },
                ] as const
              ).map((opt) => (
                <label
                  key={opt.code}
                  className="flex min-h-[44px] cursor-pointer items-center gap-2 rounded-lg border border-slate-700/80 bg-slate-900/70 px-3 py-2 text-sm text-slate-200 hover:border-emerald-500/50"
                >
                  <input
                    type="radio"
                    name="onboarding-lang"
                    value={opt.code}
                    checked={language === opt.code}
                    onChange={() => setLanguage(opt.code)}
                  />
                  <span>{opt.label}</span>
                </label>
              ))}
            </div>
          </fieldset>

          <div className="space-y-1.5">
            <label htmlFor="onboarding-city" className="block text-sm font-medium text-slate-200">
              Primary City
            </label>
            <select
              id="onboarding-city"
              value={selectedLoc.id}
              onChange={(e) => {
                const match = cities.find((c) => c.id === e.target.value);
                if (match) setSelectedLoc(match);
              }}
              className="w-full min-h-[48px] rounded-lg border border-slate-700 bg-slate-900 px-3 text-slate-100"
            >
              {cities.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name} {c.country ? `(${c.country})` : ""}
                </option>
              ))}
            </select>
          </div>

          <div className="space-y-1.5">
            <label htmlFor="onboarding-persona" className="block text-sm font-medium text-slate-200">
              Household or Daily Role
            </label>
            <select
              id="onboarding-persona"
              value={persona}
              onChange={(e) => setPersona(e.target.value)}
              className="w-full min-h-[48px] rounded-lg border border-slate-700 bg-slate-900 px-3 text-slate-100"
            >
              {PERSONAS.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.label}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="min-h-[48px] rounded-lg border border-slate-700 px-4 text-sm font-medium text-slate-300 hover:bg-slate-800"
            >
              Skip for now
            </button>
            <button
              type="submit"
              className="min-h-[48px] rounded-lg bg-emerald-500 px-5 text-sm font-semibold text-slate-950 hover:bg-emerald-400"
            >
              Open Dashboard
            </button>
          </div>
        </form>
      </div>
    </dialog>
  );
}
