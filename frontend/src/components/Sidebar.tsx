import {
  Activity,
  Bot,
  Calculator,
  CalendarClock,
  Home,
  LayoutDashboard,
  Leaf,
  MapPin,
  Menu,
  Settings,
  Wind,
  X,
} from "lucide-react";
import type { NavSection, SupportedLanguage } from "../types/api";
import { TRANSLATIONS } from "../i18n/translations";

interface SidebarProps {
  activeSection: NavSection;
  onSelect: (section: NavSection) => void;
  language: SupportedLanguage;
  mobileOpen: boolean;
  onToggleMobile: () => void;
}

const NAV_ITEMS: Array<{ id: NavSection; icon: typeof LayoutDashboard }> = [
  { id: "overview", icon: LayoutDashboard },
  { id: "air-quality", icon: Activity },
  { id: "location-map", icon: MapPin },
  { id: "daily-planner", icon: CalendarClock },
  { id: "indoor-air", icon: Home },
  { id: "sustainable-living", icon: Leaf },
  { id: "environmental-impact", icon: Calculator },
  { id: "assistant", icon: Bot },
  { id: "settings", icon: Settings },
];

export function Sidebar({
  activeSection,
  onSelect,
  language,
  mobileOpen,
  onToggleMobile,
}: SidebarProps) {
  const t = TRANSLATIONS[language];

  const handleNavClick = (section: NavSection) => {
    onSelect(section);
    if (mobileOpen) {
      onToggleMobile();
    }
  };

  const navList = (
    <ul className="space-y-1.5" role="list">
      {NAV_ITEMS.map(({ id, icon: Icon }) => {
        const active = activeSection === id;
        return (
          <li key={id}>
            <button
              type="button"
              onClick={() => handleNavClick(id)}
              aria-current={active ? "page" : undefined}
              className={`w-full min-h-[44px] flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-colors ${
                active
                  ? "bg-emerald-500/15 text-emerald-300 border border-emerald-500/40 shadow-sm"
                  : "text-slate-300 hover:bg-slate-800/70 hover:text-slate-100 border border-transparent"
              }`}
            >
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span className="truncate">{t.nav[id]}</span>
              {active && (
                <span
                  aria-hidden="true"
                  className="ms-auto h-2 w-2 rounded-full bg-emerald-400"
                />
              )}
            </button>
          </li>
        );
      })}
    </ul>
  );

  return (
    <>
      {/* Mobile top bar toggle */}
      <div className="lg:hidden flex items-center justify-between border-b border-slate-800 bg-[#0b1220] px-4 py-3">
        <div className="flex items-center gap-2.5">
          <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-emerald-300">
            <Wind className="h-5 w-5" aria-hidden="true" />
          </span>
          <div>
            <span className="text-base font-bold tracking-tight text-slate-100">
              AirAware AI
            </span>
          </div>
        </div>
        <button
          type="button"
          onClick={onToggleMobile}
          aria-expanded={mobileOpen}
          aria-controls="mobile-nav-drawer"
          aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
          className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-lg border border-slate-700/80 text-slate-200 hover:bg-slate-800"
        >
          {mobileOpen ? (
            <X className="h-5 w-5" aria-hidden="true" />
          ) : (
            <Menu className="h-5 w-5" aria-hidden="true" />
          )}
        </button>
      </div>

      {/* Mobile collapsible navigation drawer */}
      {mobileOpen && (
        <div
          id="mobile-nav-drawer"
          className="lg:hidden border-b border-slate-800 bg-[#0b1220] px-4 py-3"
        >
          <nav aria-label="Mobile Primary">{navList}</nav>
        </div>
      )}

      {/* Desktop persistent left rail */}
      <aside className="hidden lg:flex lg:w-64 lg:shrink-0 lg:flex-col border-e border-slate-800/80 bg-[#0b1220] p-4">
        <div className="flex items-center gap-3 px-2 pb-5 pt-1 border-b border-slate-800/80">
          <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 border border-emerald-500/40 text-emerald-300">
            <Wind className="h-5 w-5" aria-hidden="true" />
          </span>
          <div className="min-w-0">
            <p className="text-base font-bold tracking-tight text-slate-100">
              AirAware AI
            </p>
            <p className="text-xs text-cyan-300/90 truncate">Environmental Intel</p>
          </div>
        </div>

        <nav aria-label="Primary" className="mt-5 flex-1 scroll-region">
          {navList}
        </nav>

        <div className="mt-4 rounded-xl border border-slate-800 bg-slate-900/60 p-3 text-xs text-slate-400">
          <p className="font-medium text-slate-300">Hybrid Grounded AI</p>
          <p className="mt-1 leading-relaxed">
            Rules decide. Live data supports. GenAI explains transparently.
          </p>
        </div>
      </aside>
    </>
  );
}
