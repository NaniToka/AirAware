import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { CityComparisonItem } from "../types/api";
import { WatchlistTable } from "./WatchlistTable";

describe("WatchlistTable", () => {
  it("renders city rows with semantic headers and invokes onSelectLocation", async () => {
    const user = userEvent.setup();
    const onSelect = vi.fn();
    const items: CityComparisonItem[] = [
      {
        location: {
          id: "mumbai",
          name: "Mumbai",
          country: "India",
          latitude: 19.076,
          longitude: 72.8777,
          timezone_name: "Asia/Kolkata",
        },
        aqi: 94,
        aqi_standard: "US EPA AQI",
        aqi_category: "moderate",
        category_label: "Moderate",
        pm25: 32.1,
        pm10: 54.0,
        temperature_c: 28.0,
        wind_speed_kmh: 14.5,
        status: "current",
        observation_timestamp: "2026-11-29T06:00:00+00:00",
      },
    ];

    render(
      <WatchlistTable
        items={items}
        activeLocationId="delhi"
        onSelectLocation={onSelect}
      />
    );

    expect(screen.getByRole("columnheader", { name: "US AQI" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Mumbai/i }));
    expect(onSelect).toHaveBeenCalledTimes(1);
    expect(onSelect.mock.calls[0][0].id).toBe("mumbai");
  });
});
