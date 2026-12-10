"""Config flow and options flow for FoxESS Smort Energy Manager."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er, selector

from .const import (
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

FOXESS_MODBUS_DOMAIN = "foxess_modbus"

# Mapping of our config key -> (entity domain, ordered canonical foxess_modbus entity keys)
FOXESS_ENTITY_SPECS: list[tuple[str, str, tuple[str, ...]]] = [
    (CONF_WORK_MODE_ENTITY, "select", ("work_mode",)),
    (CONF_BATTERY_SOC_ENTITY, "sensor", ("battery_soc", "battery_soc_1", "battery_soc_2")),
    (CONF_EXPORT_LIMIT_ENTITY, "number", ("export_power_limit", "export_limit")),
    (CONF_IMPORT_LIMIT_ENTITY, "number", ("import_power_limit", "import_limit")),
    (CONF_FORCE_CHARGE_POWER_ENTITY, "number", ("force_charge_power",)),
    (CONF_MIN_SOC_ON_GRID_ENTITY, "number", ("min_soc_on_grid", "min_soc")),
    (CONF_BMS1_KWH_ENTITY, "sensor", ("bms_kwh_remaining_1", "bms_kwh_remaining")),
    (CONF_BMS2_KWH_ENTITY, "sensor", ("bms_kwh_remaining_2",)),
    (CONF_PV_POWER_ENTITY, "sensor", ("pv_power_now", "pv_power")),
    (CONF_LOAD_POWER_ENTITY, "sensor", ("load_power",)),
    (CONF_GRID_POWER_ENTITY, "sensor", ("grid_ct", "grid_consumption")),
]

ALL_ENTITY_KEYS = tuple(spec[0] for spec in FOXESS_ENTITY_SPECS)


def _get_foxess_modbus_devices(hass: HomeAssistant) -> list[dr.DeviceEntry]:
    """Return all registered foxess_modbus devices."""
    dev_reg = dr.async_get(hass)
    return [
        dev
        for dev in dev_reg.devices.values()
        if any(ident[0] == FOXESS_MODBUS_DOMAIN for ident in dev.identifiers)
    ]


def _matches_key(identifier: str, key: str) -> bool:
    """Return True if identifier equals key or ends with '_{key}'."""
    ident = identifier.lower()
    k = key.lower()
    return ident == k or ident.endswith(f"_{k}")


def discover_foxess_entities(hass: HomeAssistant, device_id: str) -> dict[str, str]:
    """Auto-discover FoxESS Modbus control and telemetry entities for a device."""
    ent_reg = er.async_get(hass)
    entries = er.async_entries_for_device(ent_reg, device_id, include_disabled_entities=False)

    discovered: dict[str, str] = {}
    for conf_key, expected_domain, candidate_keys in FOXESS_ENTITY_SPECS:
        domain_entries = [e for e in entries if e.domain == expected_domain]
        matched_entity_id: str | None = None

        # Pass 1: Match canonical foxess_modbus unique_id (immune to entity_id renames & translations)
        for key in candidate_keys:
            for entry in domain_entries:
                if entry.unique_id and _matches_key(entry.unique_id, key):
                    matched_entity_id = entry.entity_id
                    break
            if matched_entity_id:
                break

        # Pass 2: Fallback to entity_id object_id suffix/prefix matching
        if not matched_entity_id:
            for key in candidate_keys:
                for entry in domain_entries:
                    object_id = entry.entity_id.split(".", 1)[-1].lower()
                    if _matches_key(object_id, key) or (
                        key == "pv_power" and object_id.startswith("pv_power_")
                    ):
                        matched_entity_id = entry.entity_id
                        break
                if matched_entity_id:
                    break

        if matched_entity_id:
            discovered[conf_key] = matched_entity_id

    return discovered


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


def get_device_schema(
    hass: HomeAssistant,
    defaults: dict[str, Any] | None = None,
) -> vol.Schema:
    """Step 1: Choose a FoxESS inverter device for automatic entity discovery."""
    defaults = defaults or {}
    foxess_devices = _get_foxess_modbus_devices(hass)

    device_selector = (
        selector.DeviceSelector(selector.DeviceSelectorConfig(integration=FOXESS_MODBUS_DOMAIN))
        if foxess_devices
        else selector.DeviceSelector()
    )

    default_device_id = defaults.get(CONF_DEVICE_ID)
    if not default_device_id and len(foxess_devices) == 1:
        default_device_id = foxess_devices[0].id

    schema_dict: dict[Any, Any] = {
        vol.Required(
            CONF_NAME,
            default=defaults.get(CONF_NAME, DEFAULT_NAME),
        ): selector.TextSelector(),
    }

    if default_device_id:
        schema_dict[vol.Optional(CONF_DEVICE_ID, default=default_device_id)] = device_selector
    else:
        schema_dict[vol.Optional(CONF_DEVICE_ID)] = device_selector

    schema_dict[
        vol.Optional(
            CONF_CUSTOMIZE_ENTITIES,
            default=bool(defaults.get(CONF_CUSTOMIZE_ENTITIES, False)),
        )
    ] = selector.BooleanSelector()

    return vol.Schema(schema_dict)


def get_entities_schema(defaults: dict[str, Any] | None = None) -> vol.Schema:
    """Optional entity override step (pre-filled from device auto-discovery)."""
    defaults = defaults or {}
    schema_dict: dict[Any, Any] = {}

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
    """Handle config flow for FoxESS Smort Energy Manager."""

    VERSION = 1

    def __init__(self) -> None:
        self._config_data: dict[str, Any] = {}
        self._reconfigure_entry: config_entries.ConfigEntry | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Step 1: Select FoxESS device (auto-discovers inverter entities)."""
        if user_input is not None:
            name = (user_input.get(CONF_NAME) or DEFAULT_NAME).strip()
            device_id = user_input.get(CONF_DEVICE_ID)
            customize = bool(user_input.get(CONF_CUSTOMIZE_ENTITIES, False))

            self._config_data = {CONF_NAME: name}
            if device_id:
                self._config_data[CONF_DEVICE_ID] = device_id
                discovered = discover_foxess_entities(self.hass, device_id)
                self._config_data.update(discovered)

            has_required = bool(
                self._config_data.get(CONF_WORK_MODE_ENTITY)
                and self._config_data.get(CONF_BATTERY_SOC_ENTITY)
            )
            if customize or not has_required:
                return await self.async_step_entities()

            return await self.async_step_parameters()

        return self.async_show_form(
            step_id="user",
            data_schema=get_device_schema(self.hass, self._config_data),
        )

    async def async_step_entities(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Optional step: Review or manually select individual inverter entities."""
        if user_input is not None:
            for key in ALL_ENTITY_KEYS:
                if key in user_input:
                    self._config_data[key] = user_input[key]
                else:
                    self._config_data.pop(key, None)

            if self._reconfigure_entry is not None:
                return await self._async_finish_reconfigure()

            return await self.async_step_parameters()

        return self.async_show_form(
            step_id="entities",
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
        """Allow changing the linked FoxESS device or customizing entities."""
        reconfigure_entry = (
            self._get_reconfigure_entry()
            if hasattr(self, "_get_reconfigure_entry")
            else self.hass.config_entries.async_get_entry(self.context["entry_id"])
        )
        if reconfigure_entry is None:
            return self.async_abort(reason="reconfigure_failed")

        self._reconfigure_entry = reconfigure_entry
        current_data = {**reconfigure_entry.data, **reconfigure_entry.options}

        if user_input is not None:
            updated = dict(current_data)
            name = (user_input.get(CONF_NAME) or reconfigure_entry.title).strip()
            updated[CONF_NAME] = name
            new_device_id = user_input.get(CONF_DEVICE_ID)
            customize = bool(user_input.get(CONF_CUSTOMIZE_ENTITIES, False))

            if new_device_id and new_device_id != current_data.get(CONF_DEVICE_ID):
                updated[CONF_DEVICE_ID] = new_device_id
                for key in ALL_ENTITY_KEYS:
                    updated.pop(key, None)
                updated.update(discover_foxess_entities(self.hass, new_device_id))
            elif new_device_id:
                updated[CONF_DEVICE_ID] = new_device_id
                # Fill any missing entities from the device without clobbering existing choices
                for key, entity_id in discover_foxess_entities(self.hass, new_device_id).items():
                    updated.setdefault(key, entity_id)

            self._config_data = updated
            has_required = bool(
                updated.get(CONF_WORK_MODE_ENTITY) and updated.get(CONF_BATTERY_SOC_ENTITY)
            )
            if customize or not has_required:
                return await self.async_step_entities()

            return await self._async_finish_reconfigure()

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=get_device_schema(self.hass, current_data),
        )

    async def _async_finish_reconfigure(self) -> config_entries.ConfigFlowResult:
        """Persist updated reconfigure data and reload the config entry."""
        assert self._reconfigure_entry is not None
        title = (self._config_data.get(CONF_NAME) or self._reconfigure_entry.title).strip()
        self._config_data[CONF_NAME] = title
        if hasattr(self, "async_update_reload_and_abort"):
            return self.async_update_reload_and_abort(
                self._reconfigure_entry,
                title=title,
                data=self._config_data,
                options={},
                reason="reconfigure_successful",
            )
        self.hass.config_entries.async_update_entry(
            self._reconfigure_entry, title=title, data=self._config_data, options={}
        )
        await self.hass.config_entries.async_reload(self._reconfigure_entry.entry_id)
        return self.async_abort(reason="reconfigure_successful")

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
