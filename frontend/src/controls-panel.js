/**
 * Collapsible Power Limits & Runtime Controls Drawer.
 */

import { ICONS } from "./constants.js";

export function renderControlsPanel(companions, isOpen) {
  if (!isOpen) return "";

  const morningVal = Number(companions.morningChargeNumber?.state ?? 8.0);
  const afternoonVal = Number(companions.afternoonChargeNumber?.state ?? 10.0);
  const importVal = Number(companions.importLimitNumber?.state ?? 25000);
  const exportVal = Number(companions.exportLimitNumber?.state ?? 9000);

  return `
    <div class="controls-drawer">
      <div class="controls-grid">
        <div class="control-item">
          <div class="control-label">
            <span>Morning Quiet Charge (03–06)</span>
            <strong id="val-morning">${morningVal.toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-morning" min="1" max="20" step="0.5" value="${morningVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Afternoon Charge (13–15)</span>
            <strong id="val-afternoon">${afternoonVal.toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-afternoon" min="1" max="20" step="0.5" value="${afternoonVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Grid Import Limit</span>
            <strong id="val-import">${(importVal / 1000).toFixed(1)} kW</strong>
          </div>
          <input type="range" id="slider-import" min="4000" max="40000" step="1000" value="${importVal}" />
        </div>

        <div class="control-item">
          <div class="control-label">
            <span>Max Export Limit</span>
            <strong id="val-export">${(exportVal / 1000).toFixed(1)} kW</strong>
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
