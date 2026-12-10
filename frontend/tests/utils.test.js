import { describe, it } from "node:test";
import assert from "node:assert/strict";

import {
  escapeHtml,
  formatNumber,
  formatWatts,
  getBatteryColor,
  getCurrentSlotIndex,
  getModeTheme,
  isG12wCheapSlot,
  readNumericState,
} from "../src/utils.js";

describe("utils", () => {
  it("returns mode themes with Self Use fallback", () => {
    assert.equal(getModeTheme("Force Charge").color, "#3b82f6");
    assert.equal(getModeTheme("Force Discharge").color, "#10b981");
    assert.equal(getModeTheme("Unknown Mode").color, "#94a3b8");
  });

  it("computes current 15-minute slot index accurately", () => {
    assert.equal(getCurrentSlotIndex(new Date(2026, 0, 15, 0, 0)), 0);
    assert.equal(getCurrentSlotIndex(new Date(2026, 0, 15, 13, 30)), 54);
    assert.equal(getCurrentSlotIndex(new Date(2026, 0, 15, 23, 59)), 95);
  });

  it("identifies G12w cheap slots on weekdays and weekends", () => {
    const thursday = new Date(2026, 0, 15, 12, 0); // Jan 15, 2026 is Thursday
    assert.equal(isG12wCheapSlot(4 * 4, thursday), true); // 04:00 cheap
    assert.equal(isG12wCheapSlot(9 * 4, thursday), false); // 09:00 peak
    assert.equal(isG12wCheapSlot(13 * 4, thursday), true); // 13:00 cheap
    assert.equal(isG12wCheapSlot(14 * 4 + 3, thursday), true); // 14:45 cheap
    assert.equal(isG12wCheapSlot(18 * 4, thursday), false); // 18:00 peak
    assert.equal(isG12wCheapSlot(22 * 4, thursday), true); // 22:00 cheap

    const saturday = new Date(2026, 0, 17, 12, 0); // Jan 17, 2026 is Saturday
    assert.equal(isG12wCheapSlot(9 * 4, saturday), true);
    assert.equal(isG12wCheapSlot(18 * 4, saturday), true);
  });

  it("maps battery SoC to green, amber, and red thresholds", () => {
    assert.equal(getBatteryColor(85), "#10b981");
    assert.equal(getBatteryColor(40), "#f59e0b");
    assert.equal(getBatteryColor(12), "#ef4444");
    assert.equal(getBatteryColor(null), "#94a3b8");
  });

  it("formats watts and numbers cleanly", () => {
    assert.equal(formatWatts(0), "0 W");
    assert.equal(formatWatts(9000), "9 kW");
    assert.equal(formatWatts(25500), "25.5 kW");
    assert.equal(formatWatts(750), "750 W");
    assert.equal(formatWatts(null), "—");

    assert.equal(formatNumber(12.345, 1), "12.3");
    assert.equal(formatNumber("unavailable"), "—");
    assert.equal(formatNumber(undefined, 2, "N/A"), "N/A");
  });

  it("escapes HTML special characters", () => {
    assert.equal(escapeHtml(`<script>"a&b"</script>`), "&lt;script&gt;&quot;a&amp;b&quot;&lt;/script&gt;");
  });

  it("reads numeric HA entity states safely", () => {
    const hass = {
      states: {
        "sensor.soc": { state: "72.5" },
        "sensor.bad": { state: "unavailable" },
      },
    };
    assert.equal(readNumericState(hass, "sensor.soc"), 72.5);
    assert.equal(readNumericState(hass, "sensor.bad", 10), 10);
    assert.equal(readNumericState(hass, "sensor.missing", null), null);
  });
});
