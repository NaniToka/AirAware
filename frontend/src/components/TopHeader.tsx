import { useEffect, useRef, useState } from "react";
import { Compass, Globe2, RefreshCw, Search, SlidersHorizontal } from "lucide-react";
import { api } from "../services/api";
import type { LocationRef, SupportedLanguage } from "../types/api";
import { TRANSLATIONS } from "../i18n/translations";

interface TopHeaderProps {
  location: LocationRef;
  language: SupportedLanguage;
  loading: boolean;
  onSelectLocation: (loc: LocationRef) => void;
  onChangeLanguage: (lang: SupportedLanguage) => void;
  onRefresh: () => void;
  onOpenSetup: () => void;
  onAnnounce: (msg: string) => void;
}

export function TopHeader({
  location,
  language,
  loading,
  onSelectLocation,
  onChangeLanguage,
  onRefresh,
  onOpenSetup,
  onAnnounce,
}: TopHeaderProps) {
  const t = TRANSLATIONS[language];
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<LocationRef[]>([]);
  const [searching, setSearching] = useState(false);
  const [geoPending, setGeoPending] = useState(false);
  const searchBoxRef = useRef<HTMLElement>(null);

  useEffect(() => {
    if (results.length === 0) return;
    const handlePointerDown = (evt: PointerEvent) => {
      if (searchBoxRef.current && !searchBoxRef.current.contains(evt.target as Node)) {
        setResults([]);
      }
    };
    const handleKeyDown = (evt: KeyboardEvent) => {
      if (evt.key === "Escape") {
        setResults([]);
      }
    };
    document.addEventListener("pointerdown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("pointerdown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [results.length]);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setSearching(true);
    try {
      const found = await api.searchLocations(query.trim(), 6);
      setResults(found);
      onAnnounce(`Found ${found.length} matching locations.`);
    } catch {
      onAnnounce("Location search failed. Please retry.");
    } finally {
      setSearching(false);
    }
  };

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      onAnnounce("Browser geolocation is unavailable; please search manually.");
      return;
    }
    setGeoPending(true);
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        setGeoPending(false);
        const customLoc: LocationRef = {
          id: "browser-geo",
          name: "My Current Location",
          country: "",
          latitude: Number(pos.coords.latitude.toFixed(4)),
          longitude: Number(pos.coords.longitude.toFixed(4)),
          timezone_name: "auto",
        };
        setResults([]);
        onSelectLocation(customLoc);
        onAnnounce("Updated dashboard to your current coordinates.");
      },
      () => {
        setGeoPending(false);
        onAnnounce("Location permission declined; select a city manually instead.");
      },
      { enableHighAccuracy: false, timeout: 8000 }
    );
  };

  return (
    <header className="relative z-[100] border-b border-slate-800/80 bg-[#090f1d]/95 backdrop-blur px-4 py-3 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="min-w-0">
          <div className="flex items-center gap-2 text-xs uppercase tracking-wider text-cyan-300/90">
            <span>{t.selectedLocation}</span>
            <span aria-hidden="true">•</span>
            <span className="font-mono text-slate-400">
              {location.latitude.toFixed(2)}, {location.longitude.toFixed(2)}
            </span>
          </div>
          <p className="truncate text-lg font-semibold text-slate-100">
            {location.name}
            {location.country ? `, ${location.country}` : ""}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <search ref={searchBoxRef} className="relative">
            <form onSubmit={handleSearch} className="flex items-center gap-1.5">
              <label htmlFor="header-city-search" className="visually-hidden">
                {t.searchPlaceholder}
              </label>
              <div className="relative">
                <Search
                  className="pointer-events-none absolute inset-y-0 start-3 my-auto h-4 w-4 text-slate-400"
                  aria-hidden="true"
                />
                <input
                  id="header-city-search"
                  type="search"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search city..."
                  className="min-h-[44px] w-48 sm:w-64 rounded-xl border border-slate-700/80 bg-[#0d1628] ps-9 pe-3 text-sm text-slate-100 placeholder:text-slate-400"
                />
              </div>
              <button
                type="submit"
                disabled={searching}
                className="min-h-[44px] rounded-xl border border-slate-700 bg-slate-800/80 px-3 text-xs font-medium text-slate-200 hover:bg-slate-700"
              >
                {searching ? "..." : "Find"}
              </button>
            </form>

            {results.length > 0 && (
              <ul
                aria-label="Search results"
                className="scroll-region absolute end-0 z-[120] mt-2 max-h-72 w-72 rounded-xl border border-slate-600/80 bg-[#0f192d] p-1.5 shadow-2xl ring-1 ring-black/40"
              >
                {results.map((item) => (
                  <li key={item.id}>
                    <button
                      type="button"
                      onClick={() => {
                        onSelectLocation(item);
                        setResults([]);
                        setQuery("");
                      }}
                      className="w-full min-h-[40px] flex items-center justify-between rounded-lg px-3 py-2 text-start text-sm text-slate-200 hover:bg-slate-800"
                    >
                      <span className="truncate font-medium">{item.name}</span>
                      <span className="ms-2 shrink-0 text-xs text-slate-400">
                        {item.country}
                      </span>
                    </button>
                  </li>
                ))}
                <li>
                  <button
                    type="button"
                    onClick={() => setResults([])}
                    className="w-full py-1.5 text-center text-xs text-slate-400 hover:text-slate-200"
                  >
                    Close results
                  </button>
                </li>
              </ul>
            )}
          </search>

          <button
            type="button"
            onClick={handleUseMyLocation}
            disabled={geoPending}
            className="min-h-[44px] inline-flex items-center gap-1.5 rounded-xl border border-slate-700/80 bg-[#0d1628] px-3 text-xs font-medium text-slate-200 hover:border-cyan-400/50"
          >
            <Compass className="h-4 w-4 text-cyan-300" aria-hidden="true" />
            <span className="hidden sm:inline">
              {geoPending ? "Locating..." : t.useMyLocation}
            </span>
          </button>

          <div className="flex items-center gap-1 rounded-xl border border-slate-700/80 bg-[#0d1628] px-2">
            <Globe2 className="h-4 w-4 text-emerald-400" aria-hidden="true" />
            <label htmlFor="header-lang-select" className="visually-hidden">
              Select language
            </label>
            <select
              id="header-lang-select"
              value={language}
              onChange={(e) => onChangeLanguage(e.target.value as SupportedLanguage)}
              className="min-h-[42px] bg-transparent text-xs font-medium text-slate-200 focus:outline-none"
            >
              <option value="en" className="bg-slate-900">
                EN
              </option>
              <option value="hi" className="bg-slate-900">
                HI
              </option>
              <option value="te" className="bg-slate-900">
                TE
              </option>
            </select>
          </div>

          <button
            type="button"
            onClick={onRefresh}
            disabled={loading}
            aria-label="Refresh environmental readings"
            className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-xl border border-slate-700/80 bg-[#0d1628] text-slate-200 hover:border-emerald-400/50"
          >
            <RefreshCw
              className={`h-4 w-4 ${loading ? "animate-spin text-emerald-400" : ""}`}
              aria-hidden="true"
            />
          </button>

          <button
            type="button"
            onClick={onOpenSetup}
            aria-label="Quick profile setup"
            className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-xl border border-slate-700/80 bg-[#0d1628] text-slate-200 hover:border-cyan-400/50"
          >
            <SlidersHorizontal className="h-4 w-4" aria-hidden="true" />
          </button>
        </div>
      </div>
    </header>
  );
}
