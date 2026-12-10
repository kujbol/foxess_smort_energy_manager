/**
 * Clean Compressed Schedule Table & Expandable 96-Slot Drawer.
 */

import { escapeHtml, formatWatts, getModeTheme } from "./utils.js";

function renderModeBadge(mode, chargeKw) {
  const theme = getModeTheme(mode);
  const rateSuffix = mode === "Force Charge" && chargeKw ? ` · ${Number(chargeKw).toFixed(0)} kW` : "";
  return `
    <span class="mode-pill" style="color:${theme.color};background:${theme.bg};border-color:${theme.border}">
      ${escapeHtml(mode)}${rateSuffix}
    </span>
  `;
}

export function renderScheduleTable(compressedSchedule, fullSchedule, showFull = false) {
  const blocks = Array.isArray(compressedSchedule) ? compressedSchedule : [];
  if (blocks.length === 0) {
    return `<div class="empty-schedule">No schedule blocks available yet.</div>`;
  }

  const rowsHtml = blocks
    .map((b) => {
      const exportZero = Number(b.export_limit_w) === 0;
      const negPrice = String(b.price_pln_mwh ?? "").includes("-");
      return `
        <tr>
          <td class="col-time">${escapeHtml(b.time)}</td>
          <td class="col-mode">${renderModeBadge(b.mode, b.force_charge_kw)}</td>
          <td class="col-export ${exportZero ? "is-blocked" : ""}">${formatWatts(b.export_limit_w)}</td>
          <td class="col-soc">${b.min_soc}%</td>
          <td class="col-price ${negPrice ? "is-neg" : ""}">${escapeHtml(b.price_pln_mwh)}</td>
          <td class="col-pv">${Number(b.expected_pv_kw || 0).toFixed(2)} kWh</td>
        </tr>
      `;
    })
    .join("");

  let granularHtml = "";
  if (showFull && Array.isArray(fullSchedule) && fullSchedule.length > 0) {
    const fullRows = fullSchedule
      .map((s) => {
        const exportZero = Number(s.export_limit_w) === 0;
        const negPrice = Number(s.price_pln_mwh) < 0;
        return `
          <tr>
            <td class="col-time">${escapeHtml(s.time)}</td>
            <td class="col-mode">${renderModeBadge(s.mode, s.force_charge_kw)}</td>
            <td class="col-export ${exportZero ? "is-blocked" : ""}">${formatWatts(s.export_limit_w)}</td>
            <td class="col-soc">${s.min_soc}%</td>
            <td class="col-price ${negPrice ? "is-neg" : ""}">${Number(s.price_pln_mwh || 0).toFixed(1)}</td>
            <td class="col-pv">${Number(s.expected_pv_kw || 0).toFixed(2)}</td>
          </tr>
        `;
      })
      .join("");

    granularHtml = `
      <div class="granular-wrap">
        <table class="schedule-table compact-rows">
          <thead>
            <tr>
              <th>Time</th>
              <th>Mode</th>
              <th>Export</th>
              <th>Min</th>
              <th class="num">PLN</th>
              <th class="num">PV</th>
            </tr>
          </thead>
          <tbody>${fullRows}</tbody>
        </table>
      </div>
    `;
  }

  return `
    <div class="table-section">
      <div class="table-scroll">
        <table class="schedule-table">
          <thead>
            <tr>
              <th>Window</th>
              <th>Mode</th>
              <th>Export</th>
              <th>Min SoC</th>
              <th class="num">RCE (PLN)</th>
              <th class="num">PV</th>
            </tr>
          </thead>
          <tbody>${rowsHtml}</tbody>
        </table>
      </div>
      <button type="button" class="toggle-granular-btn" id="toggle-granular">
        ${showFull ? "Hide 96-slot granular schedule ▲" : "Show 96-slot granular schedule ▼"}
      </button>
      ${granularHtml}
    </div>
  `;
}
