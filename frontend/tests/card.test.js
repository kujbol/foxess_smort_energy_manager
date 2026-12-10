import { describe, it } from "node:test";
import assert from "node:assert/strict";

import { renderScheduleTable } from "../src/schedule-table.js";
import { renderControlsPanel } from "../src/controls-panel.js";

describe("renderScheduleTable", () => {
  const compressed = [
    {
      time: "03:00 - 06:00",
      mode: "Force Charge",
      export_limit_w: 0,
      min_soc: 10,
      price_pln_mwh: "210 to 250",
      expected_pv_kw: 0.0,
      force_charge_kw: 8.0,
    },
    {
      time: "13:00 - 15:00",
      mode: "Force Charge",
      export_limit_w: 0,
      min_soc: 10,
      price_pln_mwh: "-12.5 to 40",
      expected_pv_kw: 4.5,
      force_charge_kw: 10.0,
    },
  ];

  const full = [
    {
      time: "03:00",
      mode: "Force Charge",
      export_limit_w: 0,
      min_soc: 10,
      price_pln_mwh: 210.0,
      expected_pv_kw: 0.0,
      force_charge_kw: 8.0,
    },
  ];

  it("shows empty message when compressed schedule is empty", () => {
    assert.match(renderScheduleTable([], []), /No schedule blocks available/);
  });

  it("renders compressed blocks with charge kW badges and negative price highlight", () => {
    const html = renderScheduleTable(compressed, full, false);
    assert.match(html, /03:00 - 06:00/);
    assert.match(html, /Force Charge · 8 kW/);
    assert.match(html, /Force Charge · 10 kW/);
    assert.match(html, /is-neg/);
    assert.match(html, /Show 96-slot granular schedule/);
    assert.doesNotMatch(html, /granular-wrap/);
  });

  it("expands 96-slot granular drawer when showFull is true", () => {
    const html = renderScheduleTable(compressed, full, true);
    assert.match(html, /Hide 96-slot granular schedule/);
    assert.match(html, /granular-wrap/);
    assert.match(html, /03:00/);
  });
});

describe("renderControlsPanel", () => {
  it("returns empty string when closed", () => {
    assert.equal(renderControlsPanel({}, false), "");
  });

  it("renders sliders with companion entity values when open", () => {
    const html = renderControlsPanel(
      {
        morningChargeNumber: { state: "8.0" },
        afternoonChargeNumber: { state: "10.0" },
        importLimitNumber: { state: "25000" },
        exportLimitNumber: { state: "9000" },
      },
      true
    );
    assert.match(html, /8\.0 kW/);
    assert.match(html, /10\.0 kW/);
    assert.match(html, /25\.0 kW/);
    assert.match(html, /9\.0 kW/);
    assert.match(html, /id="btn-refresh"/);
  });
});
