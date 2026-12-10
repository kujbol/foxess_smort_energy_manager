/**
 * Main FoxESS Smort Energy Manager Lovelace Card Component.
 */

import { CARD_STYLES } from "./styles.js";
import { ICONS } from "./constants.js";
import {
  escapeHtml,
  formatGeneratedTime,
  formatNumber,
  getBatteryColor,
  getModeTheme,
  readNumericState,
} from "./utils.js";
import { renderEnergyChart } from "./chart.js";
import { renderScheduleTable } from "./schedule-table.js";
import { renderControlsPanel } from "./controls-panel.js";

export class FoxessSmortEnergyCard extends HTMLElement {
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
      layout: "expanded",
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
      ...(config || {}),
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
      scheduleSensor: primaryId.startsWith("sensor.")
        ? this._hass.states[primaryId]
        : resolve("sensor", ["schedule"]),
      automationSwitch: resolve("switch", ["automation"]),
      disableSellingSwitch: resolve("switch", ["disable_selling"]),
      importLimitNumber: resolve("number", ["import_power_limit"]),
      exportLimitNumber: resolve("number", ["export_power_limit"]),
      morningChargeNumber: resolve("number", ["morning_charge_power"]),
      afternoonChargeNumber: resolve("number", ["afternoon_charge_power"]),
      refreshButton: resolve("button", ["refresh_schedule"]),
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
    const disableSellingOn = comps.disableSellingSwitch
      ? comps.disableSellingSwitch.state === "on"
      : Boolean(attrs.disable_selling);

    // Live readings directly from HA states when available, falling back to sensor snapshot
    const liveSoc = readNumericState(this._hass, telemetry.battery_soc_entity, telemetry.battery_soc);
    const livePv = readNumericState(this._hass, telemetry.pv_power_entity, telemetry.pv_power_kw);
    const liveLoad = readNumericState(this._hass, telemetry.load_power_entity, telemetry.load_power_kw);
    const liveGrid = readNumericState(this._hass, telemetry.grid_power_entity, telemetry.grid_power_kw);
    const gridColor =
      liveGrid != null && liveGrid < -0.05
        ? "#f97316"
        : liveGrid != null && liveGrid > 0.05
          ? "#10b981"
          : "#94a3b8";
    const gridSub =
      liveGrid == null ? "Grid" : liveGrid < -0.05 ? "Import" : liveGrid > 0.05 ? "Export" : "Idle";
    const totalPvForecast = attrs.total_pv_predicted_kwh;
    const currentPrice = currentSlot.price_pln_mwh;
    const socColor = getBatteryColor(liveSoc);
    const socPct = liveSoc != null ? Math.max(0, Math.min(100, liveSoc)) : 0;

    const title =
      this._config.name ||
      scheduleState?.attributes?.friendly_name?.replace(/ Schedule$/, "") ||
      "FoxESS Smort Energy";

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
              <span>·</span>
              <span>${escapeHtml(nextText)}</span>
              <span>·</span>
              <span>${genText}</span>
            </div>
          </div>
        </div>

        <div class="header-actions">
          <button type="button" class="pill-toggle ${autoOn ? "is-on" : "is-paused"}" id="btn-auto" title="Toggle automated inverter control">
            ${autoOn ? "● Auto" : "❚❚ Paused"}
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
          value: Number(el.value),
        });
      });
    };

    bindSlider("#slider-morning", "#val-morning", comps.morningChargeNumber, (v) => `${v.toFixed(1)} kW`);
    bindSlider("#slider-afternoon", "#val-afternoon", comps.afternoonChargeNumber, (v) => `${v.toFixed(1)} kW`);
    bindSlider("#slider-import", "#val-import", comps.importLimitNumber, (v) => `${(v / 1000).toFixed(1)} kW`);
    bindSlider("#slider-export", "#val-export", comps.exportLimitNumber, (v) => `${(v / 1000).toFixed(1)} kW`);

    // Interactive chart slot hover / tap tooltip
    const tooltip = root.querySelector("#chart-tooltip");
    if (tooltip && Array.isArray(schedule) && schedule.length === 96) {
      const showSlot = (idx) => {
        const s = schedule[idx];
        if (!s) return;
        const rate = s.mode === "Force Charge" ? ` @ ${s.force_charge_kw} kW` : "";
        tooltip.textContent = `${s.time} · ${s.mode}${rate} · ${Number(s.price_pln_mwh).toFixed(0)} PLN · PV ${(Number(s.expected_pv_kw) * 4).toFixed(1)} kW`;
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
            Waiting for <code>${escapeHtml(targetName)}</code>…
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
      const title =
        this._config.name ||
        scheduleState.attributes?.friendly_name?.replace(/ Schedule$/, "") ||
        "FoxESS Smort Energy";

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
                <div class="card-subtitle">${escapeHtml(mode)} · ${escapeHtml(attrs.status || "")}</div>
              </div>
            </div>
            <div class="compact-metrics">
              <span style="color:${getBatteryColor(liveSoc)}">${formatNumber(liveSoc, 0)}%</span>
              <span style="color:#f59e0b">${formatNumber(attrs.total_pv_predicted_kwh, 1)} kWh</span>
            </div>
          </div>
        </ha-card>
        ${
          this._modalOpen
            ? `
          <div class="modal-backdrop" id="modal-backdrop">
            <div class="modal-dialog" id="modal-dialog">
              <div class="modal-close-row">
                <button type="button" class="pill-toggle" id="modal-close">✕ Close</button>
              </div>
              ${this._renderFullBody(comps, scheduleState)}
            </div>
          </div>
        `
            : ""
        }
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
}
