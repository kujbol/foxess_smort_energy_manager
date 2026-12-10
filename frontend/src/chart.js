/**
 * Interactive 24-Hour Mode Timeline, RCE Price & PV Forecast SVG Chart.
 */

import { getCurrentSlotIndex, getModeTheme, isG12wCheapSlot } from "./utils.js";

/**
 * Render the 24-hour SVG chart + 96-slot mode timeline bar.
 * @param {Array<object>} schedule 96-slot schedule array
 * @param {object} options { disableSelling, now }
 * @returns {string} HTML string containing the timeline & SVG chart
 */
export function renderEnergyChart(schedule, options = {}) {
  const slots = Array.isArray(schedule) && schedule.length === 96 ? schedule : [];
  if (slots.length === 0) {
    return `<div class="chart-empty">Waiting for schedule data…</div>`;
  }

  const now = options.now instanceof Date ? options.now : new Date();
  const currentIdx = getCurrentSlotIndex(now);
  const disableSelling = Boolean(options.disableSelling);

  const W = 600;
  const H = 152;
  const PAD_L = 36;
  const PAD_R = 10;
  const PAD_T = 14;
  const PAD_B = 22;
  const plotW = W - PAD_L - PAD_R;
  const plotH = H - PAD_T - PAD_B;
  const slotW = plotW / 96;

  // Price scaling (handles negative prices cleanly)
  const prices = slots.map((s) => Number(s.price_pln_mwh) || 0);
  const minPrice = Math.min(0, ...prices);
  const maxPrice = Math.max(200, ...prices);
  const priceSpan = Math.max(1, maxPrice - minPrice);
  const zeroY = PAD_T + ((maxPrice - 0) / priceSpan) * plotH;

  // PV scaling (expected_pv_kw is kWh per 15m slot -> multiply by 4 for kW power)
  const pvKw = slots.map((s) => (Number(s.expected_pv_kw) || 0) * 4);
  const maxPv = Math.max(2.0, ...pvKw);

  // 1. G12w cheap-zone shading
  const cheapZones = [];
  if (disableSelling) {
    let runStart = null;
    for (let i = 0; i <= 96; i++) {
      const cheap = i < 96 ? isG12wCheapSlot(i, now) : false;
      if (cheap && runStart === null) runStart = i;
      if (!cheap && runStart !== null) {
        const x = PAD_L + runStart * slotW;
        const w = (i - runStart) * slotW;
        cheapZones.push(
          `<rect x="${x.toFixed(2)}" y="${PAD_T}" width="${w.toFixed(2)}" height="${plotH}" fill="rgba(56, 189, 248, 0.08)" />`
        );
        runStart = null;
      }
    }
  }

  // 2. Mode timeline bar (top strip above SVG)
  const modeSegments = [];
  for (let i = 0; i < 96; i++) {
    const s = slots[i];
    const theme = getModeTheme(s.mode);
    const isCurrent = i === currentIdx;
    modeSegments.push(
      `<div class="timeline-slot ${isCurrent ? "is-now" : ""}" style="background:${theme.color};opacity:${s.mode === "Self Use" ? "0.28" : "0.92"}" data-slot="${i}" title="${s.time} · ${s.mode}"></div>`
    );
  }

  // 3. RCE price bars
  const priceBars = slots.map((s, i) => {
    const p = prices[i];
    const x = PAD_L + i * slotW;
    const yVal = PAD_T + ((maxPrice - p) / priceSpan) * plotH;
    const barY = p >= 0 ? yVal : zeroY;
    const barH = Math.max(1, Math.abs(yVal - zeroY));
    const fill =
      p < 0
        ? "rgba(239, 68, 68, 0.72)"
        : s.mode === "Force Discharge"
          ? "rgba(16, 185, 129, 0.55)"
          : s.mode === "Force Charge"
            ? "rgba(59, 130, 246, 0.45)"
            : "rgba(148, 163, 184, 0.28)";
    return `<rect x="${(x + 0.4).toFixed(2)}" y="${barY.toFixed(2)}" width="${Math.max(1, slotW - 0.8).toFixed(2)}" height="${barH.toFixed(2)}" rx="1" fill="${fill}" />`;
  });

  // 4. PV forecast area & stroke path
  const pvPoints = pvKw.map((kw, i) => {
    const x = PAD_L + (i + 0.5) * slotW;
    const y = PAD_T + plotH - (kw / maxPv) * (plotH * 0.9);
    return [x, y];
  });
  const pvLineD = pvPoints
    .map(([x, y], idx) => `${idx === 0 ? "M" : "L"}${x.toFixed(2)},${y.toFixed(2)}`)
    .join(" ");
  const pvAreaD =
    pvPoints.length > 0
      ? `${pvLineD} L${pvPoints[pvPoints.length - 1][0].toFixed(2)},${(PAD_T + plotH).toFixed(2)} L${pvPoints[0][0].toFixed(2)},${(PAD_T + plotH).toFixed(2)} Z`
      : "";

  // 5. X-axis ticks (00, 03, 06, 09, 12, 15, 18, 21, 24)
  const xTicks = [0, 3, 6, 9, 12, 15, 18, 21, 24].map((hr) => {
    const x = PAD_L + (hr / 24) * plotW;
    return `
      <line x1="${x.toFixed(1)}" y1="${PAD_T}" x2="${x.toFixed(1)}" y2="${PAD_T + plotH}" stroke="var(--divider-color, rgba(255,255,255,0.08))" stroke-dasharray="2,3" />
      <text x="${x.toFixed(1)}" y="${H - 5}" text-anchor="middle" class="axis-label">${String(hr).padStart(2, "0")}:00</text>
    `;
  });

  // 6. Y-axis price labels (top & zero)
  const yLabels = `
    <text x="${PAD_L - 4}" y="${PAD_T + 8}" text-anchor="end" class="axis-label">${Math.round(maxPrice)}</text>
    <text x="${PAD_L - 4}" y="${Math.min(PAD_T + plotH, zeroY + 3).toFixed(1)}" text-anchor="end" class="axis-label">0</text>
    <line x1="${PAD_L}" y1="${zeroY.toFixed(1)}" x2="${W - PAD_R}" y2="${zeroY.toFixed(1)}" stroke="var(--divider-color, rgba(255,255,255,0.18))" stroke-width="1" />
  `;

  // 7. Live NOW needle
  const nowX = PAD_L + (currentIdx + 0.5) * slotW;
  const nowNeedle = `
    <line x1="${nowX.toFixed(2)}" y1="${PAD_T - 4}" x2="${nowX.toFixed(2)}" y2="${PAD_T + plotH}" stroke="#f8fafc" stroke-width="1.5" stroke-dasharray="3,2" />
    <circle cx="${nowX.toFixed(2)}" cy="${PAD_T - 4}" r="3.2" fill="#f8fafc" />
  `;

  // 8. Interactive hover targets (one per slot)
  const hitRects = slots.map((s, i) => {
    const x = PAD_L + i * slotW;
    return `<rect class="chart-hit" data-slot="${i}" x="${x.toFixed(2)}" y="${PAD_T}" width="${slotW.toFixed(2)}" height="${plotH}" fill="transparent" />`;
  });

  return `
    <div class="chart-section">
      <div class="timeline-header">
        <span class="section-label">24h Energy Schedule</span>
        <span class="chart-tooltip" id="chart-tooltip">Hover or tap timeline for slot details</span>
      </div>
      <div class="timeline-bar" role="img" aria-label="24-hour mode timeline">
        ${modeSegments.join("")}
      </div>
      <svg class="energy-svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
        <defs>
          <linearGradient id="pvGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#f59e0b" stop-opacity="0.42" />
            <stop offset="100%" stop-color="#f59e0b" stop-opacity="0.02" />
          </linearGradient>
        </defs>
        ${cheapZones.join("")}
        ${xTicks.join("")}
        ${yLabels}
        ${priceBars.join("")}
        <path d="${pvAreaD}" fill="url(#pvGrad)" />
        <path d="${pvLineD}" fill="none" stroke="#f59e0b" stroke-width="2" stroke-linejoin="round" />
        ${nowNeedle}
        ${hitRects.join("")}
      </svg>
      <div class="chart-legend">
        <span class="legend-item"><i style="background:#3b82f6"></i>Force Charge</span>
        <span class="legend-item"><i style="background:#10b981"></i>Force Discharge</span>
        <span class="legend-item"><i style="background:#f59e0b"></i>PV Forecast</span>
        <span class="legend-item"><i style="background:rgba(148,163,184,0.45)"></i>RCE (PLN/MWh)</span>
        ${disableSelling ? `<span class="legend-item"><i style="background:rgba(56,189,248,0.45)"></i>G12w Cheap</span>` : ""}
      </div>
    </div>
  `;
}
