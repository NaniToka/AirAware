import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import type { PollutantReading } from "../types/api";
import { PollutantGrid } from "./PollutantGrid";

describe("PollutantGrid", () => {
  it("renders valid readings and handles null pollutant concentrations cleanly", () => {
    const pollutants: PollutantReading[] = [
      {
        code: "pm2_5",
        label: "PM2.5 (Fine Particulate Matter)",
        value: 84.2,
        unit: "µg/m³",
        who_24h_guideline: 15.0,
        exceeds_who_guideline: true,
        source: "Open-Meteo",
        observation_timestamp: "2026-11-29T06:00:00+00:00",
        status: "current",
      },
      {
        code: "so2",
        label: "SO₂ (Sulfur Dioxide)",
        value: null,
        unit: "µg/m³",
        who_24h_guideline: 40.0,
        exceeds_who_guideline: null,
        source: "Open-Meteo",
        observation_timestamp: null,
        status: "unavailable",
      },
    ];

    render(<PollutantGrid pollutants={pollutants} />);
    expect(screen.getByText("84.2 µg/m³")).toBeInTheDocument();
    expect(screen.getByText("Above WHO")).toBeInTheDocument();
    expect(screen.getByText("—")).toBeInTheDocument();
    expect(screen.getByText("Unavailable")).toBeInTheDocument();
  });
});
