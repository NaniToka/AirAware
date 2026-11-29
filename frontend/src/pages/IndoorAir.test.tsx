import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { api } from "../services/api";
import { IndoorAirPage } from "../pages/IndoorAir";

describe("IndoorAirPage", () => {
  it("always shows explicit non-sensor limitation notice alongside household guidance", async () => {
    vi.spyOn(api, "getIndoorGuidance").mockResolvedValue({
      location: {
        id: "delhi",
        name: "New Delhi",
        country: "India",
        latitude: 28.61,
        longitude: 77.21,
        timezone_name: "Asia/Kolkata",
      },
      outdoor_aqi: 210,
      outdoor_pm25: 135,
      outdoor_category: "very_poor",
      data_status: "current",
      ventilation_verdict: "Keep windows closed during smog peaks.",
      recommended_ventilation_window: "2:00 PM",
      sensor_limitation_notice:
        "Important limitation: AirAware AI does not have live indoor air-quality sensor readings for your home.",
      guidance_items: [
        {
          topic: "ventilation",
          title: "Window Timing",
          recommendation: "Keep windows closed during peaks.",
          timing_advice: "Brief 10 min midday opening.",
          reason: "Outdoor PM2.5 is 135 µg/m³.",
          low_cost_hack: "Seal door drafts with weatherstripping.",
          priority: "high",
        },
      ],
      ai_summary: null,
      used_fallback: true,
    });

    render(
      <IndoorAirPage
        location={{
          id: "delhi",
          name: "New Delhi",
          country: "India",
          latitude: 28.61,
          longitude: 77.21,
          timezone_name: "Asia/Kolkata",
        }}
        preferences={{
          preferred_language: "en",
          preferred_location: {
            id: "delhi",
            name: "New Delhi",
            country: "India",
            latitude: 28.61,
            longitude: 77.21,
            timezone_name: "Asia/Kolkata",
          },
          persona: "family",
          commute_mode: "public_bus",
          commute_duration_minutes: 30,
          work_schedule: { start_hour: 9, end_hour: 17, days: "mon-fri" },
          activity_preferences: {
            outdoor_frequency: "daily",
            preferred_window: "morning",
            intensity: "moderate",
            household_size: 3,
          },
          indoor_resources: {
            has_air_purifier: false,
            has_kitchen_exhaust: true,
            housing_type: "apartment",
            can_control_windows: true,
            cooking_smoke_level: "moderate",
            uses_incense_or_candles: false,
          },
          accessibility_preferences: {
            simple_language: true,
            high_contrast_charts: false,
          },
        }}
        language="en"
        onAnnounce={() => {}}
      />
    );

    expect(
      await screen.findByText(/does not have live indoor air-quality sensor readings/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/Keep windows closed during smog peaks/i)).toBeInTheDocument();
  });
});
