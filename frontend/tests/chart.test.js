import { describe, it } from "node:test";
import assert from "node:assert/strict";

import { renderEnergyChart } from "../src/chart.js";

function makeSchedule(overrides = {}) {
  return Array.from({ length: 96 }, (_, i) => {
    const h = String(Math.floor(i / 4)).padStart(2, "0");
    const m = String((i % 4) * 15).padStart(2, "0");
    return {
      time: `${h}:${m}`,
      price_pln_mwh: i === 52 ? -45.0 : 350.0,
      expected_pv_kw: i >= 36 && i < 64 ? 1.2 : 0.0,
      mode: i >= 12 && i < 24 ? "Force Charge" : i >= 72 && i < 76 ? "Force Discharge" : "Self Use",
      min_soc: 10,
      export_limit_w: 0,
      import_limit_w: 25000,
      force_charge_kw: 8.0,
      ...overrides,
    };
  });
}

describe("renderEnergyChart", () => {
  it("renders empty state when schedule is missing or incomplete", () => {
    const html = renderEnergyChart([]);
    assert.match(html, /Waiting for schedule data/);
  });

  it("renders 96 timeline slots, SVG PV path, negative red bar, and G12w shading", () => {
    const schedule = makeSchedule();
    const html = renderEnergyChart(schedule, {
      disableSelling: true,
      now: new Date(2026, 0, 15, 13, 15),
    });

    assert.match(html, /<svg class="energy-svg"/);
    assert.match(html, /G12w Cheap/);
    assert.match(html, /rgba\(239, 68, 68, 0\.72\)/); // negative RCE price bar
    assert.match(html, /rgba\(56, 189, 248, 0\.08\)/); // G12w cheap zone shading
    assert.match(html, /data-slot="95"/);
    assert.match(html, /is-now/);
  });

  it("omits G12w cheap shading legend in Market Arbitrage mode", () => {
    const schedule = makeSchedule();
    const html = renderEnergyChart(schedule, {
      disableSelling: false,
      now: new Date(2026, 5, 15, 10, 0),
    });

    assert.doesNotMatch(html, /G12w Cheap/);
    assert.match(html, /Force Discharge/);
  });
});
