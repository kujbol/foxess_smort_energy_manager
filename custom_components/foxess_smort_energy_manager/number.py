"""Number platform for FoxESS Smort Energy Manager."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import (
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
from .coordinator import SmortEnergyCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FoxESS Smort Energy Manager number controls."""
    coordinator: SmortEnergyCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SmortImportLimitNumber(coordinator),
            SmortMorningChargeNumber(coordinator),
            SmortAfternoonChargeNumber(coordinator),
            SmortExportLimitNumber(coordinator),
            SmortPvPeakNumber(coordinator),
        ]
    )


class _SmortBaseNumber(RestoreEntity, NumberEntity):
    """Base class for persisted runtime number controls."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SmortEnergyCoordinator, suffix: str) -> None:
        self._coordinator = coordinator
        self._attr_unique_id = f"{coordinator.entry_id}_{suffix}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry_id)},
            name=coordinator.name,
            manufacturer="FoxESS Smort Energy",
            model="Smart Battery & Solar Scheduler",
            sw_version=coordinator.sw_version,
        )

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class SmortImportLimitNumber(_SmortBaseNumber):
    """Grid import power limit (W)."""

    _attr_translation_key = "import_power_limit"
    _attr_icon = "mdi:transmission-tower-import"
    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_min_value = MIN_IMPORT_LIMIT_W
    _attr_native_max_value = MAX_IMPORT_LIMIT_W
    _attr_native_step = STEP_IMPORT_LIMIT_W
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "import_power_limit")
        self._attr_name = "Import Power Limit"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            try:
                self._coordinator.import_limit_w = int(float(last.state))
            except ValueError:
                pass
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def native_value(self) -> float:
        return float(self._coordinator.import_limit_w)

    async def async_set_native_value(self, value: float) -> None:
        await self._coordinator.async_set_import_limit_w(int(value))


class SmortMorningChargeNumber(_SmortBaseNumber):
    """Quiet morning Force Charge power (kW)."""

    _attr_translation_key = "morning_charge_power"
    _attr_icon = "mdi:weather-night"
    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_native_min_value = MIN_CHARGE_KW
    _attr_native_max_value = MAX_CHARGE_KW
    _attr_native_step = STEP_CHARGE_KW
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "morning_charge_power")
        self._attr_name = "Morning Charge Power"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            try:
                self._coordinator.morning_charge_kw = round(float(last.state), 1)
            except ValueError:
                pass
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def native_value(self) -> float:
        return self._coordinator.morning_charge_kw

    async def async_set_native_value(self, value: float) -> None:
        await self._coordinator.async_set_morning_charge_kw(value)


class SmortAfternoonChargeNumber(_SmortBaseNumber):
    """Afternoon Force Charge power (kW)."""

    _attr_translation_key = "afternoon_charge_power"
    _attr_icon = "mdi:weather-sunny"
    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.KILO_WATT
    _attr_native_min_value = MIN_CHARGE_KW
    _attr_native_max_value = MAX_CHARGE_KW
    _attr_native_step = STEP_CHARGE_KW
    _attr_mode = NumberMode.SLIDER

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "afternoon_charge_power")
        self._attr_name = "Afternoon Charge Power"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            try:
                self._coordinator.afternoon_charge_kw = round(float(last.state), 1)
            except ValueError:
                pass
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def native_value(self) -> float:
        return self._coordinator.afternoon_charge_kw

    async def async_set_native_value(self, value: float) -> None:
        await self._coordinator.async_set_afternoon_charge_kw(value)


class SmortExportLimitNumber(_SmortBaseNumber):
    """Max grid export power limit (W) during Market Arbitrage mode."""

    _attr_translation_key = "export_power_limit"
    _attr_icon = "mdi:transmission-tower-export"
    _attr_device_class = NumberDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_native_min_value = MIN_EXPORT_LIMIT_W
    _attr_native_max_value = MAX_EXPORT_LIMIT_W
    _attr_native_step = STEP_EXPORT_LIMIT_W
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "export_power_limit")
        self._attr_name = "Export Power Limit"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            try:
                self._coordinator.export_limit_w = int(float(last.state))
            except ValueError:
                pass
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def native_value(self) -> float:
        return float(self._coordinator.export_limit_w)

    async def async_set_native_value(self, value: float) -> None:
        await self._coordinator.async_set_export_limit_w(int(value))


class SmortPvPeakNumber(_SmortBaseNumber):
    """Installed PV array peak capacity (kWp) used to scale Open-Meteo irradiance."""

    _attr_translation_key = "pv_peak_kwp"
    _attr_icon = "mdi:solar-panel-large"
    _attr_native_unit_of_measurement = "kWp"
    _attr_native_min_value = MIN_PV_KWP
    _attr_native_max_value = MAX_PV_KWP
    _attr_native_step = STEP_PV_KWP
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "pv_peak_kwp")
        self._attr_name = "PV Peak Capacity"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last and last.state not in ("unknown", "unavailable"):
            try:
                self._coordinator.pv_peak_kwp = round(float(last.state), 1)
            except ValueError:
                pass
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def native_value(self) -> float:
        return self._coordinator.pv_peak_kwp

    async def async_set_native_value(self, value: float) -> None:
        await self._coordinator.async_set_pv_peak_kwp(value)
