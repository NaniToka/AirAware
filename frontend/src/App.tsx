import { Suspense, lazy, useEffect, useState } from "react";
import { MotionConfig } from "framer-motion";
import { LiveAnnouncer } from "./components/LiveAnnouncer";
import { OnboardingDialog } from "./components/OnboardingDialog";
import { Sidebar } from "./components/Sidebar";
import { TopHeader } from "./components/TopHeader";
import { useAirAwareSession } from "./hooks/useAirAwareSession";
import { useEnvironmentData } from "./hooks/useEnvironmentData";
import { Dashboard } from "./pages/Dashboard";
import type { NavSection, SupportedLanguage } from "./types/api";

const AirQualityPage = lazy(() =>
  import("./pages/AirQuality").then((m) => ({ default: m.AirQualityPage }))
);
const AssistantPage = lazy(() =>
  import("./pages/Assistant").then((m) => ({ default: m.AssistantPage }))
);
const DailyPlannerPage = lazy(() =>
  import("./pages/DailyPlanner").then((m) => ({ default: m.DailyPlannerPage }))
);
const EnvironmentalImpactPage = lazy(() =>
  import("./pages/EnvironmentalImpact").then((m) => ({
    default: m.EnvironmentalImpactPage,
  }))
);
const IndoorAirPage = lazy(() =>
  import("./pages/IndoorAir").then((m) => ({ default: m.IndoorAirPage }))
);
const LocationMapPage = lazy(() =>
  import("./pages/LocationMap").then((m) => ({ default: m.LocationMapPage }))
);
const SettingsPage = lazy(() =>
  import("./pages/Settings").then((m) => ({ default: m.SettingsPage }))
);
const SustainableLivingPage = lazy(() =>
  import("./pages/SustainableLiving").then((m) => ({
    default: m.SustainableLivingPage,
  }))
);

const ONBOARDING_KEY = "airaware_onboarded_v1";

export function App() {
  const {
    session,
    preferences,
    ready,
    savePreferences,
    selectLocation,
    setLanguage,
    refreshSession,
  } = useAirAwareSession();

  const { airQuality, weather, trends, decision, watchlist, loading, error, refresh } =
    useEnvironmentData(preferences.preferred_location);

  const [section, setSection] = useState<NavSection>("overview");
  const [mobileOpen, setMobileOpen] = useState(false);
  const [queuedPrompt, setQueuedPrompt] = useState<string | undefined>(undefined);
  const [announcement, setAnnouncement] = useState("");
  const [onboardingOpen, setOnboardingOpen] = useState(false);

  useEffect(() => {
    try {
      if (!window.localStorage.getItem(ONBOARDING_KEY)) {
        setOnboardingOpen(true);
      }
    } catch {
      // ignore storage unavailability
    }
  }, []);

  useEffect(() => {
    document.documentElement.lang = preferences.preferred_language;
  }, [preferences.preferred_language]);

  const handleNavigate = (next: NavSection, quickPrompt?: string) => {
    if (quickPrompt) {
      setQueuedPrompt(quickPrompt);
    }
    setSection(next);
  };

  const handleOnboardingComplete = async (cfg: {
    language: SupportedLanguage;
    persona: string;
    location: typeof preferences.preferred_location;
  }) => {
    try {
      window.localStorage.setItem(ONBOARDING_KEY, "1");
    } catch {
      // ignore
    }
    setOnboardingOpen(false);
    await savePreferences({
      ...preferences,
      preferred_language: cfg.language,
      persona: cfg.persona,
      preferred_location: cfg.location,
    });
    setAnnouncement(`Configured AirAware AI for ${cfg.location.name}.`);
  };

  const handleOnboardingClose = () => {
    try {
      window.localStorage.setItem(ONBOARDING_KEY, "1");
    } catch {
      // ignore
    }
    setOnboardingOpen(false);
  };

  const sectionFallback = (
    <div
      role="status"
      className="rounded-2xl border border-cream-300 bg-white p-6 text-sm font-medium text-brown-700 shadow-sm"
    >
      Loading AirAware view...
    </div>
  );

  return (
    <MotionConfig reducedMotion="user">
      <div className="min-h-[100dvb] flex flex-col lg:flex-row bg-cream-100 text-brown-900">
        <a href="#main-content" className="skip-link">
          Skip to main content
        </a>

        <Sidebar
          activeSection={section}
          onSelect={(next) => handleNavigate(next)}
          language={preferences.preferred_language}
          mobileOpen={mobileOpen}
          onToggleMobile={() => setMobileOpen((prev) => !prev)}
        />

        <div className="flex-1 min-w-0 flex flex-col">
          <TopHeader
            location={preferences.preferred_location}
            language={preferences.preferred_language}
            loading={loading || !ready}
            onSelectLocation={(loc) => void selectLocation(loc)}
            onChangeLanguage={(lang) => void setLanguage(lang)}
            onRefresh={() => void refresh()}
            onOpenSetup={() => setOnboardingOpen(true)}
            onAnnounce={setAnnouncement}
          />

          <main id="main-content" tabIndex={-1} className="flex-1 p-4 sm:p-6">
            {error && (
              <div
                role="alert"
                className="mb-5 rounded-xl border border-red-300 bg-red-50 p-3.5 text-xs font-medium text-red-900"
              >
                {error}
              </div>
            )}

            {section === "overview" && (
              <Dashboard
                location={preferences.preferred_location}
                language={preferences.preferred_language}
                airQuality={airQuality}
                weather={weather}
                trends={trends}
                decision={decision}
                watchlist={watchlist}
                loading={loading}
                onSelectLocation={(loc) => void selectLocation(loc)}
                onNavigate={handleNavigate}
              />
            )}

            <Suspense fallback={sectionFallback}>
              {section === "air-quality" && (
                <AirQualityPage
                  airQuality={airQuality}
                  trends={trends}
                  loading={loading}
                  onExplainPollutant={(q) => handleNavigate("assistant", q)}
                />
              )}

              {section === "location-map" && (
                <LocationMapPage
                  location={preferences.preferred_location}
                  airQuality={airQuality}
                  watchlist={watchlist}
                  onSelectLocation={(loc) => void selectLocation(loc)}
                  onAnnounce={setAnnouncement}
                />
              )}

              {section === "daily-planner" && (
                <DailyPlannerPage
                  location={preferences.preferred_location}
                  preferences={preferences}
                  language={preferences.preferred_language}
                  onAnnounce={setAnnouncement}
                />
              )}

              {section === "indoor-air" && (
                <IndoorAirPage
                  location={preferences.preferred_location}
                  preferences={preferences}
                  language={preferences.preferred_language}
                  onAnnounce={setAnnouncement}
                />
              )}

              {section === "sustainable-living" && (
                <SustainableLivingPage onNavigate={handleNavigate} />
              )}

              {section === "environmental-impact" && (
                <EnvironmentalImpactPage
                  language={preferences.preferred_language}
                  onAnnounce={setAnnouncement}
                />
              )}

              {section === "assistant" && (
                <AssistantPage
                  location={preferences.preferred_location}
                  language={preferences.preferred_language}
                  initialPrompt={queuedPrompt}
                  onConsumeInitialPrompt={() => setQueuedPrompt(undefined)}
                  onAnnounce={setAnnouncement}
                />
              )}

              {section === "settings" && (
                <SettingsPage
                  session={session}
                  preferences={preferences}
                  onSavePreferences={savePreferences}
                  onRefreshSession={refreshSession}
                  onAnnounce={setAnnouncement}
                />
              )}
            </Suspense>
          </main>

          <footer className="border-t border-cream-300 bg-white px-6 py-3 text-xs text-brown-700 flex flex-wrap items-center justify-between gap-2">
            <span>
              AirAware AI • Environmental telemetry via Open-Meteo; guidance only, not medical advice.
            </span>
            <span>PromptWars Challenge 6 • Grounded Hybrid Intelligence</span>
          </footer>
        </div>

        <OnboardingDialog
          open={onboardingOpen}
          initialLanguage={preferences.preferred_language}
          initialPersona={preferences.persona}
          initialLocation={preferences.preferred_location}
          onComplete={(cfg) => void handleOnboardingComplete(cfg)}
          onClose={handleOnboardingClose}
        />

        <LiveAnnouncer message={announcement} />
      </div>
    </MotionConfig>
  );
}

export default App;
