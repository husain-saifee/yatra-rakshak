const ALERT_TYPE_LABELS = {
  PANIC_SIGNAL: "Panic Signal",
  "Panic Button": "Panic Signal",
  "Panic Signal": "Panic Signal",
  ZONE_BREACH: "Zone Breach",
  "Zone Breach": "Zone Breach",
  PROLONGED_INACTIVITY: "Prolonged Inactivity",
  "Prolonged Inactivity": "Prolonged Inactivity",
  LOCATION_DROPOUT: "Location Dropout",
  SAFETY_SCORE_DROP: "Safety Score Drop",
  "Missing Person": "Missing Person",
};

export function normalizeAlertType(rawType) {
  if (!rawType) return "Safety Alert";
  return ALERT_TYPE_LABELS[rawType] || rawType;
}

export function getScoreTone(score) {
  if (score > 75) return "safe";
  if (score > 50) return "caution";
  return "critical";
}

export function validateDateRange(startDate, endDate) {
  if (!startDate || !endDate) return false;
  return new Date(endDate) >= new Date(startDate);
}

export function formatLocationCoords(loc) {
  if (!loc) return "Unavailable";
  const lat = loc.lat ?? loc.latitude;
  const lng = loc.lng ?? loc.longitude;
  if (typeof lat !== "number" || typeof lng !== "number") return "Unavailable";
  return `${lat.toFixed(4)}, ${lng.toFixed(4)}`;
}

export function formatShortDate(isoValue) {
  if (!isoValue) return "N/A";
  const parsed = new Date(isoValue);
  if (Number.isNaN(parsed.getTime())) return String(isoValue);
  return parsed.toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

export function formatDateTime(isoValue) {
  if (!isoValue) return "Just now";
  const parsed = new Date(isoValue);
  if (Number.isNaN(parsed.getTime())) return String(isoValue);
  return parsed.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
