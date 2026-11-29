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
              className={`w-full min-h-[44px] flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm transition-colors ${
                active
                  ? "bg-white text-brown-950 font-semibold shadow-md border border-brown-200"
                  : "text-brown-100 font-medium hover:bg-brown-800 hover:text-white border border-transparent"
              }`}
            >
              <Icon
                className={`h-4 w-4 shrink-0 ${
                  active ? "text-brown-700" : "text-brown-200"
                }`}
                aria-hidden="true"
              />
              <span className="truncate">{t.nav[id]}</span>
              {active && (
                <span
                  aria-hidden="true"
                  className="ms-auto h-2.5 w-2.5 rounded-full bg-brown-600"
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
      <div className="lg:hidden flex items-center justify-between border-b border-brown-800 bg-brown-900 px-4 py-3 text-white">
        <div className="flex items-center gap-2.5">
          <span className="inline-flex h-9 w-9 items-center justify-center rounded-xl bg-brown-50 border border-brown-200 text-brown-800">
            <Wind className="h-5 w-5" aria-hidden="true" />
          </span>
          <div>
            <span className="text-base font-bold tracking-tight text-white">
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
          className="min-h-[44px] min-w-[44px] inline-flex items-center justify-center rounded-lg border border-brown-700 bg-brown-800 text-brown-50 hover:bg-brown-700"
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
          className="lg:hidden border-b border-brown-800 bg-brown-900 px-4 py-3 text-white"
        >
          <nav aria-label="Mobile Primary">{navList}</nav>
        </div>
      )}

      {/* Desktop persistent left rail */}
      <aside className="hidden lg:flex lg:w-64 lg:shrink-0 lg:flex-col border-e border-brown-800 bg-brown-900 p-4 text-white shadow-lg">
        <div className="flex items-center gap-3 px-2 pb-5 pt-1 border-b border-brown-800">
          <span className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-brown-50 text-brown-800 shadow-sm border border-brown-200">
            <Wind className="h-5 w-5" aria-hidden="true" />
          </span>
          <div className="min-w-0">
            <p className="text-base font-bold tracking-tight text-white">
              AirAware AI
            </p>
            <p className="text-xs font-medium text-brown-200 truncate">
              Environmental Intel
            </p>
          </div>
        </div>

        <nav aria-label="Primary" className="mt-5 flex-1 scroll-region">
          {navList}
        </nav>

        <div className="mt-4 rounded-xl border border-brown-700 bg-brown-950 p-3.5 text-xs text-brown-200">
          <p className="font-semibold text-white">Hybrid Grounded AI</p>
          <p className="mt-1 leading-relaxed">
            Rules decide. Live data supports. GenAI explains transparently.
          </p>
        </div>
      </aside>
    </>
  );
}
