"""Config flow and options flow for FoxESS Smort Energy Manager."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_AFTERNOON_CHARGE_KW,
    CONF_BATTERY_CAPACITY_KWH,
    CONF_BATTERY_SOC_ENTITY,
    CONF_BMS1_KWH_ENTITY,
    CONF_BMS2_KWH_ENTITY,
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
    CONF_MORNING_END_HOUR,
    CONF_MORNING_START_HOUR,
    CONF_NAME,
    CONF_PV_PEAK_KWP,
    CONF_PV_POWER_ENTITY,
    CONF_WORK_MODE_ENTITY,
    DEFAULT_AFTERNOON_CHARGE_KW,
    DEFAULT_BATTERY_CAPACITY_KWH,
    DEFAULT_DISABLE_SELLING,
    DEFAULT_EXPORT_LIMIT_W,
    DEFAULT_IMPORT_LIMIT_W,
    DEFAULT_MORNING_CHARGE_KW,
    DEFAULT_MORNING_END_HOUR,
    DEFAULT_MORNING_START_HOUR,
    DEFAULT_NAME,
    DEFAULT_PV_PEAK_KWP,
    DOMAIN,
    MAX_CHARGE_KW,
    MAX_EXPORT_LIMIT_W,
    MAX_IMPORT_LIMIT_W,
    MAX_PV_KWP,
    MIN_CHARGE_KW,
    MIN_EXPORT_LIMIT_W,
    MIN_IMPORT_LIMIT_W,
    MIN_PV_KWP,
    STEP_CHARGE_KW,
    STEP_EXPORT_LIMIT_W,
    STEP_IMPORT_LIMIT_W,
    STEP_PV_KWP,
)


def _entity_opt(
    schema_dict: dict[Any, Any],
    key: str,
    domain: str | list[str],
    defaults: dict[str, Any],
    required: bool = False,
) -> None:
    """Add an entity selector field with optional preserved default."""
    current = defaults.get(key)
    sel = selector.EntitySelector(selector.EntitySelectorConfig(domain=domain))
    if required:
        if current:
            schema_dict[vol.Required(key, default=current)] = sel
        else:
            schema_dict[vol.Required(key)] = sel
    else:
        if current:
            schema_dict[vol.Optional(key, default=current)] = sel
        else:
            schema_dict[vol.Optional(key)] = sel


def get_entities_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    """Step 1: Select FoxESS inverter control and telemetry entities."""
    defaults = defaults or {}
    schema_dict: dict[Any, Any] = {
        vol.Required(
            CONF_NAME,
            default=defaults.get(CONF_NAME, DEFAULT_NAME),
        ): selector.TextSelector(),
    }

    _entity_opt(schema_dict, CONF_WORK_MODE_ENTITY, "select", defaults, required=True)
    _entity_opt(schema_dict, CONF_BATTERY_SOC_ENTITY, "sensor", defaults, required=True)
    _entity_opt(schema_dict, CONF_EXPORT_LIMIT_ENTITY, "number", defaults, required=False)
    _entity_opt(schema_dict, CONF_IMPORT_LIMIT_ENTITY, "number", defaults, required=False)
    _entity_opt(schema_dict, CONF_FORCE_CHARGE_POWER_ENTITY, "number", defaults, required=False)
    _entity_opt(schema_dict, CONF_MIN_SOC_ON_GRID_ENTITY, "number", defaults, required=False)
    _entity_opt(schema_dict, CONF_BMS1_KWH_ENTITY, "sensor", defaults, required=False)
    _entity_opt(schema_dict, CONF_BMS2_KWH_ENTITY, "sensor", defaults, required=False)
    _entity_opt(schema_dict, CONF_PV_POWER_ENTITY, "sensor", defaults, required=False)
    _entity_opt(schema_dict, CONF_LOAD_POWER_ENTITY, "sensor", defaults, required=False)
    _entity_opt(schema_dict, CONF_GRID_POWER_ENTITY, "sensor", defaults, required=False)

    return vol.Schema(schema_dict)


def get_parameters_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    """Step 2: Configure battery capacity, PV peak kWp, and charging power limits."""
    defaults = defaults or {}
    return vol.Schema(
        {
            vol.Required(
                CONF_BATTERY_CAPACITY_KWH,
                default=float(defaults.get(CONF_BATTERY_CAPACITY_KWH, DEFAULT_BATTERY_CAPACITY_KWH)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=2.0, max=100.0, step=0.5, unit_of_measurement="kWh",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(
                CONF_PV_PEAK_KWP,
                default=float(defaults.get(CONF_PV_PEAK_KWP, DEFAULT_PV_PEAK_KWP)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_PV_KWP, max=MAX_PV_KWP, step=STEP_PV_KWP, unit_of_measurement="kWp",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(
                CONF_IMPORT_LIMIT_W,
                default=int(defaults.get(CONF_IMPORT_LIMIT_W, DEFAULT_IMPORT_LIMIT_W)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_IMPORT_LIMIT_W, max=MAX_IMPORT_LIMIT_W, step=STEP_IMPORT_LIMIT_W,
                    unit_of_measurement="W", mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(
                CONF_EXPORT_LIMIT_W,
                default=int(defaults.get(CONF_EXPORT_LIMIT_W, DEFAULT_EXPORT_LIMIT_W)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_EXPORT_LIMIT_W, max=MAX_EXPORT_LIMIT_W, step=STEP_EXPORT_LIMIT_W,
                    unit_of_measurement="W", mode=selector.NumberSelectorMode.BOX,
                )
            ),
            vol.Required(
                CONF_MORNING_CHARGE_KW,
                default=float(defaults.get(CONF_MORNING_CHARGE_KW, DEFAULT_MORNING_CHARGE_KW)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_CHARGE_KW, max=MAX_CHARGE_KW, step=STEP_CHARGE_KW,
                    unit_of_measurement="kW", mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                CONF_AFTERNOON_CHARGE_KW,
                default=float(defaults.get(CONF_AFTERNOON_CHARGE_KW, DEFAULT_AFTERNOON_CHARGE_KW)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_CHARGE_KW, max=MAX_CHARGE_KW, step=STEP_CHARGE_KW,
                    unit_of_measurement="kW", mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                CONF_MORNING_START_HOUR,
                default=int(defaults.get(CONF_MORNING_START_HOUR, DEFAULT_MORNING_START_HOUR)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, max=5, step=1, unit_of_measurement="h",
                    mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                CONF_MORNING_END_HOUR,
                default=int(defaults.get(CONF_MORNING_END_HOUR, DEFAULT_MORNING_END_HOUR)),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=4, max=6, step=1, unit_of_measurement="h",
                    mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                CONF_DISABLE_SELLING_DEFAULT,
                default=bool(defaults.get(CONF_DISABLE_SELLING_DEFAULT, DEFAULT_DISABLE_SELLING)),
            ): selector.BooleanSelector(),
        }
    )


class SmortEnergyConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a 2-step config flow for FoxESS Smort Energy Manager."""

    VERSION = 1

    def __init__(self) -> None:
        self._config_data: dict[str, Any] = {}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step 1: Select inverter control & telemetry entities."""
        if user_input is not None:
            self._config_data.update(user_input)
            return await self.async_step_parameters()

        return self.async_show_form(
            step_id="user",
            data_schema=get_entities_schema(self._config_data),
        )

    async def async_step_parameters(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step 2: Configure battery, PV, and power limit parameters."""
        if user_input is not None:
            self._config_data.update(user_input)
            title = (self._config_data.get(CONF_NAME) or DEFAULT_NAME).strip()
            self._config_data[CONF_NAME] = title
            return self.async_create_entry(title=title, data=self._config_data)

        return self.async_show_form(
            step_id="parameters",
            data_schema=get_parameters_schema(self._config_data),
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Allow updating linked inverter entities."""
        reconfigure_entry = (
            self._get_reconfigure_entry()
            if hasattr(self, "_get_reconfigure_entry")
            else self.hass.config_entries.async_get_entry(self.context["entry_id"])
        )
        if reconfigure_entry is None:
            return self.async_abort(reason="reconfigure_failed")

        current_data = {**reconfigure_entry.data, **reconfigure_entry.options}
        if user_input is not None:
            updated = {**current_data, **user_input}
            title = (updated.get(CONF_NAME) or reconfigure_entry.title).strip()
            updated[CONF_NAME] = title
            if hasattr(self, "async_update_reload_and_abort"):
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    title=title,
                    data=updated,
                    options={},
                    reason="reconfigure_successful",
                )
            self.hass.config_entries.async_update_entry(
                reconfigure_entry, title=title, data=updated, options={}
            )
            await self.hass.config_entries.async_reload(reconfigure_entry.entry_id)
            return self.async_abort(reason="reconfigure_successful")

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=get_entities_schema(current_data),
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Return options flow handler."""
        return SmortEnergyOptionsFlowHandler()


class SmortEnergyOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for FoxESS Smort Energy Manager."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Edit energy & power limit parameters."""
        current_data = {**self.config_entry.data, **self.config_entry.options}
        if user_input is not None:
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={**current_data, **user_input},
                options={},
            )
            return self.async_create_entry(title="", data={})

        return self.async_show_form(
            step_id="init",
            data_schema=get_parameters_schema(current_data),
        )
