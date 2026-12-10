// frontend/src/constants.js
var CARD_VERSION = "0.1.6";
var MODE_THEMES = {
  "Force Charge": {
    color: "#3b82f6",
    bg: "rgba(59, 130, 246, 0.16)",
    border: "rgba(59, 130, 246, 0.45)",
    glow: "0 0 18px rgba(59, 130, 246, 0.35)",
    shortLabel: "Charging"
  },
  "Force Discharge": {
    color: "#10b981",
    bg: "rgba(16, 185, 129, 0.16)",
    border: "rgba(16, 185, 129, 0.45)",
    glow: "0 0 18px rgba(16, 185, 129, 0.35)",
    shortLabel: "Exporting"
  },
  "Self Use": {
    color: "#94a3b8",
    bg: "rgba(148, 163, 184, 0.12)",
    border: "rgba(148, 163, 184, 0.3)",
    glow: "none",
    shortLabel: "Self Use"
  }
};
var ICONS = {
  bolt: `<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor"><path d="M11 21h-1l1-7H7.5c-.88 0-.33-.75-.31-.78C8.48 10.94 10.42 7.54 13.01 3h1l-1 7h3.51c.4 0 .62.19.4.66C12.97 17.55 11 21 11 21z"/></svg>`,
  battery: `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M16 4h-2V2h-4v2H8C6.9 4 6 4.9 6 6v14c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 16H8V6h8v14z"/></svg>`,
  solar: `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M6.76 4.84l-1.8-1.79-1.41 1.41 1.79 1.79 1.42-1.41zM4 10.5H1v2h3v-2zm9-9.95h-2V3.5h2V.55zm7.45 3.91l-1.41-1.41-1.79 1.79 1.41 1.41 1.79-1.79zm-3.21 13.7l1.79 1.8 1.41-1.41-1.8-1.79-1.4 1.4zM20 10.5v2h3v-2h-3zm-8-5c-3.31 0-6 2.69-6 6s2.69 6 6 6 6-2.69 6-6-2.69-6-6-6zm-1 16.95h2V19.5h-2v2.95zm-7.45-3.91l1.41 1.41 1.79-1.8-1.41-1.41-1.79 1.8z"/></svg>`,
  home: `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z"/></svg>`,
  grid: `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M8.5 14.5L4 19l1.5 1.5L9 17h6l3.5 3.5L20 19l-4.5-4.5V11h3V9h-3V6h2V4H6v2h2v3H5v2h3v3.5z"/></svg>`,
  price: `<svg viewBox="0 0 24 24" width="18" height="18" fill="currentColor"><path d="M11.8 10.9c-2.27-.59-3-1.2-3-2.15 0-1.09 1.01-1.85 2.7-1.85 1.78 0 2.44.85 2.5 2.1h2.21c-.07-1.72-1.12-3.3-3.21-3.81V3h-3v2.16c-1.94.42-3.5 1.68-3.5 3.61 0 2.31 1.91 3.46 4.7 4.13 2.5.6 3 1.48 3 2.41 0 .69-.49 1.79-2.7 1.79-2.06 0-2.87-.92-2.98-2.1h-2.2c.12 2.19 1.76 3.42 3.68 3.83V21h3v-2.15c1.95-.37 3.5-1.5 3.5-3.55 0-2.84-2.43-3.81-4.7-4.4z"/></svg>`,
  sliders: `<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M3 17v2h6v-2H3zM3 5v2h10V5H3zm10 16v-2h8v-2h-8v-2h-2v6h2zM7 9v2H3v2h4v2h2V9H7zm14 4v-2H11v2h10zm-6-4h2V7h4V5h-4V3h-2v6z"/></svg>`,
  refresh: `<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M17.65 6.35A7.958 7.958 0 0012 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08A5.99 5.99 0 0112 18c-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/></svg>`,
  chevron: `<svg viewBox="0 0 24 24" width="16" height="16" fill="currentColor"><path d="M7.41 8.59L12 13.17l4.59-4.58L18 10l-6 6-6-6 1.41-1.41z"/></svg>`
};

// frontend/src/styles.js
var CARD_STYLES = `
  :host {
    display: block;
    font-family: var(--primary-font-family, system-ui, -apple-system, sans-serif);
    color: var(--primary-text-color, #e2e8f0);
  }

  ha-card {
    overflow: hidden;
    border-radius: var(--ha-card-border-radius, 14px);
    background: var(--ha-card-background, var(--card-background-color, #1e293b));
    border: 1px solid var(--ha-card-border-color, rgba(255, 255, 255, 0.08));
    padding: 16px;
    box-sizing: border-box;
  }

  /* ---- Header ---- */
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 14px;
  }

  .header-left {
    display: flex;
    align-items: center;
    gap: 12px;
    min-width: 0;
  }

  .icon-badge {
    width: 42px;
    height: 42px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    border: 1px solid transparent;
    transition: all 0.25s ease;
  }

  .title-block {
    min-width: 0;
  }

  .card-title {
    font-size: 16px;
    font-weight: 700;
    line-height: 1.25;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .card-subtitle {
    font-size: 12px;
    color: var(--secondary-text-color, #94a3b8);
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 2px;
    flex-wrap: wrap;
  }

  .status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    display: inline-block;
  }

  .header-actions {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
  }

  .pill-toggle {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 10px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.14));
    background: var(--secondary-background-color, rgba(255, 255, 255, 0.04));
    color: var(--secondary-text-color, #94a3b8);
    transition: all 0.2s ease;
  }

  .pill-toggle:hover {
    border-color: rgba(255, 255, 255, 0.3);
    color: var(--primary-text-color, #f8fafc);
  }

  .pill-toggle.is-on {
    background: rgba(59, 130, 246, 0.18);
    border-color: rgba(59, 130, 246, 0.5);
    color: #60a5fa;
  }

  .pill-toggle.is-g12w.is-on {
    background: rgba(245, 158, 11, 0.18);
    border-color: rgba(245, 158, 11, 0.5);
    color: #fbbf24;
  }

  .pill-toggle.is-paused {
    background: rgba(239, 68, 68, 0.16);
    border-color: rgba(239, 68, 68, 0.45);
    color: #f87171;
  }

  .icon-btn {
    width: 30px;
    height: 30px;
    border-radius: 8px;
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.12));
    background: var(--secondary-background-color, rgba(255, 255, 255, 0.04));
    color: var(--secondary-text-color, #94a3b8);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .icon-btn:hover,
  .icon-btn.active {
    color: var(--primary-text-color, #f8fafc);
    border-color: var(--primary-color, #3b82f6);
    background: rgba(59, 130, 246, 0.15);
  }

  /* ---- Live Energy Strip ---- */
  .energy-strip {
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 14px;
  }

  @media (max-width: 680px) {
    .energy-strip {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }
  }

  @media (max-width: 420px) {
    .energy-strip {
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }
  }

  .metric-tile {
    background: var(--secondary-background-color, rgba(255, 255, 255, 0.04));
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.07));
    border-radius: 10px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    gap: 3px;
  }

  .metric-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    color: var(--secondary-text-color, #94a3b8);
  }

  .metric-val {
    font-size: 16px;
    font-weight: 700;
    line-height: 1.2;
  }

  .metric-sub {
    font-size: 10px;
    color: var(--secondary-text-color, #94a3b8);
  }

  .soc-bar-track {
    height: 4px;
    border-radius: 99px;
    background: rgba(255, 255, 255, 0.1);
    overflow: hidden;
    margin-top: 3px;
  }

  .soc-bar-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.4s ease;
  }

  /* ---- 24h Chart & Timeline ---- */
  .chart-section {
    background: var(--secondary-background-color, rgba(255, 255, 255, 0.03));
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.07));
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 14px;
  }

  .timeline-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 6px;
    flex-wrap: wrap;
  }

  .section-label {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--secondary-text-color, #94a3b8);
  }

  .chart-tooltip {
    font-size: 11px;
    font-weight: 500;
    color: var(--primary-text-color, #e2e8f0);
    opacity: 0.85;
  }

  .timeline-bar {
    display: grid;
    grid-template-columns: repeat(96, 1fr);
    gap: 1px;
    height: 10px;
    border-radius: 5px;
    overflow: hidden;
    margin-bottom: 6px;
    background: rgba(255, 255, 255, 0.05);
  }

  .timeline-slot {
    height: 100%;
    cursor: pointer;
    transition: opacity 0.15s ease;
  }

  .timeline-slot.is-now {
    outline: 1.5px solid #ffffff;
    opacity: 1 !important;
  }

  .energy-svg {
    width: 100%;
    height: 148px;
    display: block;
    overflow: visible;
  }

  .axis-label {
    font-size: 9px;
    fill: var(--secondary-text-color, #94a3b8);
  }

  .chart-hit {
    cursor: crosshair;
  }

  .chart-legend {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 6px;
    font-size: 10px;
    color: var(--secondary-text-color, #94a3b8);
  }

  .legend-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }

  .legend-item i {
    width: 8px;
    height: 8px;
    border-radius: 2px;
    display: inline-block;
  }

  .chart-empty,
  .empty-schedule {
    padding: 16px;
    text-align: center;
    font-size: 12px;
    color: var(--secondary-text-color, #94a3b8);
  }

  /* ---- Controls Drawer ---- */
  .controls-drawer {
    background: var(--secondary-background-color, rgba(255, 255, 255, 0.04));
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.09));
    border-radius: 12px;
    padding: 12px;
    margin-bottom: 14px;
  }

  .controls-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 12px;
  }

  @media (max-width: 520px) {
    .controls-grid {
      grid-template-columns: 1fr;
    }
  }

  .control-item {
    display: flex;
    flex-direction: column;
    gap: 4px;
  }

  .control-label {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: var(--secondary-text-color, #94a3b8);
  }

  .control-label strong {
    color: var(--primary-text-color, #f8fafc);
  }

  .controls-drawer input[type="range"] {
    width: 100%;
    accent-color: #3b82f6;
    cursor: pointer;
  }

  .controls-actions {
    margin-top: 10px;
    display: flex;
    justify-content: flex-end;
  }

  .action-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    border: 1px solid rgba(59, 130, 246, 0.45);
    background: rgba(59, 130, 246, 0.16);
    color: #60a5fa;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .action-btn:hover {
    background: rgba(59, 130, 246, 0.28);
  }

  /* ---- Schedule Table ---- */
  .table-scroll {
    overflow-x: auto;
  }

  .schedule-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
  }

  .schedule-table th {
    text-align: left;
    font-size: 10px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.4px;
    color: var(--secondary-text-color, #94a3b8);
    padding: 6px 6px 8px;
    border-bottom: 1px solid var(--divider-color, rgba(255, 255, 255, 0.1));
    white-space: nowrap;
  }

  .schedule-table th.num,
  .schedule-table td.col-price,
  .schedule-table td.col-pv {
    text-align: right;
  }

  .schedule-table td {
    padding: 7px 6px;
    border-bottom: 1px solid var(--divider-color, rgba(255, 255, 255, 0.05));
    white-space: nowrap;
  }

  .schedule-table.compact-rows td {
    padding: 4px 6px;
    font-size: 11px;
  }

  .col-time {
    font-weight: 600;
    font-variant-numeric: tabular-nums;
  }

  .mode-pill {
    display: inline-flex;
    align-items: center;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    border: 1px solid transparent;
  }

  .col-export.is-blocked,
  .col-price.is-neg {
    color: #f87171;
    font-weight: 600;
  }

  .toggle-granular-btn {
    width: 100%;
    margin-top: 8px;
    padding: 7px;
    border-radius: 8px;
    border: 1px dashed var(--divider-color, rgba(255, 255, 255, 0.14));
    background: transparent;
    color: var(--secondary-text-color, #94a3b8);
    font-size: 11px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.2s ease;
  }

  .toggle-granular-btn:hover {
    color: var(--primary-text-color, #f8fafc);
    border-color: rgba(255, 255, 255, 0.28);
  }

  .granular-wrap {
    max-height: 280px;
    overflow-y: auto;
    margin-top: 8px;
    border-radius: 8px;
    border: 1px solid var(--divider-color, rgba(255, 255, 255, 0.08));
  }

  /* ---- Compact Mode + Modal ---- */
  .compact-tile {
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }

  .compact-metrics {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 13px;
    font-weight: 600;
  }

  .modal-backdrop {
    position: fixed;
    inset: 0;
    z-index: 999;
    background: rgba(0, 0, 0, 0.65);
    backdrop-filter: blur(4px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
  }

  .modal-dialog {
    width: 100%;
    max-width: 720px;
    max-height: 90vh;
    overflow-y: auto;
    border-radius: 16px;
    background: var(--ha-card-background, var(--card-background-color, #0f172a));
    border: 1px solid rgba(255, 255, 255, 0.14);
    padding: 18px;
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.55);
  }

  .modal-close-row {
    display: flex;
    justify-content: flex-end;
    margin-bottom: 8px;
  }
`;

// frontend/src/utils.js
function getModeTheme(mode) {
  return MODE_THEMES[mode] || MODE_THEMES["Self Use"];
}
function getCurrentSlotIndex(date = /* @__PURE__ */ new Date()) {
  return date.getHours() * 4 + Math.floor(date.getMinutes() / 15);
}
function isG12wCheapSlot(slotIndex, date = /* @__PURE__ */ new Date()) {
  const day = date.getDay();
  if (day === 0 || day === 6) return true;
  const hour = Math.floor(slotIndex / 4);
  return hour < 6 || hour >= 22 || hour >= 13 && hour < 15;
}
function getBatteryColor(soc) {
  if (soc == null || Number.isNaN(Number(soc))) return "#94a3b8";
  const val = Number(soc);
  if (val >= 60) return "#10b981";
  if (val >= 25) return "#f59e0b";
  return "#ef4444";
}
function formatNumber(val, decimals = 1, fallback = "\u2014") {
  if (val === null || val === void 0 || val === "" || val === "unknown" || val === "unavailable") {
    return fallback;
  }
  const n = Number(val);
  if (Number.isNaN(n)) return fallback;
  return n.toFixed(decimals);
}
function formatWatts(watts) {
  if (watts === null || watts === void 0 || Number.isNaN(Number(watts))) return "\u2014";
  const w = Math.round(Number(watts));
  if (w === 0) return "0 W";
  if (Math.abs(w) >= 1e3 && w % 100 === 0) {
    return `${(w / 1e3).toFixed(w % 1e3 === 0 ? 0 : 1)} kW`;
  }
  return `${w} W`;
}
function formatGeneratedTime(isoStr) {
  if (!isoStr) return "\u2014";
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return "\u2014";
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false });
}
function escapeHtml(str) {
  return String(str ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function readNumericState(hass, entityId, fallback = null) {
  if (!hass || !hass.states || !entityId) return fallback;
  const st = hass.states[entityId];
  if (!st || st.state === "unknown" || st.state === "unavailable") return fallback;
  const num = Number(st.state);
  return Number.isNaN(num) ? fallback : num;
}

// frontend/src/chart.js
function renderEnergyChart(schedule, options = {}) {
  const slots = Array.isArray(schedule) && schedule.length === 96 ? schedule : [];
  if (slots.length === 0) {
    return `<div class="chart-empty">Waiting for schedule data\u2026</div>`;
  }
  const now = options.now instanceof Date ? options.now : /* @__PURE__ */ new Date();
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
  const prices = slots.map((s) => Number(s.price_pln_mwh) || 0);
  const minPrice = Math.min(0, ...prices);
  const maxPrice = Math.max(200, ...prices);
  const priceSpan = Math.max(1, maxPrice - minPrice);
  const zeroY = PAD_T + (maxPrice - 0) / priceSpan * plotH;
  const pvKw = slots.map((s) => (Number(s.expected_pv_kw) || 0) * 4);
  const maxPv = Math.max(2, ...pvKw);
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
  const modeSegments = [];
  for (let i = 0; i < 96; i++) {
    const s = slots[i];
    const theme = getModeTheme(s.mode);
    const isCurrent = i === currentIdx;
    modeSegments.push(
      `<div class="timeline-slot ${isCurrent ? "is-now" : ""}" style="background:${theme.color};opacity:${s.mode === "Self Use" ? "0.28" : "0.92"}" data-slot="${i}" title="${s.time} \xB7 ${s.mode}"></div>`
    );
  }
  const priceBars = slots.map((s, i) => {
    const p = prices[i];
    const x = PAD_L + i * slotW;
    const yVal = PAD_T + (maxPrice - p) / priceSpan * plotH;
    const barY = p >= 0 ? yVal : zeroY;
    const barH = Math.max(1, Math.abs(yVal - zeroY));
    const fill = p < 0 ? "rgba(239, 68, 68, 0.72)" : s.mode === "Force Discharge" ? "rgba(16, 185, 129, 0.55)" : s.mode === "Force Charge" ? "rgba(59, 130, 246, 0.45)" : "rgba(148, 163, 184, 0.28)";
    return `<rect x="${(x + 0.4).toFixed(2)}" y="${barY.toFixed(2)}" width="${Math.max(1, slotW - 0.8).toFixed(2)}" height="${barH.toFixed(2)}" rx="1" fill="${fill}" />`;
  });
  const pvPoints = pvKw.map((kw, i) => {
    const x = PAD_L + (i + 0.5) * slotW;
    const y = PAD_T + plotH - kw / maxPv * (plotH * 0.9);
    return [x, y];
  });
  const pvLineD = pvPoints.map(([x, y], idx) => `${idx === 0 ? "M" : "L"}${x.toFixed(2)},${y.toFixed(2)}`).join(" ");
  const pvAreaD = pvPoints.length > 0 ? `${pvLineD} L${pvPoints[pvPoints.length - 1][0].toFixed(2)},${(PAD_T + plotH).toFixed(2)} L${pvPoints[0][0].toFixed(2)},${(PAD_T + plotH).toFixed(2)} Z` : "";
  const xTicks = [0, 3, 6, 9, 12, 15, 18, 21, 24].map((hr) => {
    const x = PAD_L + hr / 24 * plotW;
    return `
      <line x1="${x.toFixed(1)}" y1="${PAD_T}" x2="${x.toFixed(1)}" y2="${PAD_T + plotH}" stroke="var(--divider-color, rgba(255,255,255,0.08))" stroke-dasharray="2,3" />
      <text x="${x.toFixed(1)}" y="${H - 5}" text-anchor="middle" class="axis-label">${String(hr).padStart(2, "0")}:00</text>
    `;
  });
  const yLabels = `
    <text x="${PAD_L - 4}" y="${PAD_T + 8}" text-anchor="end" class="axis-label">${Math.round(maxPrice)}</text>
    <text x="${PAD_L - 4}" y="${Math.min(PAD_T + plotH, zeroY + 3).toFixed(1)}" text-anchor="end" class="axis-label">0</text>
    <line x1="${PAD_L}" y1="${zeroY.toFixed(1)}" x2="${W - PAD_R}" y2="${zeroY.toFixed(1)}" stroke="var(--divider-color, rgba(255,255,255,0.18))" stroke-width="1" />
  `;
  const nowX = PAD_L + (currentIdx + 0.5) * slotW;
  const nowNeedle = `
    <line x1="${nowX.toFixed(2)}" y1="${PAD_T - 4}" x2="${nowX.toFixed(2)}" y2="${PAD_T + plotH}" stroke="#f8fafc" stroke-width="1.5" stroke-dasharray="3,2" />
    <circle cx="${nowX.toFixed(2)}" cy="${PAD_T - 4}" r="3.2" fill="#f8fafc" />
  `;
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

// frontend/src/schedule-table.js
function renderModeBadge(mode, chargeKw) {
  const theme = getModeTheme(mode);
  const rateSuffix = mode === "Force Charge" && chargeKw ? ` \xB7 ${Number(chargeKw).toFixed(0)} kW` : "";
  return `
    <span class="mode-pill" style="color:${theme.color};background:${theme.bg};border-color:${theme.border}">
      ${escapeHtml(mode)}${rateSuffix}
    </span>
  `;
}
function renderScheduleTable(compressedSchedule, fullSchedule, showFull = false) {
  const blocks = Array.isArray(compressedSchedule) ? compressedSchedule : [];
  if (blocks.length === 0) {
    return `<div class="empty-schedule">No schedule blocks available yet.</div>`;
  }
  const rowsHtml = blocks.map((b) => {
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
  }).join("");
  let granularHtml = "";
  if (showFull && Array.isArray(fullSchedule) && fullSchedule.length > 0) {
    const fullRows = fullSchedule.map((s) => {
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
    }).join("");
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
        ${showFull ? "Hide 96-slot granular schedule \u25B2" : "Show 96-slot granular schedule \u25BC"}
      </button>
      ${granularHtml}
    </div>
  `;
}

// frontend/src/controls-panel.js
function renderControlsPanel(companions, isOpen) {
  if (!isOpen) return "";
  const morningVal = Number(companions.morningChargeNumber?.state ?? 8);
  const afternoonVal = Number(companions.afternoonChargeNumber?.state ?? 10);
  const importVal = Number(companions.importLimitNumber?.state ?? 25e3);
  const exportVal = Number(companions.exportLimitNumber?.state ?? 9e3);
  return `
    <div class="controls-drawer">
      <div class="controls-grid">
        <div class="control-item">
          <div class="control-label">
            <span>Morning Quiet Charge (03\u201306)</span>
            <strong id="val-morning">${morningVal.toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-morning" min="1" max="20" step="0.5" value="${morningVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Afternoon Charge (13\u201315)</span>
            <strong id="val-afternoon">${afternoonVal.toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-afternoon" min="1" max="20" step="0.5" value="${afternoonVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Grid Import Limit</span>
            <strong id="val-import">${(importVal / 1e3).toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-import" min="4000" max="40000" step="1000" value="${importVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Max Export Limit</span>
            <strong id="val-export">${(exportVal / 1e3).toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-export" min="0" max="20000" step="500" value="${exportVal}" />
        </div>
      </div>

      <div class="controls-actions">
        <button type="button" class="action-btn" id="btn-refresh">
          ${ICONS.refresh} Recalculate &amp; Fetch Forecast
        </button>
      </div>
    </div>
  `;
}

// frontend/src/card.js
var FoxessSmortEnergyCard = class extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._modalOpen = false;
    this._controlsOpen = false;
    this._showGranular = false;
  }
  static getConfigElement() {
    return document.createElement("foxess-smort-energy-card-editor");
  }
  static getStubConfig() {
    return {
      layout: "expanded"
    };
  }
  connectedCallback() {
    this._onKeyDown = (e) => {
      if (e.key === "Escape" && this._modalOpen) {
        this._modalOpen = false;
        this.render();
      }
    };
    window.addEventListener("keydown", this._onKeyDown);
  }
  disconnectedCallback() {
    if (this._onKeyDown) {
      window.removeEventListener("keydown", this._onKeyDown);
    }
  }
  setConfig(config) {
    this._config = {
      layout: "expanded",
      ...config || {}
    };
    if (this._hass) this.render();
  }
  _resolveScheduleEntityId() {
    if (!this._hass || !this._hass.states) return this._config?.entity || "";
    const configured = this._config?.entity;
    if (configured && this._hass.states[configured]) {
      return configured;
    }
    const discovered = Object.keys(this._hass.states).find((eid) => {
      if (!eid.startsWith("sensor.")) return false;
      const st = this._hass.states[eid];
      return Array.isArray(st?.attributes?.compressed_schedule);
    });
    return discovered || configured || "";
  }
  set hass(hass) {
    this._hass = hass;
    this.render();
  }
  getCardSize() {
    return this._config?.layout === "compact" ? 2 : 7;
  }
  _findCompanionEntities() {
    if (!this._hass || !this._hass.states) return {};
    const primaryId = this._resolveScheduleEntityId();
    if (!primaryId) return {};
    const rawName = primaryId.includes(".") ? primaryId.split(".")[1] : primaryId;
    const baseName = rawName.replace(/_(schedule|automation|disable_selling)$/, "");
    const resolve = (domain, patterns) => {
      for (const p of patterns) {
        const direct = `${domain}.${baseName}_${p}`;
        if (this._hass.states[direct]) return this._hass.states[direct];
      }
      for (const eid in this._hass.states) {
        if (!eid.startsWith(`${domain}.`) || !eid.includes(baseName)) continue;
        for (const p of patterns) {
          if (eid.includes(p)) return this._hass.states[eid];
        }
      }
      return null;
    };
    return {
      scheduleSensor: primaryId.startsWith("sensor.") ? this._hass.states[primaryId] : resolve("sensor", ["schedule"]),
      automationSwitch: resolve("switch", ["automation"]),
      disableSellingSwitch: resolve("switch", ["disable_selling"]),
      importLimitNumber: resolve("number", ["import_power_limit"]),
      exportLimitNumber: resolve("number", ["export_power_limit"]),
      morningChargeNumber: resolve("number", ["morning_charge_power"]),
      afternoonChargeNumber: resolve("number", ["afternoon_charge_power"]),
      refreshButton: resolve("button", ["refresh_schedule"])
    };
  }
  _callService(domain, service, data) {
    if (!this._hass) return;
    this._hass.callService(domain, service, data);
  }
  _renderFullBody(comps, scheduleState) {
    const attrs = scheduleState?.attributes || {};
    const schedule = attrs.schedule || [];
    const compressed = attrs.compressed_schedule || [];
    const telemetry = attrs.telemetry || {};
    const currentSlot = attrs.current_slot || {};
    const nextTrans = attrs.next_transition || null;
    const currentMode = currentSlot.mode || telemetry.inverter_work_mode || "Self Use";
    const theme = getModeTheme(currentMode);
    const autoOn = comps.automationSwitch ? comps.automationSwitch.state === "on" : attrs.automation_enabled !== false;
    const disableSellingOn = comps.disableSellingSwitch ? comps.disableSellingSwitch.state === "on" : Boolean(attrs.disable_selling);
    const liveSoc = readNumericState(this._hass, telemetry.battery_soc_entity, telemetry.battery_soc);
    const livePv = readNumericState(this._hass, telemetry.pv_power_entity, telemetry.pv_power_kw);
    const liveLoad = readNumericState(this._hass, telemetry.load_power_entity, telemetry.load_power_kw);
    const liveGrid = readNumericState(this._hass, telemetry.grid_power_entity, telemetry.grid_power_kw);
    const gridColor = liveGrid != null && liveGrid < -0.05 ? "#f97316" : liveGrid != null && liveGrid > 0.05 ? "#10b981" : "#94a3b8";
    const gridSub = liveGrid == null ? "Grid" : liveGrid < -0.05 ? "Import" : liveGrid > 0.05 ? "Export" : "Idle";
    const totalPvForecast = attrs.total_pv_predicted_kwh;
    const currentPrice = currentSlot.price_pln_mwh;
    const socColor = getBatteryColor(liveSoc);
    const socPct = liveSoc != null ? Math.max(0, Math.min(100, liveSoc)) : 0;
    const title = this._config.name || scheduleState?.attributes?.friendly_name?.replace(/ Schedule$/, "") || "FoxESS Smort Energy";
    const nextText = nextTrans ? `Next: ${nextTrans.time} ${nextTrans.mode}` : "No more changes today";
    const genText = formatGeneratedTime(attrs.generated_at);
    return `
      <div class="card-header">
        <div class="header-left">
          <div class="icon-badge" style="color:${theme.color};background:${theme.bg};border-color:${theme.border};box-shadow:${theme.glow}">
            ${ICONS.bolt}
          </div>
          <div class="title-block">
            <div class="card-title">${escapeHtml(title)}</div>
            <div class="card-subtitle">
              <span class="status-dot" style="background:${theme.color}"></span>
              <span>${escapeHtml(attrs.status || scheduleState?.state || "Initializing")}</span>
              <span>\xB7</span>
              <span>${escapeHtml(nextText)}</span>
              <span>\xB7</span>
              <span>${genText}</span>
            </div>
          </div>
        </div>

        <div class="header-actions">
          <button type="button" class="pill-toggle ${autoOn ? "is-on" : "is-paused"}" id="btn-auto" title="Toggle automated inverter control">
            ${autoOn ? "\u25CF Auto" : "\u275A\u275A Paused"}
          </button>
          <button type="button" class="pill-toggle is-g12w ${disableSellingOn ? "is-on" : ""}" id="btn-nosell" title="Disable selling energy (G12w Self-Use mode)">
            ${disableSellingOn ? "G12w No-Sell" : "RCE Sell"}
          </button>
          <button type="button" class="icon-btn ${this._controlsOpen ? "active" : ""}" id="btn-controls" title="Power limits & refresh">
            ${ICONS.sliders}
          </button>
        </div>
      </div>

      <div class="energy-strip">
        <div class="metric-tile is-battery">
          <div class="metric-top"><span>Battery</span><span style="color:${socColor}">${ICONS.battery}</span></div>
          <div class="metric-val" style="color:${socColor}">${formatNumber(liveSoc, 0)}%</div>
          <div class="soc-bar-track"><div class="soc-bar-fill" style="width:${socPct}%;background:${socColor}"></div></div>
        </div>
        <div class="metric-tile">
          <div class="metric-top"><span>Live PV</span><span style="color:#f59e0b">${ICONS.solar}</span></div>
          <div class="metric-val">${formatNumber(livePv, 2)} <span class="metric-sub">kW</span></div>
          <div class="metric-sub">Now</div>
        </div>
        <div class="metric-tile">
          <div class="metric-top"><span>Load</span><span style="color:#60a5fa">${ICONS.home}</span></div>
          <div class="metric-val">${formatNumber(liveLoad, 2)} <span class="metric-sub">kW</span></div>
          <div class="metric-sub">House</div>
        </div>
        <div class="metric-tile">
          <div class="metric-top"><span>Grid CT</span><span style="color:${gridColor}">${ICONS.grid}</span></div>
          <div class="metric-val" style="color:${liveGrid != null && Math.abs(liveGrid) > 0.05 ? gridColor : "inherit"}">${formatNumber(liveGrid, 2)} <span class="metric-sub">kW</span></div>
          <div class="metric-sub">${gridSub}</div>
        </div>
        <div class="metric-tile">
          <div class="metric-top"><span>Forecast</span><span style="color:#f59e0b">${ICONS.solar}</span></div>
          <div class="metric-val">${formatNumber(totalPvForecast, 1)} <span class="metric-sub">kWh</span></div>
          <div class="metric-sub">Tomorrow: ${formatNumber(attrs.total_pv_tomorrow_kwh, 1)}</div>
        </div>
        <div class="metric-tile">
          <div class="metric-top"><span>RCE Spot</span><span style="color:${Number(currentPrice) < 0 ? "#ef4444" : "#10b981"}">${ICONS.price}</span></div>
          <div class="metric-val" style="color:${Number(currentPrice) < 0 ? "#f87171" : "inherit"}">${formatNumber(currentPrice, 0)}</div>
          <div class="metric-sub">PLN/MWh</div>
        </div>
      </div>

      ${renderControlsPanel(comps, this._controlsOpen)}
      ${renderEnergyChart(schedule, { disableSelling: disableSellingOn })}
      ${renderScheduleTable(compressed, schedule, this._showGranular)}
    `;
  }
  _bindInteractiveHandlers(root, comps, schedule) {
    const btnAuto = root.querySelector("#btn-auto");
    if (btnAuto && comps.automationSwitch) {
      btnAuto.addEventListener("click", (e) => {
        e.stopPropagation();
        this._callService("switch", "toggle", { entity_id: comps.automationSwitch.entity_id });
      });
    }
    const btnNoSell = root.querySelector("#btn-nosell");
    if (btnNoSell && comps.disableSellingSwitch) {
      btnNoSell.addEventListener("click", (e) => {
        e.stopPropagation();
        this._callService("switch", "toggle", { entity_id: comps.disableSellingSwitch.entity_id });
      });
    }
    const btnControls = root.querySelector("#btn-controls");
    if (btnControls) {
      btnControls.addEventListener("click", (e) => {
        e.stopPropagation();
        this._controlsOpen = !this._controlsOpen;
        this.render();
      });
    }
    const btnGranular = root.querySelector("#toggle-granular");
    if (btnGranular) {
      btnGranular.addEventListener("click", () => {
        this._showGranular = !this._showGranular;
        this.render();
      });
    }
    const btnRefresh = root.querySelector("#btn-refresh");
    if (btnRefresh && comps.refreshButton) {
      btnRefresh.addEventListener("click", () => {
        this._callService("button", "press", { entity_id: comps.refreshButton.entity_id });
      });
    }
    const bindSlider = (sliderId, labelId, entity, formatter) => {
      const el = root.querySelector(sliderId);
      const lbl = root.querySelector(labelId);
      if (!el || !entity) return;
      el.addEventListener("input", () => {
        if (lbl) lbl.textContent = formatter(Number(el.value));
      });
      el.addEventListener("change", () => {
        this._callService("number", "set_value", {
          entity_id: entity.entity_id,
          value: Number(el.value)
        });
      });
    };
    bindSlider("#slider-morning", "#val-morning", comps.morningChargeNumber, (v) => `${v.toFixed(1)} kW`);
    bindSlider("#slider-afternoon", "#val-afternoon", comps.afternoonChargeNumber, (v) => `${v.toFixed(1)} kW`);
    bindSlider("#slider-import", "#val-import", comps.importLimitNumber, (v) => `${(v / 1e3).toFixed(1)} kW`);
    bindSlider("#slider-export", "#val-export", comps.exportLimitNumber, (v) => `${(v / 1e3).toFixed(1)} kW`);
    const tooltip = root.querySelector("#chart-tooltip");
    if (tooltip && Array.isArray(schedule) && schedule.length === 96) {
      const showSlot = (idx) => {
        const s = schedule[idx];
        if (!s) return;
        const rate = s.mode === "Force Charge" ? ` @ ${s.force_charge_kw} kW` : "";
        tooltip.textContent = `${s.time} \xB7 ${s.mode}${rate} \xB7 ${Number(s.price_pln_mwh).toFixed(0)} PLN \xB7 PV ${(Number(s.expected_pv_kw) * 4).toFixed(1)} kW`;
      };
      root.querySelectorAll("[data-slot]").forEach((el) => {
        el.addEventListener("mouseenter", () => showSlot(Number(el.getAttribute("data-slot"))));
        el.addEventListener("click", () => showSlot(Number(el.getAttribute("data-slot"))));
      });
    }
  }
  render() {
    if (!this._hass || !this._hass.states || !this._config) return;
    const comps = this._findCompanionEntities();
    const scheduleState = comps.scheduleSensor;
    if (!scheduleState) {
      const targetName = this._config.entity || "FoxESS Smort Energy schedule sensor";
      this.shadowRoot.innerHTML = `
        <style>${CARD_STYLES}</style>
        <ha-card>
          <div class="empty-schedule">
            Waiting for <code>${escapeHtml(targetName)}</code>\u2026
          </div>
        </ha-card>
      `;
      return;
    }
    const attrs = scheduleState.attributes || {};
    const schedule = attrs.schedule || [];
    if (this._config.layout === "compact") {
      const telemetry = attrs.telemetry || {};
      const currentSlot = attrs.current_slot || {};
      const mode = currentSlot.mode || "Self Use";
      const theme = getModeTheme(mode);
      const liveSoc = readNumericState(this._hass, telemetry.battery_soc_entity, telemetry.battery_soc);
      const title = this._config.name || scheduleState.attributes?.friendly_name?.replace(/ Schedule$/, "") || "FoxESS Smort Energy";
      this.shadowRoot.innerHTML = `
        <style>${CARD_STYLES}</style>
        <ha-card>
          <div class="compact-tile" id="compact-trigger">
            <div class="header-left">
              <div class="icon-badge" style="color:${theme.color};background:${theme.bg};border-color:${theme.border};box-shadow:${theme.glow}">
                ${ICONS.bolt}
              </div>
              <div class="title-block">
                <div class="card-title">${escapeHtml(title)}</div>
                <div class="card-subtitle">${escapeHtml(mode)} \xB7 ${escapeHtml(attrs.status || "")}</div>
              </div>
            </div>
            <div class="compact-metrics">
              <span style="color:${getBatteryColor(liveSoc)}">${formatNumber(liveSoc, 0)}%</span>
              <span style="color:#f59e0b">${formatNumber(attrs.total_pv_predicted_kwh, 1)} kWh</span>
            </div>
          </div>
        </ha-card>
        ${this._modalOpen ? `
          <div class="modal-backdrop" id="modal-backdrop">
            <div class="modal-dialog" id="modal-dialog">
              <div class="modal-close-row">
                <button type="button" class="pill-toggle" id="modal-close">\u2715 Close</button>
              </div>
              ${this._renderFullBody(comps, scheduleState)}
            </div>
          </div>
        ` : ""}
      `;
      const trigger = this.shadowRoot.querySelector("#compact-trigger");
      if (trigger) {
        trigger.addEventListener("click", () => {
          this._modalOpen = true;
          this.render();
        });
      }
      if (this._modalOpen) {
        const backdrop = this.shadowRoot.querySelector("#modal-backdrop");
        const closeBtn = this.shadowRoot.querySelector("#modal-close");
        if (backdrop) {
          backdrop.addEventListener("click", (e) => {
            if (e.target === backdrop) {
              this._modalOpen = false;
              this.render();
            }
          });
        }
        if (closeBtn) {
          closeBtn.addEventListener("click", () => {
            this._modalOpen = false;
            this.render();
          });
        }
        this._bindInteractiveHandlers(this.shadowRoot, comps, schedule);
      }
      return;
    }
    this.shadowRoot.innerHTML = `
      <style>${CARD_STYLES}</style>
      <ha-card>
        ${this._renderFullBody(comps, scheduleState)}
      </ha-card>
    `;
    this._bindInteractiveHandlers(this.shadowRoot, comps, schedule);
  }
};

// frontend/src/editor.js
var FoxessSmortEnergyCardEditor = class extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = {};
    this._initialized = false;
  }
  setConfig(config) {
    this._config = { layout: "expanded", ...config };
    this._render();
  }
  set hass(hass) {
    this._hass = hass;
    this._render();
  }
  _getDiscoveredEntities() {
    if (!this._hass || !this._hass.states) return [];
    return Object.keys(this._hass.states).filter((eid) => {
      if (!eid.startsWith("sensor.")) return false;
      const st = this._hass.states[eid];
      return Array.isArray(st?.attributes?.compressed_schedule);
    }).map((eid) => ({
      entity_id: eid,
      name: this._hass.states[eid].attributes.friendly_name?.replace(/ Schedule$/, "") || eid.split(".")[1]
    }));
  }
  _render() {
    if (!this._hass || !this._config) return;
    if (!this._initialized) {
      this._initialized = true;
      const style = document.createElement("style");
      style.textContent = `
        :host { display: flex; flex-direction: column; gap: 14px; padding: 8px 0; }
        .chips-box {
          background: var(--secondary-background-color, rgba(255,255,255,0.04));
          border: 1px solid var(--divider-color, rgba(255,255,255,0.1));
          border-radius: 10px;
          padding: 10px 12px;
        }
        .chips-title {
          font-size: 11px;
          font-weight: 600;
          text-transform: uppercase;
          color: var(--secondary-text-color, #94a3b8);
          margin-bottom: 8px;
        }
        .chips-list { display: flex; flex-wrap: wrap; gap: 8px; }
        .chip {
          background: var(--card-background-color, rgba(255,255,255,0.06));
          border: 1px solid #3b82f6;
          color: var(--primary-text-color, #f8fafc);
          padding: 5px 12px;
          border-radius: 16px;
          font-size: 12px;
          font-weight: 500;
          cursor: pointer;
        }
        .chip.active, .chip:hover {
          background: #3b82f6;
          color: #ffffff;
        }
      `;
      this.shadowRoot.appendChild(style);
      this._chipsRoot = document.createElement("div");
      this.shadowRoot.appendChild(this._chipsRoot);
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) => this._valueChanged(ev));
      this._form.computeLabel = (schema) => {
        if (schema.name === "entity") return "Smort Energy Schedule Sensor";
        if (schema.name === "name") return "Card Title (Optional)";
        if (schema.name === "layout") return "Card Layout";
        return schema.name;
      };
      this.shadowRoot.appendChild(this._form);
    }
    const discovered = this._getDiscoveredEntities();
    if (discovered.length > 0) {
      this._chipsRoot.innerHTML = `
        <div class="chips-box">
          <div class="chips-title">Discovered Smort Energy Schedules</div>
          <div class="chips-list">
            ${discovered.map(
        (d) => `<button type="button" class="chip ${this._config.entity === d.entity_id ? "active" : ""}" data-entity="${d.entity_id}">${d.name}</button>`
      ).join("")}
          </div>
        </div>
      `;
      this._chipsRoot.querySelectorAll(".chip").forEach((btn) => {
        btn.addEventListener("click", (e) => {
          e.preventDefault();
          const eid = btn.getAttribute("data-entity");
          if (eid) this._valueChanged({ detail: { value: { ...this._config, entity: eid } } });
        });
      });
    } else {
      this._chipsRoot.innerHTML = "";
    }
    this._form.hass = this._hass;
    this._form.data = this._config;
    this._form.schema = [
      {
        name: "entity",
        required: false,
        selector: {
          entity: {
            filter: [
              { integration: "foxess_smort_energy_manager", domain: "sensor" },
              { domain: "sensor" }
            ]
          }
        }
      },
      { name: "name", selector: { text: {} } },
      {
        name: "layout",
        selector: {
          select: {
            options: [
              { value: "expanded", label: "Expanded Dashboard Card (Full Chart & Table)" },
              { value: "compact", label: "Compact Tile (Opens Modal on Tap)" }
            ]
          }
        }
      }
    ];
  }
  _valueChanged(ev) {
    if (!this._config || !this._hass) return;
    const newConfig = { ...this._config, ...ev.detail.value };
    this._config = newConfig;
    this._render();
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: newConfig },
        bubbles: true,
        composed: true
      })
    );
  }
};

// frontend/src/index.js
if (!customElements.get("foxess-smort-energy-card")) {
  customElements.define("foxess-smort-energy-card", FoxessSmortEnergyCard);
}
if (!customElements.get("foxess-smort-energy-card-editor")) {
  customElements.define("foxess-smort-energy-card-editor", FoxessSmortEnergyCardEditor);
}
window.customCards = window.customCards || [];
if (!window.customCards.some((c) => c.type === "foxess-smort-energy-card")) {
  window.customCards.push({
    type: "foxess-smort-energy-card",
    name: "FoxESS Smort Energy Card",
    description: "Interactive 24h solar, RCE price & G12w battery scheduler card for FoxESS inverters.",
    preview: true,
    documentationURL: "https://github.com/kujbol/foxess_smort_energy_manager"
  });
}
console.info(
  `%c FOXESS-SMORT-ENERGY-CARD %c v${CARD_VERSION} `,
  "color: white; background: #2563eb; font-weight: 700; border-radius: 3px 0 0 3px;",
  "color: #60a5fa; background: #1e293b; font-weight: 700; border-radius: 0 3px 3px 0;"
);
export {
  CARD_VERSION,
  FoxessSmortEnergyCard,
  FoxessSmortEnergyCardEditor
};
