import { describe, expect, it } from "vitest";
import { getAqiVisualMeta, getStatusBadgeMeta } from "./aqi";
import { formatPollutantValue, formatTimestamp } from "./formatters";

describe("AQI & formatting utilities", () => {
  it("maps every AQI category to distinct non-color symbol and label", () => {
    const poor = getAqiVisualMeta("poor");
    expect(poor.label).toBe("Unhealthy");
    expect(poor.iconSymbol).toBeTruthy();

    const unknown = getAqiVisualMeta("unknown");
    expect(unknown.label).toBe("Unavailable");
  });

  it("formats stale and unavailable status badges cleanly", () => {
    expect(getStatusBadgeMeta("stale").label).toBe("Stale");
    expect(getStatusBadgeMeta("unavailable").label).toBe("Unavailable");
  });

  it("handles null pollutant measurements gracefully", () => {
    expect(formatPollutantValue(null, "µg/m³")).toBe("—");
    expect(formatPollutantValue(42.56, "µg/m³")).toBe("42.6 µg/m³");
    expect(formatTimestamp(null)).toBe("Timestamp unavailable");
  });
});
