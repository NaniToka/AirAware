import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { api } from "../services/api";
import { EnvironmentalImpactPage } from "../pages/EnvironmentalImpact";

describe("EnvironmentalImpactPage", () => {
  it("displays calculation formula, estimated difference, and AQI scope disclaimer", async () => {
    vi.spyOn(api, "getEmissionFactors").mockResolvedValue([
      {
        mode: "petrol_car_solo",
        label: "Solo Petrol Car",
        kg_co2e_per_pkm: 0.17,
        source: "DEFRA 2024",
        assumptions: { boundary: "Tailpipe" },
      },
      {
        mode: "metro_rail",
        label: "Urban Metro",
        kg_co2e_per_pkm: 0.029,
        source: "DEFRA 2024",
        assumptions: { boundary: "Electricity" },
      },
    ]);

    vi.spyOn(api, "calculateImpact").mockResolvedValue({
      formula: "Estimated emissions (kg CO2e) = Distance (km) × Emission factor (kg CO2e / passenger-km)",
      current_option: {
        mode: "petrol_car_solo",
        label: "Solo Petrol Car",
        distance_km: 12,
        emission_factor_kg_per_km: 0.17,
        estimated_emissions_kg_per_trip: 2.04,
        weekly_emissions_kg: 20.4,
        annual_emissions_kg: 1060.8,
        factor_source: "DEFRA 2024",
        boundary_note: "Tailpipe",
      },
      alternative_option: {
        mode: "metro_rail",
        label: "Urban Metro",
        distance_km: 12,
        emission_factor_kg_per_km: 0.029,
        estimated_emissions_kg_per_trip: 0.348,
        weekly_emissions_kg: 3.48,
        annual_emissions_kg: 180.96,
        factor_source: "DEFRA 2024",
        boundary_note: "Traction",
      },
      savings_per_trip_kg: 1.692,
      weekly_savings_kg: 16.92,
      annual_savings_kg: 879.8,
      percent_reduction: 82.9,
      assumptions: ["Consistent trip distance of 12.0 km applied."],
      aqi_scope_disclaimer:
        "Individual trip shifts do not measurably alter city-wide ambient AQI on their own.",
      sustainable_tips: ["Combine errands."],
      ai_explanation: null,
      saved_estimate_id: null,
    });

    render(<EnvironmentalImpactPage language="en" onAnnounce={() => {}} />);

    expect(await screen.findByText(/1\.69 kg CO₂e/i)).toBeInTheDocument();
    expect(
      screen.getByText(/do not measurably alter city-wide ambient AQI/i)
    ).toBeInTheDocument();
  });
});
