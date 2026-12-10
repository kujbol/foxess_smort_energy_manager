"""Constants for the FoxESS Smort Energy Manager integration."""

from __future__ import annotations

DOMAIN = "foxess_smort_energy_manager"
DEFAULT_NAME = "FoxESS Smort Energy"

# Frontend card static path
FRONTEND_DIR = "frontend"
FRONTEND_FILE = "foxess-smort-energy-card.js"
FRONTEND_URL = f"/{DOMAIN}/{FRONTEND_FILE}"

# Configuration keys — Inverter device & control entities
CONF_NAME = "name"
CONF_DEVICE_ID = "device_id"
CONF_CUSTOMIZE_ENTITIES = "customize_entities"
CONF_WORK_MODE_ENTITY = "work_mode_entity"
CONF_BATTERY_SOC_ENTITY = "battery_soc_entity"
CONF_EXPORT_LIMIT_ENTITY = "export_limit_entity"
CONF_IMPORT_LIMIT_ENTITY = "import_limit_entity"
CONF_FORCE_CHARGE_POWER_ENTITY = "force_charge_power_entity"
CONF_MIN_SOC_ON_GRID_ENTITY = "min_soc_on_grid_entity"

# Optional telemetry / capacity entities (used for accurate planning & live card display)
CONF_BMS1_KWH_ENTITY = "bms1_kwh_entity"
CONF_BMS2_KWH_ENTITY = "bms2_kwh_entity"
CONF_PV_POWER_ENTITY = "pv_power_entity"
CONF_LOAD_POWER_ENTITY = "load_power_entity"
CONF_GRID_POWER_ENTITY = "grid_power_entity"

# Energy & tariff parameters
CONF_BATTERY_CAPACITY_KWH = "battery_capacity_kwh"
CONF_PV_PEAK_KWP = "pv_peak_kwp"
CONF_IMPORT_LIMIT_W = "import_limit_w"
CONF_EXPORT_LIMIT_W = "export_limit_w"
CONF_MORNING_CHARGE_KW = "morning_charge_kw"
CONF_AFTERNOON_CHARGE_KW = "afternoon_charge_kw"
CONF_MORNING_START_HOUR = "morning_start_hour"
CONF_MORNING_END_HOUR = "morning_end_hour"
CONF_DISABLE_SELLING_DEFAULT = "disable_selling_default"
CONF_TARIFF_TYPE = "tariff_type"

# Tariff modes & automatic window profiles
TARIFF_G12W = "g12w"
TARIFF_G12 = "g12"
TARIFF_G12N = "g12n"
TARIFF_G11 = "g11"
TARIFF_MODES = [TARIFF_G12W, TARIFF_G12, TARIFF_G12N, TARIFF_G11]
DEFAULT_TARIFF_TYPE = TARIFF_G12W

TARIFF_PROFILES: dict[str, dict] = {
    TARIFF_G12W: {
        "label": "G12w",
        "morning_start_hour": 3,
        "morning_end_hour": 6,
        "afternoon_start_hour": 13,
        "afternoon_end_hour": 15,
        "cheap_weekdays": (5, 6),  # Sat, Sun all-day off-peak
    },
    TARIFF_G12: {
        "label": "G12",
        "morning_start_hour": 3,
        "morning_end_hour": 6,
        "afternoon_start_hour": 13,
        "afternoon_end_hour": 15,
        "cheap_weekdays": (),  # Two-zone schedule every day
    },
    TARIFF_G12N: {
        "label": "G12n",
        "morning_start_hour": 1,
        "morning_end_hour": 5,
        "afternoon_start_hour": None,
        "afternoon_end_hour": None,
        "cheap_weekdays": (6,),  # Sunday all-day off-peak
    },
    TARIFF_G11: {
        "label": "G11",
        "morning_start_hour": 0,
        "morning_end_hour": 0,
        "afternoon_start_hour": None,
        "afternoon_end_hour": None,
        "cheap_weekdays": (0, 1, 2, 3, 4, 5, 6),  # Flat rate -> no grid force charging
    },
}

# FoxESS work mode strings
MODE_SELF_USE = "Self Use"
MODE_FORCE_CHARGE = "Force Charge"
MODE_FORCE_DISCHARGE = "Force Discharge"

# Defaults
DEFAULT_BATTERY_CAPACITY_KWH = 20.0
DEFAULT_PV_PEAK_KWP = 11.0
DEFAULT_IMPORT_LIMIT_W = 25000
DEFAULT_EXPORT_LIMIT_W = 9000
DEFAULT_MORNING_CHARGE_KW = 8.0
DEFAULT_AFTERNOON_CHARGE_KW = 10.0
DEFAULT_MORNING_START_HOUR = 3
DEFAULT_MORNING_END_HOUR = 6
DEFAULT_DISABLE_SELLING = True
DEFAULT_AUTOMATION_ENABLED = True
DEFAULT_MIN_SOC_PCT = 10
DEFAULT_SAFETY_RESERVE_PCT = 15

# Bounds for number entities
MIN_IMPORT_LIMIT_W = 1000
MAX_IMPORT_LIMIT_W = 50000
STEP_IMPORT_LIMIT_W = 500

MIN_EXPORT_LIMIT_W = 0
MAX_EXPORT_LIMIT_W = 30000
STEP_EXPORT_LIMIT_W = 500

MIN_CHARGE_KW = 1.0
MAX_CHARGE_KW = 20.0
STEP_CHARGE_KW = 0.5

MIN_PV_KWP = 0.0
MAX_PV_KWP = 50.0
STEP_PV_KWP = 0.5

# Refresh intervals
PLAN_REFRESH_INTERVAL_HOURS = 2
