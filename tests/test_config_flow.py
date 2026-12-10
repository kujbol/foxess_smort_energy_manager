"""Tests for FoxESS Smort Energy Manager ConfigFlow, OptionsFlow, and Reconfigure."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.foxess_smort_energy_manager.const import (
    CONF_AFTERNOON_CHARGE_KW,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_SOC_ENTITY,
    CONF_DISABLE_SELLING_DEFAULT,
    CONF_EXPORT_LIMIT_W,
    CONF_IMPORT_LIMIT_W,
    CONF_MORNING_CHARGE_KW,
    CONF_MORNING_END_HOUR,
    CONF_MORNING_START_HOUR,
    CONF_NAME,
    CONF_PV_PEAK_KWP,
    CONF_WORK_MODE_ENTITY,
    DOMAIN,
)


@pytest.mark.asyncio
async def test_two_step_config_flow(hass: HomeAssistant):
    with patch(
        "custom_components.foxess_smort_energy_manager.async_setup_entry",
        new=AsyncMock(return_value=True),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "user"

        result2 = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_NAME: "Home FoxESS",
                CONF_WORK_MODE_ENTITY: "select.foxess_work_mode",
                CONF_BATTERY_SOC_ENTITY: "sensor.foxess_battery_soc",
            },
        )
        assert result2["type"] == FlowResultType.FORM
        assert result2["step_id"] == "parameters"

        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            user_input={
                CONF_BATTERY_CAPACITY_KWH: 20.0,
                CONF_PV_PEAK_KWP: 10.0,
                CONF_IMPORT_LIMIT_W: 25000,
                CONF_EXPORT_LIMIT_W: 9000,
                CONF_MORNING_CHARGE_KW: 8.0,
                CONF_AFTERNOON_CHARGE_KW: 10.0,
                CONF_MORNING_START_HOUR: 3,
                CONF_MORNING_END_HOUR: 6,
                CONF_DISABLE_SELLING_DEFAULT: True,
            },
        )
        assert result3["type"] == FlowResultType.CREATE_ENTRY
        assert result3["title"] == "Home FoxESS"
        assert result3["data"][CONF_IMPORT_LIMIT_W] == 25000
        assert result3["data"][CONF_AFTERNOON_CHARGE_KW] == 10.0


@pytest.mark.asyncio
async def test_options_flow_updates_parameters(hass: HomeAssistant):
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home FoxESS",
        data={
            CONF_NAME: "Home FoxESS",
            CONF_WORK_MODE_ENTITY: "select.foxess_work_mode",
            CONF_BATTERY_SOC_ENTITY: "sensor.foxess_battery_soc",
            CONF_IMPORT_LIMIT_W: 25000,
        },
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.foxess_smort_energy_manager.async_setup_entry",
        new=AsyncMock(return_value=True),
    ):
        result = await hass.config_entries.options.async_init(entry.entry_id)
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "init"

        result2 = await hass.config_entries.options.async_configure(
            result["flow_id"],
            user_input={
                CONF_BATTERY_CAPACITY_KWH: 25.0,
                CONF_PV_PEAK_KWP: 12.0,
                CONF_IMPORT_LIMIT_W: 30000,
                CONF_EXPORT_LIMIT_W: 10000,
                CONF_MORNING_CHARGE_KW: 7.0,
                CONF_AFTERNOON_CHARGE_KW: 12.0,
                CONF_MORNING_START_HOUR: 2,
                CONF_MORNING_END_HOUR: 6,
                CONF_DISABLE_SELLING_DEFAULT: False,
            },
        )
        assert result2["type"] == FlowResultType.CREATE_ENTRY
        assert entry.data[CONF_IMPORT_LIMIT_W] == 30000
        assert entry.data[CONF_AFTERNOON_CHARGE_KW] == 12.0


@pytest.mark.asyncio
async def test_reconfigure_flow_updates_entities(hass: HomeAssistant):
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home FoxESS",
        data={
            CONF_NAME: "Home FoxESS",
            CONF_WORK_MODE_ENTITY: "select.foxess_work_mode",
            CONF_BATTERY_SOC_ENTITY: "sensor.foxess_battery_soc",
            CONF_IMPORT_LIMIT_W: 25000,
        },
    )
    entry.add_to_hass(hass)

    with patch(
        "custom_components.foxess_smort_energy_manager.async_setup_entry",
        new=AsyncMock(return_value=True),
    ):
        result = await entry.start_reconfigure_flow(hass)
        assert result["type"] == FlowResultType.FORM
        assert result["step_id"] == "reconfigure"

        result2 = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_NAME: "Updated FoxESS",
                CONF_WORK_MODE_ENTITY: "select.foxess_work_mode_v2",
                CONF_BATTERY_SOC_ENTITY: "sensor.foxess_battery_soc_v2",
            },
        )
        assert result2["type"] == FlowResultType.ABORT
        assert result2["reason"] == "reconfigure_successful"
        assert entry.title == "Updated FoxESS"
        assert entry.data[CONF_WORK_MODE_ENTITY] == "select.foxess_work_mode_v2"
        assert entry.data[CONF_IMPORT_LIMIT_W] == 25000

