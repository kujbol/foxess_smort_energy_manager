"""Button platform for FoxESS Smort Energy Manager."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SmortEnergyCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FoxESS Smort Energy Manager button entities."""
    coordinator: SmortEnergyCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([SmortRefreshScheduleButton(coordinator)])


class SmortRefreshScheduleButton(ButtonEntity):
    """Trigger immediate forecast fetch, schedule recalculation, and inverter update."""

    _attr_has_entity_name = True
    _attr_translation_key = "refresh_schedule"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        self._coordinator = coordinator
        self._attr_name = "Refresh Schedule"
        self._attr_unique_id = f"{coordinator.entry_id}_refresh_schedule"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry_id)},
            name=coordinator.name,
            manufacturer="FoxESS Smort Energy",
            model="Smart Battery & Solar Scheduler",
            sw_version=coordinator.sw_version,
        )

    async def async_press(self) -> None:
        await self._coordinator.async_refresh_and_apply(fetch_external=True)
