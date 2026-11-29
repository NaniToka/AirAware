import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { AirQualityResponse } from "../types/api";
import { AqiGaugeCard } from "./AqiGaugeCard";

const BASE_AQ: AirQualityResponse = {
  location: {
    id: "delhi",
    name: "New Delhi",
    country: "India",
    latitude: 28.6139,
    longitude: 77.209,
    timezone_name: "Asia/Kolkata",
  },
  aqi: 176,
  aqi_standard: "US EPA AQI (Open-Meteo)",
  aqi_category: "poor",
  category_label: "Unhealthy (151-200)",
  health_advisory_summary: "Shift vigorous outdoor exercise indoors.",
  dominant_pollutant: "PM2_5",
  pollutants: [],
  source: "Open-Meteo Air Quality API",
  source_reference: "https://open-meteo.com",
  observation_timestamp: "2026-11-29T06:00:00+00:00",
  retrieval_timestamp: "2026-11-29T06:05:00+00:00",
  status: "current",
  is_synthetic_aqi: false,
  data_notice: null,
  nearby_stations: [],
};

describe("AqiGaugeCard", () => {
  it("displays live AQI score, category label, and advisory", () => {
    render(<AqiGaugeCard data={BASE_AQ} loading={false} />);
    expect(screen.getByText("176")).toBeInTheDocument();
    expect(screen.getByText("Unhealthy (151-200)")).toBeInTheDocument();
    expect(screen.getByText(/Shift vigorous outdoor exercise indoors/i)).toBeInTheDocument();
  });

  it("displays dash and data notice when AQI is unavailable", () => {
    render(
      <AqiGaugeCard
        data={{
          ...BASE_AQ,
          aqi: null,
          aqi_category: "unknown",
          category_label: "Unavailable",
          status: "stale",
          data_notice: "Showing cached stale warning.",
        }}
        loading={false}
      />
    );
    expect(screen.getByText("—")).toBeInTheDocument();
    expect(screen.getByText("Showing cached stale warning.")).toBeInTheDocument();
    expect(screen.getByText("Stale")).toBeInTheDocument();
  });
});
