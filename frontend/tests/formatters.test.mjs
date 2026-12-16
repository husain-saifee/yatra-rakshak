import test from "node:test";
import assert from "node:assert/strict";
import {
  normalizeAlertType,
  getScoreTone,
  validateDateRange,
  formatLocationCoords,
} from "../src/utils/formatters.js";

test("normalizeAlertType maps backend codes to readable labels", () => {
  assert.equal(normalizeAlertType("PANIC_SIGNAL"), "Panic Signal");
  assert.equal(normalizeAlertType("ZONE_BREACH"), "Zone Breach");
  assert.equal(normalizeAlertType("PROLONGED_INACTIVITY"), "Prolonged Inactivity");
  assert.equal(normalizeAlertType("LOCATION_DROPOUT"), "Location Dropout");
  assert.equal(normalizeAlertType("Panic Signal"), "Panic Signal");
});

test("getScoreTone maps numeric scores to semantic tones", () => {
  assert.equal(getScoreTone(95), "safe");
  assert.equal(getScoreTone(75), "caution");
  assert.equal(getScoreTone(40), "critical");
});

test("validateDateRange rejects end dates before start dates", () => {
  assert.equal(validateDateRange("2026-12-16", "2026-12-20"), true);
  assert.equal(validateDateRange("2026-12-20", "2026-12-16"), false);
  assert.equal(validateDateRange("", "2026-12-16"), false);
});

test("formatLocationCoords formats coordinates reliably", () => {
  assert.equal(formatLocationCoords({ lat: 25.578812, lng: 91.893345 }), "25.5788, 91.8933");
  assert.equal(formatLocationCoords({ latitude: 26.55, longitude: 93.39 }), "26.5500, 93.3900");
  assert.equal(formatLocationCoords(null), "Unavailable");
});
