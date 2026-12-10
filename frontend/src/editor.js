/**
 * Visual Lovelace Card Editor for FoxESS Smort Energy Card.
 */

export class FoxessSmortEnergyCardEditor extends HTMLElement {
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
    return Object.keys(this._hass.states)
      .filter((eid) => {
        if (!eid.startsWith("sensor.")) return false;
        const st = this._hass.states[eid];
        return Array.isArray(st?.attributes?.compressed_schedule);
      })
      .map((eid) => ({
        entity_id: eid,
        name:
          this._hass.states[eid].attributes.friendly_name?.replace(/ Schedule$/, "") ||
          eid.split(".")[1],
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
            ${discovered
              .map(
                (d) =>
                  `<button type="button" class="chip ${this._config.entity === d.entity_id ? "active" : ""}" data-entity="${d.entity_id}">${d.name}</button>`
              )
              .join("")}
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
              { domain: "sensor" },
            ],
          },
        },
      },
      { name: "name", selector: { text: {} } },
      {
        name: "layout",
        selector: {
          select: {
            options: [
              { value: "expanded", label: "Expanded Dashboard Card (Full Chart & Table)" },
              { value: "compact", label: "Compact Tile (Opens Modal on Tap)" },
            ],
          },
        },
      },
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
        composed: true,
      })
    );
  }
}
