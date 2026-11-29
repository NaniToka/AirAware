import { useCallback, useEffect, useRef, useState } from "react";
import { Bot, ExternalLink, Send, ShieldCheck, Sparkles } from "lucide-react";
import { DecisionTracePanel } from "../components/DecisionTracePanel";
import { api } from "../services/api";
import type {
  AssistantChatResponse,
  LocationRef,
  SupportedLanguage,
} from "../types/api";

interface AssistantPageProps {
  location: LocationRef;
  language: SupportedLanguage;
  initialPrompt?: string;
  onConsumeInitialPrompt: () => void;
  onAnnounce: (msg: string) => void;
}

interface ChatTurn {
  id: string;
  role: "user" | "assistant";
  userText?: string;
  response?: AssistantChatResponse;
}

const SUGGESTED_PROMPTS = [
  "Should I go jogging outdoors this morning?",
  "Should I open my windows right now?",
  "How can my family reduce indoor pollution without an air purifier?",
  "Explain PM2.5 in simple language.",
  "Why does winter smog get worse on calm mornings?",
  "What low-cost sustainable commute choices fit today?",
];

export function AssistantPage({
  location,
  language,
  initialPrompt,
  onConsumeInitialPrompt,
  onAnnounce,
}: AssistantPageProps) {
  const [turns, setTurns] = useState<ChatTurn[]>([]);
  const [input, setInput] = useState("");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [selectedLang, setSelectedLang] = useState<SupportedLanguage>(language);
  const formRef = useRef<HTMLFormElement>(null);

  const sessionIdRef = useRef<string | null>(null);
  const sendingRef = useRef(false);

  useEffect(() => {
    sessionIdRef.current = sessionId;
  }, [sessionId]);

  useEffect(() => {
    setSelectedLang(language);
  }, [language]);

  const sendMessage = useCallback(
    async (textToSend: string) => {
      const trimmed = textToSend.trim();
      if (!trimmed || sendingRef.current) return;

      const tempId = `user-${Date.now()}`;
      setTurns((prev) => [...prev, { id: tempId, role: "user", userText: trimmed }]);
      setInput("");
      sendingRef.current = true;
      setSending(true);

      try {
        const res = await api.chatAssistant({
          message: trimmed,
          session_id: sessionIdRef.current,
          latitude: location.latitude,
          longitude: location.longitude,
          location_name: location.name,
          language: selectedLang,
        });
        sessionIdRef.current = res.session_id;
        setSessionId(res.session_id);
        setTurns((prev) => [
          ...prev,
          { id: res.message_id, role: "assistant", response: res },
        ]);
        onAnnounce("AirAware AI response ready.");
      } catch {
        onAnnounce("Unable to reach assistant endpoint. Please try again.");
      } finally {
        sendingRef.current = false;
        setSending(false);
      }
    },
    [location.latitude, location.longitude, location.name, selectedLang, onAnnounce]
  );

  useEffect(() => {
    if (initialPrompt && initialPrompt.trim()) {
      const q = initialPrompt;
      onConsumeInitialPrompt();
      void sendMessage(q);
    }
  }, [initialPrompt, onConsumeInitialPrompt, sendMessage]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    void sendMessage(input);
  };

  // IME-safe Enter-to-submit per modern web guidance (protects Hindi/Telugu/IME composition)
  const handleTextareaKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      const nativeEvt = e.nativeEvent as KeyboardEvent;
      if (nativeEvt.isComposing || nativeEvt.keyCode === 229) {
        return;
      }
      formRef.current?.requestSubmit();
    }
  };

  return (
    <div className="flex flex-col gap-5">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-brown-950">
            AirAware GenAI Environmental Assistant
          </h1>
          <p className="mt-1 text-sm text-brown-700">
            Grounded in {location.name}&apos;s live telemetry, your lifestyle preferences, deterministic rules, and authoritative WHO/EPA/CPCB sources.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <label htmlFor="chat-lang" className="text-xs font-medium text-brown-800">
            Response Language:
          </label>
          <select
            id="chat-lang"
            value={selectedLang}
            onChange={(e) => setSelectedLang(e.target.value as SupportedLanguage)}
            className="min-h-[42px] rounded-xl border border-cream-400 bg-white px-3 text-xs font-medium text-brown-950"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी (Hindi)</option>
            <option value="te">తెలుగు (Telugu)</option>
          </select>
        </div>
      </div>

      {/* Chat Transcript Region */}
      <div className="rounded-2xl border border-cream-300 bg-cream-50 p-4 sm:p-5 space-y-5 min-h-[340px] shadow-sm">
        {turns.length === 0 && (
          <div className="flex flex-col items-center justify-center py-8 text-center space-y-3">
            <span className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-brown-50 border border-brown-200 text-brown-700">
              <Bot className="h-6 w-6" aria-hidden="true" />
            </span>
            <h2 className="text-base font-semibold text-brown-950">
              Ask about air quality, indoor protection, or sustainable commutes
            </h2>
            <p className="max-w-lg text-xs text-brown-700 leading-relaxed">
              Every advisory reply follows a traceable 6-part structure (Direct answer, Environmental context, Personalized advice, Reason, Sustainable alternative, Limitations) and never invents live readings.
            </p>
          </div>
        )}

        {turns.map((turn) => {
          if (turn.role === "user") {
            return (
              <div key={turn.id} className="flex justify-end">
                <div className="max-w-xl rounded-2xl rounded-ee-sm bg-brown-600 px-4 py-3 text-sm font-medium text-white shadow-sm">
                  {turn.userText}
                </div>
              </div>
            );
          }
          const res = turn.response;
          if (!res) return null;
          const r = res.structured_reply;
          const engineBadge = res.used_fallback
            ? "Smart Decision Engine"
            : `Gemini (${res.model_used})`;

          if (r.reply_mode === "conversational") {
            return (
              <article
                key={turn.id}
                className="max-w-2xl rounded-2xl rounded-es-sm border border-cream-300 bg-white p-4 shadow-sm space-y-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-cream-300 pb-2">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-brown-700">
                    <Bot className="h-4 w-4" aria-hidden="true" />
                    <span>AirAware AI</span>
                  </span>
                  <span className="font-mono text-[11px] text-brown-500">
                    {engineBadge}
                  </span>
                </div>

                <p className="text-sm text-brown-950 leading-relaxed">{r.direct_answer}</p>

                {r.personalized_recommendations.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {r.personalized_recommendations.map((hint) => (
                      <button
                        key={hint}
                        type="button"
                        onClick={() => void sendMessage(hint)}
                        disabled={sending}
                        className="rounded-full border border-brown-300 bg-cream-100 px-3 py-1 text-xs font-medium text-brown-800 hover:bg-brown-50"
                      >
                        {hint}
                      </button>
                    ))}
                  </div>
                )}
              </article>
            );
          }

          return (
            <article
              key={turn.id}
              className="max-w-3xl rounded-2xl rounded-es-sm border border-cream-300 bg-white p-5 shadow-sm space-y-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-cream-300 pb-2.5">
                <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-brown-700">
                  <ShieldCheck className="h-4 w-4" aria-hidden="true" />
                  <span>AirAware AI • Safety Verified</span>
                </span>
                <span className="font-mono text-[11px] text-brown-500">
                  {engineBadge}
                </span>
              </div>

              <div className="space-y-3 text-sm">
                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-brown-700">
                    1. Direct Answer
                  </h3>
                  <p className="mt-1 font-medium text-brown-950 leading-relaxed">
                    {r.direct_answer}
                  </p>
                </div>

                <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-brown-600">
                    2. Environmental Context
                  </h3>
                  <p className="mt-1 text-xs text-brown-900 leading-relaxed">
                    {r.environmental_context}
                  </p>
                </div>

                <div>
                  <h3 className="text-xs font-semibold uppercase tracking-wider text-brown-700">
                    3. Personalized Recommendations
                  </h3>
                  <ul className="mt-1 list-disc space-y-1 ps-5 text-brown-900">
                    {r.personalized_recommendations.map((rec, i) => (
                      <li key={i}>{rec}</li>
                    ))}
                  </ul>
                </div>

                <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                  <div className="rounded-xl border border-cream-300 bg-cream-100 p-3">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-brown-600">
                      4. Why It Matters
                    </h3>
                    <p className="mt-1 text-xs text-brown-800 leading-relaxed">
                      {r.explanation}
                    </p>
                  </div>
                  <div className="rounded-xl border border-brown-200 bg-brown-50 p-3">
                    <h3 className="text-xs font-semibold uppercase tracking-wider text-brown-800">
                      5. Sustainable Alternative
                    </h3>
                    <p className="mt-1 text-xs text-brown-900 leading-relaxed">
                      {r.sustainable_alternative}
                    </p>
                  </div>
                </div>

                <div className="rounded-xl border border-cream-300 bg-cream-100 p-3 text-xs text-brown-700 space-y-1">
                  <p>
                    <strong className="text-brown-900">Data Limitations:</strong>{" "}
                    {r.data_limitations}
                  </p>
                  <p>{r.safety_disclaimer}</p>
                </div>
              </div>

              {res.sources.length > 0 && (
                <div className="pt-1">
                  <p className="text-[11px] font-semibold uppercase tracking-wider text-brown-600 mb-2">
                    Grounded Sources
                  </p>
                  <div className="flex flex-wrap gap-2">
                    {res.sources.map((src) => (
                      <a
                        key={src.id}
                        href={src.reference_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1.5 rounded-full border border-cream-400 bg-cream-100 px-3 py-1 text-xs font-medium text-brown-800 hover:bg-brown-50"
                      >
                        <span>{src.title}</span>
                        <ExternalLink className="h-3 w-3" aria-hidden="true" />
                      </a>
                    ))}
                  </div>
                </div>
              )}

              <DecisionTracePanel decision={res.decision_output} />
            </article>
          );
        })}

        {sending && (
          <div className="text-xs text-brown-700 flex items-center gap-2 font-medium">
            <Sparkles className="h-4 w-4 animate-pulse" aria-hidden="true" />
            <span>Evaluating decision rules and generating grounded explanation...</span>
          </div>
        )}
      </div>

      {/* Suggested Prompts */}
      <div className="flex flex-wrap gap-2">
        {SUGGESTED_PROMPTS.map((prompt) => (
          <button
            key={prompt}
            type="button"
            onClick={() => void sendMessage(prompt)}
            disabled={sending}
            className="rounded-full border border-cream-400 bg-white px-3.5 py-1.5 text-xs font-medium text-brown-800 shadow-sm hover:border-brown-400 hover:bg-cream-50"
          >
            {prompt}
          </button>
        ))}
      </div>

      {/* Chat Composer */}
      <form
        ref={formRef}
        onSubmit={handleSubmit}
        className="flex flex-col gap-2 sm:flex-row sm:items-end"
      >
        <div className="flex-1">
          <label htmlFor="assistant-chat-input" className="visually-hidden">
            Ask AirAware AI a question
          </label>
          <textarea
            id="assistant-chat-input"
            rows={2}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleTextareaKeyDown}
            placeholder="Ask anything about today's air quality, routines, indoor hacks, or sustainable choices... (Enter to send, Shift+Enter for newline)"
            className="w-full rounded-xl border border-cream-400 bg-white p-3.5 text-sm text-brown-950 placeholder:text-brown-400 shadow-sm"
          />
        </div>
        <button
          type="submit"
          disabled={sending || !input.trim()}
          className="min-h-[48px] inline-flex items-center justify-center gap-2 rounded-xl bg-brown-600 px-5 text-sm font-semibold text-white shadow-sm hover:bg-brown-700 disabled:opacity-50"
        >
          <Send className="h-4 w-4" aria-hidden="true" />
          <span>Send</span>
        </button>
      </form>
    </div>
  );
}
