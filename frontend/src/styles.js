/**
 * Styles for FoxESS Smort Energy Card (HA dark & light theme native).
 */

export const CARD_STYLES = `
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
