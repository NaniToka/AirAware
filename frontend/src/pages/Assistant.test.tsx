import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { api } from "../services/api";
import { AssistantPage } from "../pages/Assistant";

describe("AssistantPage", () => {
  it("blocks Enter submission during IME composition and submits on confirmed Enter", async () => {
    const spy = vi.spyOn(api, "chatAssistant").mockResolvedValue({
      session_id: "sess-1",
      message_id: "msg-1",
      language: "en",
      structured_reply: {
        direct_answer: "Postpone outdoor jogging due to elevated AQI.",
        environmental_context: "AQI 185 (Unhealthy).",
        personalized_recommendations: ["Exercise indoors today."],
        explanation: "Higher breathing volume raises particulate uptake.",
        sustainable_alternative: "Take enclosed metro transit.",
        data_limitations: "Model grid telemetry; no indoor sensor.",
        safety_disclaimer: "Guidance only.",
      },
      formatted_text: "Formatted",
      sources: [],
      decision_output: {
        location: {
          id: "delhi",
          name: "New Delhi",
          country: "India",
          latitude: 28.61,
          longitude: 77.21,
          timezone_name: "Asia/Kolkata",
        },
        situation_category: "poor",
        stagnation_risk: "high",
        data_status: "current",
        official_advisory_action: "caution",
        lowest_exposure_window: null,
        recommendations: [],
        trace_steps: [],
        safety_constraints: [],
      },
      model_used: "deterministic-decision-engine",
      used_fallback: true,
      safety_checks_passed: true,
      created_at: "2026-11-29T06:00:00+00:00",
    });

    render(
      <AssistantPage
        location={{
          id: "delhi",
          name: "New Delhi",
          country: "India",
          latitude: 28.61,
          longitude: 77.21,
          timezone_name: "Asia/Kolkata",
        }}
        language="en"
        onConsumeInitialPrompt={() => {}}
        onAnnounce={() => {}}
      />
    );

    const textarea = screen.getByLabelText(/Ask AirAware AI/i);
    fireEvent.change(textarea, { target: { value: "Should I run?" } });

    // During IME composition (keyCode 229 / isComposing), Enter must NOT submit
    fireEvent.keyDown(textarea, { key: "Enter", isComposing: true, keyCode: 229 });
    expect(spy).not.toHaveBeenCalled();

    // Confirmed Enter submits cleanly
    fireEvent.keyDown(textarea, { key: "Enter", isComposing: false, keyCode: 13 });
    expect(await screen.findByText(/Postpone outdoor jogging/i)).toBeInTheDocument();
    spy.mockRestore();
  });

  it("renders concise conversational bubble without 6-section wall for greetings", async () => {
    const spy = vi.spyOn(api, "chatAssistant").mockResolvedValue({
      session_id: "sess-2",
      message_id: "msg-2",
      language: "en",
      structured_reply: {
        reply_mode: "conversational",
        direct_answer: "Hey! I'm AirAware AI for Kolkata.",
        environmental_context: "US AQI 116",
        personalized_recommendations: ["Should I go jogging outdoors this morning?"],
        explanation: "Conversational response.",
        sustainable_alternative: "Compare transit.",
        data_limitations: "Open-Meteo.",
        safety_disclaimer: "Guidance only.",
      },
      formatted_text: "Hey! I'm AirAware AI for Kolkata.",
      sources: [],
      decision_output: {
        location: {
          id: "kolkata",
          name: "Kolkata",
          country: "India",
          latitude: 22.57,
          longitude: 88.36,
          timezone_name: "Asia/Kolkata",
        },
        situation_category: "sensitive",
        stagnation_risk: "moderate",
        data_status: "current",
        official_advisory_action: "caution",
        lowest_exposure_window: null,
        recommendations: [],
        trace_steps: [],
        safety_constraints: [],
      },
      model_used: "deterministic-decision-engine",
      used_fallback: true,
      safety_checks_passed: true,
      created_at: "2026-11-29T06:00:00+00:00",
    });

    render(
      <AssistantPage
        location={{
          id: "kolkata",
          name: "Kolkata",
          country: "India",
          latitude: 22.57,
          longitude: 88.36,
          timezone_name: "Asia/Kolkata",
        }}
        language="en"
        onConsumeInitialPrompt={() => {}}
        onAnnounce={() => {}}
      />
    );

    const textarea = screen.getByLabelText(/Ask AirAware AI/i);
    fireEvent.change(textarea, { target: { value: "hey hi" } });
    fireEvent.keyDown(textarea, { key: "Enter", isComposing: false, keyCode: 13 });

    expect(await screen.findByText(/Hey! I'm AirAware AI for Kolkata/i)).toBeInTheDocument();
    expect(screen.queryByText(/1\. Direct Answer/i)).not.toBeInTheDocument();
    spy.mockRestore();
  });
});
