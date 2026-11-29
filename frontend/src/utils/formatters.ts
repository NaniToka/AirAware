export function formatTimestamp(isoString: string | null | undefined, timezoneName?: string): string {
  if (!isoString) return "Timestamp unavailable";
  try {
    const date = new Date(isoString);
    if (Number.isNaN(date.getTime())) return isoString;
    const options: Intl.DateTimeFormatOptions = {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    };
    if (timezoneName && timezoneName !== "auto") {
      try {
        return new Intl.DateTimeFormat(undefined, { ...options, timeZone: timezoneName }).format(date);
      } catch {
        // Ignore unsupported IANA timezone string and fall back to browser timezone
      }
    }
    return new Intl.DateTimeFormat(undefined, options).format(date);
  } catch {
    return isoString;
  }
}

export function formatPollutantValue(value: number | null | undefined, unit: string): string {
  if (value === null || value === undefined || Number.isNaN(value)) {
    return "—";
  }
  return `${value.toFixed(1)} ${unit}`;
}
