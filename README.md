<p align="center">
  <img src="https://raw.githubusercontent.com/kujbol/foxess_smort_energy_manager/main/images/logo.png" alt="FoxESS Smort Energy Manager Logo" width="180">
</p>

<h1 align="center">FoxESS Smort Energy Manager</h1>

<p align="center">
  <strong>Automated FoxESS hybrid inverter scheduling &amp; interactive Lovelace dashboard card for Home Assistant</strong>
</p>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <a href="https://github.com/kujbol/foxess_smort_energy_manager/releases"><img src="https://img.shields.io/github/v/release/kujbol/foxess_smort_energy_manager?color=10b981" alt="GitHub Release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
</p>

A Home Assistant custom integration and bundled Lovelace dashboard card for automated **FoxESS** hybrid inverter scheduling via **FoxESS Modbus**.

It builds a 24-hour, 15-minute battery charge/discharge schedule from Open-Meteo solar forecasts, Polish PSE RCE spot prices, and your live battery state — and applies work modes and power limits directly to your inverter.

---

## Features

- **1-Click FoxESS Modbus Setup**: Pick your FoxESS Modbus device in the UI and all inverter control and telemetry entities are detected automatically (with an option to customize individual entities).
- **Automated 15-Minute Inverter Control**: Updates `export_power_limit`, `import_power_limit`, `force_charge_power`, and `min_soc_on_grid` before switching `work_mode` on exact `:00`, `:15`, `:30`, and `:45` boundaries.
- **Solar-Aware G12w Tariff Charging**:
  - Dynamically sizes battery charging across the morning cheap window (default `03:00–06:00`) and afternoon cheap window (`13:00–15:00`) using Open-Meteo solar forecasts, battery SoC, and seasonal household load.
  - Runs `Self Use` all day on weekends (Sat/Sun) when off-peak rates apply.
  - Decouples **Grid Import Power Limit** (total grid CT ceiling covering house load + battery) from separate **Morning** (quiet) and **Afternoon** battery charge power limits.
- **Export Control & Negative-Price Protection**:
  - Toggle **Disable Selling Energy** live from the dashboard to enforce zero grid export (`0 W`) or allow solar/battery export during high spot-price windows (automatically clamping export to `0 W` whenever PSE RCE prices drop to `≤ 10 PLN/MWh`).
- **Bundled Interactive Lovelace Card (`custom:foxess-smort-energy-card`)**:
  - Auto-registered when the integration loads — no manual Lovelace resource configuration required.
  - **Live Energy Strip**: Battery SoC bar, live PV generation, house load, today/tomorrow PV forecast, and current RCE spot price.
  - **Interactive 24h Schedule Chart**: 96-slot mode timeline, G12w off-peak shading, RCE price bars (with negative prices highlighted in red), PV forecast curve, live `NOW` indicator, and hover/tap slot details.
  - **Schedule Table & Controls**: Compressed time-window table, expandable 96-slot granular view, pause/resume toggle, export toggle, and collapsible power-limit sliders.
  - Available in **expanded** (full dashboard) and **compact** (summary tile that opens a full modal on tap) layouts.
- **Automatic Location & Translations**: Uses your Home Assistant latitude, longitude, and timezone for solar forecasts. Includes English (`en`) and Polish (`pl`) UI translations.

---

## Prerequisites

- [FoxESS Modbus](https://github.com/nathanmarlor/foxess_modbus) integration configured in Home Assistant.

> **Note for FoxESS H3 Pro / H3 Smart users:** If daytime `Force Charge` stalls, ensure you are running a `foxess_modbus` build that does not clamp `pwr_limit_bat_up` during daytime Force Charge windows.

---

## Installation

### HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Open the menu (⋮) in the top-right corner and select **Custom repositories**.
3. Add `https://github.com/kujbol/foxess_smort_energy_manager` with category **Integration**.
4. Search for **FoxESS Smort Energy Manager** and click **Download**.
5. Restart Home Assistant.

### Manual

1. Copy `custom_components/foxess_smort_energy_manager` into your Home Assistant `<config>/custom_components/` directory.
2. Restart Home Assistant.

---

## Setup

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **FoxESS Smort Energy Manager**.
3. **Select FoxESS Inverter**: Pick your **FoxESS - Modbus** device (auto-selected if you have a single inverter). Control and telemetry entities are mapped automatically; optionally check **Review or customize detected entities manually** to override specific entities.
4. **Energy & Tariff Parameters**: Select your electricity tariff (`G12w`, `G12`, `G12n`, or `G11`) to automatically configure charging windows, and set fallback battery capacity, installed PV peak kWp, grid import/export limits, morning/afternoon charge rates, and default export behavior.

---

## Entities

| Platform | Entity | Description |
|---|---|---|
| `sensor` | **Schedule** | Active scheduler status; exposes the 96-slot schedule, compressed schedule, live telemetry, and companion entity IDs |
| `sensor` | **Planned Mode** | Target inverter work mode for the current 15-minute slot (`Self Use`, `Force Charge`, `Force Discharge`) |
| `sensor` | **Next Transition** | Time and target mode of the next upcoming schedule change |
| `sensor` | **PV Forecast Today** | Total predicted solar generation today (kWh), with tomorrow's forecast in attributes |
| `sensor` | **Current RCE Price** | Current 15-minute PSE RCE spot price (PLN/MWh) |
| `switch` | **Automation** | Enable or pause automatic inverter control (state persists across restarts) |
| `switch` | **Disable Selling Energy** | Enforces zero grid export (`ON`) for G12w tariff self-use, or allows peak-price export (`OFF`) |
| `number` | **Import Power Limit** | Grid CT import ceiling in Watts (default `25000 W`) |
| `number` | **Morning Charge Power** | Quiet morning battery charge power in kW (default `8.0 kW`) |
| `number` | **Afternoon Charge Power** | Afternoon window battery charge power in kW (default `10.0 kW`) |
| `number` | **Export Power Limit** | Max grid export power in Watts when selling is enabled (default `9000 W`) |
| `number` | **PV Peak Capacity** | Solar array peak capacity in kWp for Open-Meteo irradiance scaling |
| `button` | **Refresh Schedule** | Immediately re-fetches forecast & price data, recalculates, and applies the current slot |

---

## Dashboard Card

The card is registered automatically. Add it via the dashboard editor (**Add Card → FoxESS Smort Energy Card**) or YAML:

```yaml
type: custom:foxess-smort-energy-card
entity: sensor.foxess_smort_energy_schedule
layout: expanded # or "compact" for a summary tile with tap-to-open modal
```

If `entity` is omitted, the card automatically selects the first `foxess_smort_energy_manager` schedule sensor.

---

## Development

```bash
# Build card bundle & run frontend tests
npm install
npm test
npm run build

# Run Python tests
pytest -v
```

---

## License

[MIT](LICENSE)
