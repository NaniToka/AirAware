import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { WeatherCard } from "./WeatherCard";

describe("WeatherCard", () => {
  it("renders stagnation risk badge and winter inversion explanation", () => {
    render(
      <WeatherCard
        weather={{
          location: {
            id: "delhi",
            name: "New Delhi",
            country: "India",
            latitude: 28.61,
            longitude: 77.21,
            timezone_name: "Asia/Kolkata",
          },
          temperature_c: 11.5,
          apparent_temperature_c: 10.0,
          humidity_percent: 82,
          wind_speed_kmh: 4.1,
          wind_direction_deg: 270,
          surface_pressure_hpa: 1019,
          precipitation_mm: 0,
          weather_condition: "Fog / Haze",
          stagnation_risk: "high",
          stagnation_explanation: "Calm winds trap winter smog near street level.",
          source: "Open-Meteo",
          source_reference: "https://open-meteo.com",
          observation_timestamp: "2026-11-29T06:00:00+00:00",
          retrieval_timestamp: "2026-11-29T06:05:00+00:00",
          status: "current",
        }}
      />
    );

    expect(screen.getByText("Stagnation: HIGH")).toBeInTheDocument();
    expect(screen.getByText("11.5 °C")).toBeInTheDocument();
    expect(screen.getByText(/Calm winds trap winter smog/i)).toBeInTheDocument();
  });
});
