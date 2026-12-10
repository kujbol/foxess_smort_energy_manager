"""Tests for FoxESS Smort Energy Manager ConfigFlow, OptionsFlow, and Reconfigure."""

from unittest.mock import AsyncMock, patch

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.foxess_smort_energy_manager.config_flow import (
    FOXESS_MODBUS_DOMAIN,
    discover_foxess_entities,
)
from custom_components.foxess_smort_energy_manager.const import (
    CONF_AFTERNOON_CHARGE_KW,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_SOC_ENTITY,
    CONF_BMS1_KWH_ENTITY,
    CONF_BMS2_KWH_ENTITY,
    CONF_CUSTOMIZE_ENTITIES,
    CONF_DEVICE_ID,
    CONF_DISABLE_SELLING_DEFAULT,
    CONF_EXPORT_LIMIT_ENTITY,
    CONF_EXPORT_LIMIT_W,
    CONF_FORCE_CHARGE_POWER_ENTITY,
    CONF_GRID_POWER_ENTITY,
    CONF_IMPORT_LIMIT_ENTITY,
    CONF_IMPORT_LIMIT_W,
    CONF_LOAD_POWER_ENTITY,
    CONF_MIN_SOC_ON_GRID_ENTITY,
    CONF_MORNING_CHARGE_KW,
    CONF_NAME,
    CONF_PV_PEAK_KWP,
    CONF_PV_POWER_ENTITY,
    CONF_TARIFF_TYPE,
    CONF_WORK_MODE_ENTITY,
    DOMAIN,
    TARIFF_G12N,
    TARIFF_G12W,
)


def _register_mock_foxess_device(hass: HomeAssistant, prefix: str = "foxess_inv") -> str:
    """Register a realistic FoxESS Modbus device & its entities in HA registries."""
    fox_entry = MockConfigEntry(domain=FOXESS_MODBUS_DOMAIN, title="FoxESS Modbus")
    fox_entry.add_to_hass(hass)

    dev_reg = dr.async_get(hass)
    device = dev_reg.async_get_or_create(
        config_entry_id=fox_entry.entry_id,
        identifiers={(FOXESS_MODBUS_DOMAIN, "H3-Pro-15.0", "LAN", prefix)},
        manufacturer="FoxESS",
        name=f"FoxESS - Modbus ({prefix})",
    )

    ent_reg = er.async_get(hass)
    specs = [
        ("select", f"{prefix}_work_mode", f"{prefix}_work_mode"),
        ("sensor", f"{prefix}_battery_soc_1", f"{prefix}_battery_soc_1"),
        ("number", f"{prefix}_export_power_limit", f"{prefix}_export_power_limit"),
        ("number", f"{prefix}_import_power_limit", f"{prefix}_import_power_limit"),
        ("number", f"{prefix}_force_charge_power", f"{prefix}_force_charge_power"),
        ("number", f"{prefix}_min_soc_on_grid", f"{prefix}_min_soc_on_grid"),
        ("sensor", f"{prefix}_bms_kwh_remaining_1", f"{prefix}_bms_kwh_remaining_1"),
        ("sensor", f"{prefix}_bms_kwh_remaining_2", f"{prefix}_bms_kwh_remaining_2"),
        ("sensor", f"{prefix}_pv_power_now", f"pv_power_{prefix}"),
        ("sensor", f"{prefix}_load_power", f"{prefix}_load_power"),
        ("sensor", f"{prefix}_load_power_total", f"{prefix}_load_power_total"),
        ("sensor", f"{prefix}_grid_ct", f"{prefix}_grid_ct"),
        ("sensor", f"{prefix}_grid_ct_reactive", f"{prefix}_grid_ct_reactive"),
    ]
    for ent_domain, unique_id, suggested_obj_id in specs:
        ent_reg.async_get_or_create(
            ent_domain,
            FOXESS_MODBUS_DOMAIN,
            unique_id,
            suggested_object_id=suggested_obj_id,
            device_id=device.id,
            config_entry=fox_entry,
        )
    return device.id


def test_discover_foxess_entities_maps_all_canonical_keys(hass: HomeAssistant):
    device_id = _register_mock_foxess_device(hass, prefix="home_inv")
    discovered = discover_foxess_entities(hass, device_id)

    assert discovered[CONF_WORK_MODE_ENTITY] == "select.home_inv_work_mode"
    assert discovered[CONF_BATTERY_SOC_ENTITY] == "sensor.home_inv_battery_soc_1"
    assert discovered[CONF_EXPORT_LIMIT_ENTITY] == "number.home_inv_export_power_limit"
    assert discovered[CONF_IMPORT_LIMIT_ENTITY] == "number.home_inv_import_power_limit"
    assert discovered[CONF_FORCE_CHARGE_POWER_ENTITY] == "number.home_inv_force_charge_power"
    assert discovered[CONF_MIN_SOC_ON_GRID_ENTITY] == "number.home_inv_min_soc_on_grid"
    assert discovered[CONF_BMS1_KWH_ENTITY] == "sensor.home_inv_bms_kwh_remaining_1"
    assert discovered[CONF_BMS2_KWH_ENTITY] == "sensor.home_inv_bms_kwh_remaining_2"
    assert discovered[CONF_PV_POWER_ENTITY] == "sensor.pv_power_home_inv"
    assert discovered[CONF_LOAD_POWER_ENTITY] == "sensor.home_inv_load_power"
    assert discovered[CONF_GRID_POWER_ENTITY] == "sensor.home_inv_grid_ct"


@pytest.mark.asyncio
async def test_device_auto_discovery_config_flow(hass: HomeAssistant):
    """Selecting a FoxESS device skips the manual 11-entity screen completely."""
    device_id = _register_mock_foxess_device(hass, prefix="my_fox")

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
                CONF_DEVICE_ID: device_id,
                CONF_CUSTOMIZE_ENTITIES: False,
            },
        )
        # Jumped straight to parameters!
        assert result2["type"] == FlowResultType.FORM
        assert result2["step_id"] == "parameters"

        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            user_input={
                CONF_TARIFF_TYPE: TARIFF_G12W,
                CONF_BATTERY_CAPACITY_KWH: 20.0,
                CONF_PV_PEAK_KWP: 10.0,
                CONF_IMPORT_LIMIT_W: 25000,
                CONF_EXPORT_LIMIT_W: 9000,
                CONF_MORNING_CHARGE_KW: 8.0,
                CONF_AFTERNOON_CHARGE_KW: 10.0,
                CONF_DISABLE_SELLING_DEFAULT: True,
            },
        )
        assert result3["type"] == FlowResultType.CREATE_ENTRY
        assert result3["title"] == "Home FoxESS"
        assert result3["data"][CONF_DEVICE_ID] == device_id
        assert result3["data"][CONF_TARIFF_TYPE] == TARIFF_G12W
        assert result3["data"][CONF_WORK_MODE_ENTITY] == "select.my_fox_work_mode"
        assert result3["data"][CONF_BATTERY_SOC_ENTITY] == "sensor.my_fox_battery_soc_1"
        assert result3["data"][CONF_PV_POWER_ENTITY] == "sensor.pv_power_my_fox"
        assert result3["data"][CONF_IMPORT_LIMIT_W] == 25000


@pytest.mark.asyncio
async def test_manual_entity_customization_flow(hass: HomeAssistant):
    """When customize_entities is enabled (or no device selected), manual entity step is shown."""
    with patch(
        "custom_components.foxess_smort_energy_manager.async_setup_entry",
        new=AsyncMock(return_value=True),
    ):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": config_entries.SOURCE_USER}
        )
        result2 = await hass.config_entries.flow.async_configure(
            result["flow_id"],
            user_input={
                CONF_NAME: "Manual FoxESS",
                CONF_CUSTOMIZE_ENTITIES: True,
            },
        )
        assert result2["type"] == FlowResultType.FORM
        assert result2["step_id"] == "entities"

        result3 = await hass.config_entries.flow.async_configure(
            result2["flow_id"],
            user_input={
                CONF_WORK_MODE_ENTITY: "select.custom_work_mode",
                CONF_BATTERY_SOC_ENTITY: "sensor.custom_soc",
            },
        )
        assert result3["type"] == FlowResultType.FORM
        assert result3["step_id"] == "parameters"

        result4 = await hass.config_entries.flow.async_configure(
            result3["flow_id"],
            user_input={
                CONF_TARIFF_TYPE: TARIFF_G12W,
                CONF_BATTERY_CAPACITY_KWH: 20.0,
                CONF_PV_PEAK_KWP: 10.0,
                CONF_IMPORT_LIMIT_W: 25000,
                CONF_EXPORT_LIMIT_W: 9000,
                CONF_MORNING_CHARGE_KW: 8.0,
                CONF_AFTERNOON_CHARGE_KW: 10.0,
                CONF_DISABLE_SELLING_DEFAULT: True,
            },
        )
        assert result4["type"] == FlowResultType.CREATE_ENTRY
        assert result4["data"][CONF_WORK_MODE_ENTITY] == "select.custom_work_mode"


@pytest.mark.asyncio
async def test_options_flow_updates_parameters(hass: HomeAssistant):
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
                CONF_TARIFF_TYPE: TARIFF_G12N,
                CONF_BATTERY_CAPACITY_KWH: 25.0,
                CONF_PV_PEAK_KWP: 12.0,
                CONF_IMPORT_LIMIT_W: 30000,
                CONF_EXPORT_LIMIT_W: 10000,
                CONF_MORNING_CHARGE_KW: 7.0,
                CONF_AFTERNOON_CHARGE_KW: 12.0,
                CONF_DISABLE_SELLING_DEFAULT: False,
            },
        )
        assert result2["type"] == FlowResultType.CREATE_ENTRY
        assert entry.data[CONF_TARIFF_TYPE] == TARIFF_G12N
        assert entry.data[CONF_IMPORT_LIMIT_W] == 30000
        assert entry.data[CONF_AFTERNOON_CHARGE_KW] == 12.0


@pytest.mark.asyncio
async def test_reconfigure_flow_switches_device(hass: HomeAssistant):
    new_device_id = _register_mock_foxess_device(hass, prefix="inv_v2")

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Home FoxESS",
        data={
            CONF_NAME: "Home FoxESS",
            CONF_WORK_MODE_ENTITY: "select.old_work_mode",
            CONF_BATTERY_SOC_ENTITY: "sensor.old_battery_soc",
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
                CONF_DEVICE_ID: new_device_id,
                CONF_CUSTOMIZE_ENTITIES: False,
            },
        )
        assert result2["type"] == FlowResultType.ABORT
        assert result2["reason"] == "reconfigure_successful"
        assert entry.title == "Updated FoxESS"
        assert entry.data[CONF_DEVICE_ID] == new_device_id
        assert entry.data[CONF_WORK_MODE_ENTITY] == "select.inv_v2_work_mode"
        assert entry.data[CONF_IMPORT_LIMIT_W] == 25000
