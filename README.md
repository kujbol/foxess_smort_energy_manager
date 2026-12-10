# FoxESS Smort Energy Manager

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A native Home Assistant custom integration and bundled Lovelace dashboard card for intelligent **FoxESS** hybrid inverter scheduling (Modbus).

Replaces fragile command-line scripts and manual YAML automations with a clean, UI-configured integration, native 15-minute executor, and an interactive visual energy schedule card.

---

## Features

- **Native 15-Minute FoxESS Executor**: Automatically updates inverter limits (`export_limit`, `import_limit`, `force_charge_power`, `min_soc_on_grid`) **before** switching `work_mode` on exact `:00`, `:15`, `:30`, `:45` boundaries so Force Charge engages immediately at the target rate.
- **Two Operating Modes** (switchable live from the dashboard):
  1. **G12w Disable-Selling (Tariff Self-Use)**:
     - Blocks grid export (`0 W`) and runs `Self Use` all day on weekends (Sat/Sun).
     - On weekdays, dynamically sizes charging across the quiet morning cheap window (default `03:00–06:00` @ `8.0 kW`) and the afternoon cheap window (`13:00–15:00` @ `10.0 kW`) based on Open-Meteo solar forecast, battery SoC, and seasonal house load.
     - Decouples **Grid Import Power Limit** (default `25 kW`, covering House Load + Battery Charge at the CT clamp) from **Battery Force Charge Power** (`8 kW` quiet morning / `10 kW` afternoon).
  2. **RCE Market Arbitrage (Strategy V19 PV-Aware)**:
     - Fetches 15-minute Polish PSE RCE spot prices and Open-Meteo solar irradiation forecasts automatically.
     - Discharges to the grid during top morning/evening price peaks when solar refill is available, and automatically blocks export (`0 W`) during negative or near-zero prices.
- **Bundled Interactive Lovelace Card (`custom:foxess-smort-energy-card`)**:
  - Auto-registered when the integration loads — no manual Lovelace resource setup required.
  - **Live Energy Strip**: Battery SoC bar, live PV power, house load, today/tomorrow PV forecast, and current RCE spot price.
  - **Interactive 24h SVG Chart**: 96-slot mode timeline, G12w cheap-zone shading, RCE price bars (with red negative prices), PV forecast curve, live `NOW` needle, and hover/tap slot tooltip.
  - **Clean Schedule Table**: Compressed time-window table with an expandable 96-slot granular drawer.
  - **Quick Controls**: Pause/resume automation, toggle G12w No-Sell vs RCE Sell, and adjust power limits via a collapsible drawer.
  - Supports both `expanded` (full dashboard) and `compact` (summary pill that opens a full modal on tap) layouts.
- **Zero Hardcoded Secrets or Coordinates**: Uses your Home Assistant instance's configured latitude, longitude, and timezone automatically.
- **English & Polish UI Translations** (`en` / `pl`).

---

## Installation

### Option 1: HACS (Recommended)

1. Open **HACS** in Home Assistant.
2. Click the three-dot menu in the top-right corner and select **Custom repositories**.
3. Add this repository URL with category **Integration**.
4. Search for **FoxESS Smort Energy Manager** and click **Download**.
5. Restart Home Assistant.

### Option 2: Manual Installation

1. Copy `custom_components/foxess_smort_energy_manager` into your Home Assistant `<config>/custom_components/` directory.
2. Restart Home Assistant.

---

## Setup

1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **FoxESS Smort Energy Manager**.
3. **Step 1 — Select FoxESS Inverter**: Pick your **FoxESS - Modbus** device from the dropdown (auto-selected if you have one inverter). All 11 control and telemetry entities (`work_mode`, `battery_soc`, `export_power_limit`, `import_power_limit`, `force_charge_power`, `min_soc_on_grid`, BMS kWh, PV power, load power, and grid power) are discovered automatically!
   - Optional: check **Review or customize detected entities manually** if you want to override any individual entity.
4. **Step 2 — System Parameters**: Configure battery capacity (fallback if BMS sensors are not linked), PV peak kWp, Grid Import Limit, Export Limit, quiet morning charge rate, afternoon charge rate, morning window hours, and default mode.

> **Note for FoxESS H3 Pro / H3 Smart users:** If daytime `Force Charge` or `Back-up` mode stalls with `foxess_modbus`, ensure you are running a `foxess_modbus` build that does not clamp `pwr_limit_bat_up` during daytime Force Charge windows.

---

## Created Entities

| Platform | Entity | Description |
|---|---|---|
| `sensor` | **Schedule** | Active optimizer status; exposes `schedule` (96 slots), `compressed_schedule`, `live_telemetry`, and companion entity IDs as attributes |
| `sensor` | **Planned Mode** | Target inverter work mode for the current 15-minute slot (`Self Use`, `Force Charge`, `Force Discharge`) |
| `sensor` | **Next Transition** | Time and target mode of the next upcoming schedule change |
| `sensor` | **PV Forecast Today** | Total predicted solar generation today (kWh), plus tomorrow's forecast attribute |
| `sensor` | **Current RCE Price** | Current 15-minute PSE RCE spot price (PLN/MWh) |
| `switch` | **Automation** | Master toggle to enable/pause automatic inverter control (state persisted across restarts) |
| `switch` | **Disable Selling Energy** | Switches between G12w No-Sell Self-Use mode (`ON`) and RCE Market Arbitrage (`OFF`) |
| `number` | **Import Power Limit** | Grid CT import ceiling in Watts (default `25000 W`) |
| `number` | **Morning Charge Power** | Quiet morning battery charge power in kW (default `8.0 kW`) |
| `number` | **Afternoon Charge Power** | Afternoon window battery charge power in kW (default `10.0 kW`) |
| `number` | **Export Power Limit** | Max grid export power in Watts during RCE Sell mode (default `9000 W`) |
| `number` | **PV Peak Capacity** | Solar array peak capacity in kWp for Open-Meteo irradiance scaling |
| `button` | **Refresh Schedule** | Immediately re-fetches Open-Meteo & PSE RCE data, recalculates, and applies the current slot |

---

## Lovelace Card

The card is automatically registered by the integration. Add it via the dashboard UI (**Add Card → FoxESS Smort Energy Card**) or in YAML:

```yaml
type: custom:foxess-smort-energy-card
entity: sensor.foxess_energy_manager_schedule
layout: expanded # or "compact" for a space-saving summary tile with modal
```

If `entity` is omitted, the card automatically discovers the first `foxess_smort_energy_manager` schedule sensor.

---

## Development & Releases

### Running Tests Locally

```bash
# Install frontend build dependency (esbuild) and run JS tests
npm install
npm test
npm run build

# Run Python backend & security tests
pytest -v
```

### Release Automation

Use `release.py` to run the credential scanner, execute Python & JS test suites, bump versions across `manifest.json`, `package.json`, and `frontend/src/constants.js`, rebuild the card bundle, commit, tag, push, and create a GitHub release:

```bash
# Preview release actions & run security scan without modifying files
python3 release.py --dry-run

# Publish a new release
python3 release.py 0.1.0
```

---

## License

[MIT](LICENSE)
