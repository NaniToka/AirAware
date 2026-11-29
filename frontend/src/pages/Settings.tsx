import { useEffect, useState } from "react";
import { CheckCircle2, Save, UserCheck } from "lucide-react";
import { api, setStoredToken } from "../services/api";
import type {
  AuthSessionResponse,
  SupportedLanguage,
  UserPreferencesPayload,
} from "../types/api";

interface SettingsPageProps {
  session: AuthSessionResponse | null;
  preferences: UserPreferencesPayload;
  onSavePreferences: (prefs: UserPreferencesPayload) => Promise<UserPreferencesPayload>;
  onRefreshSession: () => Promise<void>;
  onAnnounce: (msg: string) => void;
}

export function SettingsPage({
  session,
  preferences,
  onSavePreferences,
  onRefreshSession,
  onAnnounce,
}: SettingsPageProps) {
  const [formState, setFormState] = useState<UserPreferencesPayload>(preferences);
  const [savedFlag, setSavedFlag] = useState(false);

  useEffect(() => {
    setFormState(preferences);
  }, [preferences]);

  // Optional account upgrade/login state (never required to use AirAware)
  const [authMode, setAuthMode] = useState<"register" | "login">("register");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [authMessage, setAuthMessage] = useState<string | null>(null);

  const handlePrefsSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await onSavePreferences(formState);
    setSavedFlag(true);
    onAnnounce("Preferences saved.");
    setTimeout(() => setSavedFlag(false), 3000);
  };

  const handleAuthSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setAuthMessage(null);
    try {
      const res =
        authMode === "register"
          ? await api.register({
              email,
              password,
              display_name: displayName || "Community Member",
              preferred_language: formState.preferred_language,
            })
          : await api.login({ email, password });
      setStoredToken(res.access_token);
      await onRefreshSession();
      setAuthMessage(`Signed in as ${res.email ?? res.display_name}.`);
      setPassword("");
    } catch (err) {
      setAuthMessage(err instanceof Error ? err.message : "Authentication failed.");
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-brown-950">
          Personalization &amp; Privacy Settings
        </h1>
        <p className="mt-1 text-sm text-brown-700">
          Customize your lifestyle profile without providing sensitive medical diagnoses or persistent location tracking.
        </p>
      </div>

      <form
        onSubmit={handlePrefsSubmit}
        className="rounded-2xl border border-cream-300 bg-white p-5 shadow-sm space-y-5"
      >
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <label htmlFor="pref-language" className="block text-xs font-medium text-brown-800 mb-1">
              Preferred Language
            </label>
            <select
              id="pref-language"
              value={formState.preferred_language}
              onChange={(e) =>
                setFormState((prev) => ({
                  ...prev,
                  preferred_language: e.target.value as SupportedLanguage,
                }))
              }
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            >
              <option value="en">English</option>
              <option value="hi">हिन्दी (Hindi)</option>
              <option value="te">తెలుగు (Telugu)</option>
            </select>
          </div>

          <div>
            <label htmlFor="pref-persona" className="block text-xs font-medium text-brown-800 mb-1">
              Household / Lifestyle Role
            </label>
            <select
              id="pref-persona"
              value={formState.persona}
              onChange={(e) => setFormState((prev) => ({ ...prev, persona: e.target.value }))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            >
              <option value="family">Family with Children</option>
              <option value="student">College Student</option>
              <option value="working_professional">Working Professional</option>
              <option value="older_adult">Older Adult</option>
              <option value="community_organizer">Community Organizer</option>
            </select>
          </div>

          <div>
            <label htmlFor="pref-commute" className="block text-xs font-medium text-brown-800 mb-1">
              Default Commute Mode
            </label>
            <select
              id="pref-commute"
              value={formState.commute_mode}
              onChange={(e) => setFormState((prev) => ({ ...prev, commute_mode: e.target.value }))}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            >
              <option value="public_bus">Public Bus</option>
              <option value="metro_rail">Metro / Rail</option>
              <option value="two_wheeler">Two-Wheeler</option>
              <option value="petrol_car_solo">Solo Petrol Car</option>
              <option value="carpool_3_people">Carpool</option>
              <option value="bicycle">Bicycle</option>
              <option value="walking">Walking</option>
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
          {savedFlag ? (
            <span className="inline-flex items-center gap-1.5 text-xs font-medium text-emerald-700">
              <CheckCircle2 className="h-4 w-4" aria-hidden="true" />
              <span>Preferences saved to your isolated profile.</span>
            </span>
          ) : (
            <span className="text-xs text-brown-600">
              Active Workspace ID: <code className="font-mono text-brown-800">{session?.user_id.slice(0, 8) ?? "..."}</code>
            </span>
          )}

          <button
            type="submit"
            className="min-h-[46px] inline-flex items-center gap-2 rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white shadow-sm hover:bg-brown-700"
          >
            <Save className="h-4 w-4" aria-hidden="true" />
            <span>Save Preferences</span>
          </button>
        </div>
      </form>

      {/* Optional Account Sync */}
      <section className="rounded-2xl border border-cream-300 bg-white p-5 shadow-sm space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <UserCheck className="h-5 w-5 text-brown-600" aria-hidden="true" />
            <h2 className="text-base font-semibold text-brown-950">
              Optional Account Sign-In ({session?.is_anonymous ? "Guest Mode" : session?.email})
            </h2>
          </div>
          <div className="flex gap-2">
            <button
              type="button"
              onClick={() => setAuthMode("register")}
              aria-pressed={authMode === "register"}
              className={`min-h-[38px] rounded-lg border px-3 text-xs font-medium transition-colors ${
                authMode === "register"
                  ? "border-brown-600 bg-brown-600 text-white"
                  : "border-cream-400 bg-cream-50 text-brown-800 hover:bg-cream-100"
              }`}
            >
              Create Account
            </button>
            <button
              type="button"
              onClick={() => setAuthMode("login")}
              aria-pressed={authMode === "login"}
              className={`min-h-[38px] rounded-lg border px-3 text-xs font-medium transition-colors ${
                authMode === "login"
                  ? "border-brown-600 bg-brown-600 text-white"
                  : "border-cream-400 bg-cream-50 text-brown-800 hover:bg-cream-100"
              }`}
            >
              Sign In
            </button>
          </div>
        </div>

        <form onSubmit={handleAuthSubmit} className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          {authMode === "register" && (
            <div>
              <label htmlFor="auth-name" className="block text-xs font-medium text-brown-800 mb-1">
                Display Name
              </label>
              <input
                id="auth-name"
                type="text"
                name="display_name"
                autoComplete="name"
                required
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
              />
            </div>
          )}

          <div>
            <label htmlFor="auth-email" className="block text-xs font-medium text-brown-800 mb-1">
              Email Address
            </label>
            <input
              id="auth-email"
              type="email"
              name="email"
              autoComplete="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            />
            <span className="error-msg">Enter a valid email address (you@example.com).</span>
          </div>

          <div>
            <label htmlFor="auth-password" className="block text-xs font-medium text-brown-800 mb-1">
              Password (min 8 chars)
            </label>
            <input
              id="auth-password"
              type="password"
              name="password"
              minLength={8}
              required
              autoComplete={authMode === "register" ? "new-password" : "current-password"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full min-h-[46px] rounded-xl border border-cream-400 bg-cream-50 px-3 text-sm text-brown-950"
            />
            <span className="error-msg">Password must be at least 8 characters.</span>
          </div>

          <div className="sm:col-span-3 flex items-center justify-between gap-3">
            <span className="text-xs font-medium text-brown-700">{authMessage ?? ""}</span>
            <button
              type="submit"
              className="min-h-[44px] rounded-xl border border-brown-600 bg-brown-50 px-5 text-sm font-medium text-brown-800 hover:bg-brown-100"
            >
              {authMode === "register" ? "Register & Save Workspace" : "Sign In"}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
