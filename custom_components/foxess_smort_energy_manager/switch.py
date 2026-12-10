"""Switch platform for FoxESS Smort Energy Manager."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN
from .coordinator import SmortEnergyCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up FoxESS Smort Energy Manager switches."""
    coordinator: SmortEnergyCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            SmortAutomationSwitch(coordinator),
            SmortDisableSellingSwitch(coordinator),
        ]
    )


class _SmortBaseSwitch(RestoreEntity, SwitchEntity):
    """Base switch with state persistence across HA restarts."""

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


class SmortAutomationSwitch(_SmortBaseSwitch):
    """Master switch enabling/pausing automated inverter control."""

    _attr_translation_key = "automation"
    _attr_icon = "mdi:robot-outline"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "automation")
        self._attr_name = "Automation"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in ("on", "off"):
            self._coordinator.automation_enabled = last.state == "on"
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def is_on(self) -> bool:
        return self._coordinator.automation_enabled

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "work_mode_entity": self._coordinator.work_mode_entity,
            "last_applied_slot": self._coordinator.last_applied_slot,
        }

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._coordinator.async_set_automation_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._coordinator.async_set_automation_enabled(False)


class SmortDisableSellingSwitch(_SmortBaseSwitch):
    """Toggle between G12w Self-Use (zero export + cheap-window charging) and RCE Arbitrage."""

    _attr_translation_key = "disable_selling"
    _attr_icon = "mdi:transmission-tower-off"

    def __init__(self, coordinator: SmortEnergyCoordinator) -> None:
        super().__init__(coordinator, "disable_selling")
        self._attr_name = "Disable Selling Energy"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        last = await self.async_get_last_state()
        if last is not None and last.state in ("on", "off"):
            self._coordinator.disable_selling = last.state == "on"
        self.async_on_remove(self._coordinator.add_listener(self._handle_update))

    @property
    def is_on(self) -> bool:
        return self._coordinator.disable_selling

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._coordinator.async_set_disable_selling(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._coordinator.async_set_disable_selling(False)
