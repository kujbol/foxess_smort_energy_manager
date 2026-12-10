"""Sensor platform for FoxESS Smort Energy Manager."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SmortEnergyCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FoxESS Smort Energy Manager sensors."""
    coordinator: SmortEnergyCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SmortScheduleSensor(coordinator),
            SmortCurrentModeSensor(coordinator),
            SmortNextTransitionSensor(coordinator),
            SmortPvForecastSensor(coordinator),
            SmortCurrentPriceSensor(coordinator),
        ]
    )


class _SmortBaseSensor(SensorEntity):
    """Base class for FoxESS Smort Energy Manager sensors."""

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

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


class SmortScheduleSensor(_SmortBaseSensor):
    """Primary schedule sensor holding the 96-slot plan, compressed blocks, and telemetry links."""

    _attr_translation_key = "schedule"
    _attr_icon = "mdi:calendar-clock"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "schedule")
        self._attr_name = "Schedule"

    @property
    def native_value(self) -> str:
        return self._coordinator.status

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        c = self._coordinator
        curr = c.get_current_slot_data()
        nxt = c.get_next_transition()
        return {
            "status": c.status,
            "generated_at": c.generated_at,
            "last_applied_slot": c.last_applied_slot,
            "automation_enabled": c.automation_enabled,
            "disable_selling": c.disable_selling,
            "total_pv_predicted_kwh": c.total_pv_predicted_kwh,
            "total_pv_tomorrow_kwh": c.total_pv_tomorrow,
            "import_limit_w": c.import_limit_w,
            "export_limit_w": c.export_limit_w,
            "morning_charge_kw": c.morning_charge_kw,
            "afternoon_charge_kw": c.afternoon_charge_kw,
            "tariff_type": c.tariff_type,
            "morning_window": f"{c.morning_start_hour:02d}:00 - {c.morning_end_hour:02d}:00",
            "current_slot": curr,
            "next_transition": nxt,
            "telemetry": c.get_live_telemetry(),
            "compressed_schedule": c.compressed_schedule,
            "schedule": c.schedule,
        }


class SmortCurrentModeSensor(_SmortBaseSensor):
    """Planned work mode for the active 15-minute slot."""

    _attr_translation_key = "current_mode"
    _attr_icon = "mdi:battery-charging-high"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "current_mode")
        self._attr_name = "Planned Mode"

    @property
    def native_value(self) -> str:
        return self._coordinator.current_mode


class SmortNextTransitionSensor(_SmortBaseSensor):
    """Next scheduled mode or charge-rate transition."""

    _attr_translation_key = "next_transition"
    _attr_icon = "mdi:clock-fast"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "next_transition")
        self._attr_name = "Next Transition"

    @property
    def native_value(self) -> str:
        nxt = self._coordinator.get_next_transition()
        if not nxt:
            return "None today"
        return f"{nxt['time']} → {nxt['mode']}"

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        nxt = self._coordinator.get_next_transition()
        return dict(nxt) if nxt else {}


class SmortPvForecastSensor(_SmortBaseSensor):
    """Predicted total solar generation for today (kWh)."""

    _attr_translation_key = "pv_forecast"
    _attr_icon = "mdi:solar-power"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "pv_forecast")
        self._attr_name = "PV Forecast Today"

    @property
    def native_value(self) -> float:
        return self._coordinator.total_pv_predicted_kwh

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "tomorrow_kwh": self._coordinator.total_pv_tomorrow,
            "pv_peak_kwp": self._coordinator.pv_peak_kwp,
        }


class SmortCurrentPriceSensor(_SmortBaseSensor):
    """Current 15-minute RCE market price (PLN/MWh)."""

    _attr_translation_key = "current_price"
    _attr_icon = "mdi:cash-multiple"
    _attr_native_unit_of_measurement = "PLN/MWh"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "current_price")
        self._attr_name = "Current RCE Price"

    @property
    def native_value(self) -> float | None:
        slot = self._coordinator.get_current_slot_data()
        if not slot:
            return None
        return float(slot["price_pln_mwh"])
