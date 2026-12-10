"""Tests for SmortEnergyCoordinator & native 15-minute FoxESS executor."""

from datetime import datetime
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from custom_components.foxess_smort_energy_manager.const import (
    CONF_AFTERNOON_CHARGE_KW,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_SOC_ENTITY,
    CONF_DISABLE_SELLING_DEFAULT,
    CONF_EXPORT_LIMIT_ENTITY,
    CONF_EXPORT_LIMIT_W,
    CONF_FORCE_CHARGE_POWER_ENTITY,
    CONF_IMPORT_LIMIT_ENTITY,
    CONF_IMPORT_LIMIT_W,
    CONF_MIN_SOC_ON_GRID_ENTITY,
    CONF_MORNING_CHARGE_KW,
    CONF_NAME,
    CONF_WORK_MODE_ENTITY,
)
from custom_components.foxess_smort_energy_manager.coordinator import SmortEnergyCoordinator
from custom_components.foxess_smort_energy_manager.optimizer import SLOTS_PER_DAY


def _sample_config():
    return {
        CONF_NAME: "Test FoxESS",
        CONF_WORK_MODE_ENTITY: "select.foxess_work_mode",
        CONF_BATTERY_SOC_ENTITY: "sensor.foxess_battery_soc",
        CONF_EXPORT_LIMIT_ENTITY: "number.foxess_export_limit",
        CONF_IMPORT_LIMIT_ENTITY: "number.foxess_import_limit",
        CONF_FORCE_CHARGE_POWER_ENTITY: "number.foxess_force_charge_power",
        CONF_MIN_SOC_ON_GRID_ENTITY: "number.foxess_min_soc_on_grid",
        CONF_BATTERY_CAPACITY_KWH: 20.0,
        CONF_IMPORT_LIMIT_W: 25000,
        CONF_EXPORT_LIMIT_W: 9000,
        CONF_MORNING_CHARGE_KW: 8.0,
        CONF_AFTERNOON_CHARGE_KW: 10.0,
        CONF_DISABLE_SELLING_DEFAULT: True,
    }


@pytest.mark.asyncio
async def test_executor_writes_limits_before_work_mode(hass: HomeAssistant):
    hass.states.async_set("sensor.foxess_battery_soc", "15")
    hass.states.async_set("select.foxess_work_mode", "Self Use")

    calls: list[tuple[str, str, dict]] = []

    async def _record_number(call):
        calls.append(("number", "set_value", dict(call.data)))

    async def _record_select(call):
        calls.append(("select", "select_option", dict(call.data)))

    hass.services.async_register("number", "set_value", _record_number)
    hass.services.async_register("select", "select_option", _record_select)

    coordinator = SmortEnergyCoordinator(hass, "entry_1", _sample_config())
    winter_afternoon = datetime(2026, 1, 15, 13, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)

    with (
        patch(
            "custom_components.foxess_smort_energy_manager.coordinator.async_fetch_openmeteo_forecast",
            new=AsyncMock(return_value=([0.0] * SLOTS_PER_DAY, 2.0)),
        ),
        patch(
            "custom_components.foxess_smort_energy_manager.coordinator.async_fetch_rce_prices",
            new=AsyncMock(return_value=([300.0] * SLOTS_PER_DAY, True)),
        ),
        patch("custom_components.foxess_smort_energy_manager.coordinator.dt_util.now", return_value=winter_afternoon),
    ):
        await coordinator.async_refresh_and_apply(fetch_external=True)

    assert len(calls) == 5
    # Limits must be set BEFORE select_option
    assert [c[0] for c in calls] == ["number", "number", "number", "number", "select"]
    assert calls[0][2] == {"entity_id": "number.foxess_export_limit", "value": 0.0}
    assert calls[1][2] == {"entity_id": "number.foxess_import_limit", "value": 25000.0}
    assert calls[2][2] == {"entity_id": "number.foxess_force_charge_power", "value": 10.0}
    assert calls[3][2] == {"entity_id": "number.foxess_min_soc_on_grid", "value": 10.0}
    assert calls[4][2] == {"entity_id": "select.foxess_work_mode", "option": "Force Charge"}
    assert coordinator.last_applied_slot == "13:00"


@pytest.mark.asyncio
async def test_automation_paused_skips_inverter_writes(hass: HomeAssistant):
    hass.states.async_set("sensor.foxess_battery_soc", "20")
    calls = []

    async def _record(call):
        calls.append(call)

    hass.services.async_register("number", "set_value", _record)
    hass.services.async_register("select", "select_option", _record)

    coordinator = SmortEnergyCoordinator(hass, "entry_2", _sample_config())
    coordinator.automation_enabled = False
    coordinator.recalculate(datetime(2026, 1, 15, 13, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE))
    await coordinator.async_apply_current_slot(datetime(2026, 1, 15, 13, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE))

    assert len(calls) == 0


@pytest.mark.asyncio
async def test_disable_selling_toggle_switches_status(hass: HomeAssistant):
    hass.states.async_set("sensor.foxess_battery_soc", "50")
    hass.services.async_register("number", "set_value", AsyncMock())
    hass.services.async_register("select", "select_option", AsyncMock())

    coordinator = SmortEnergyCoordinator(hass, "entry_3", _sample_config())
    coordinator.has_rce_prices = True
    coordinator.prices_15m = [400.0] * SLOTS_PER_DAY
    coordinator.predicted_pv_kwh = [0.5] * SLOTS_PER_DAY

    await coordinator.async_set_disable_selling(False)
    assert coordinator.status == "Market Arbitrage"

    await coordinator.async_set_disable_selling(True)
    assert coordinator.status == "Force Self-Use (G12w)"
