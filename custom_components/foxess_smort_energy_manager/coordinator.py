"""Coordinator & native 15-minute inverter executor for FoxESS Smort Energy Manager."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Any, Callable

from homeassistant.core import CALLBACK_TYPE, HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_change, async_track_time_interval
from homeassistant.util import dt as dt_util

from .api import async_fetch_openmeteo_forecast, async_fetch_rce_prices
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
    CONF_TARIFF_TYPE,
    CONF_WORK_MODE_ENTITY,
    DEFAULT_AFTERNOON_CHARGE_KW,
    DEFAULT_AUTOMATION_ENABLED,
    DEFAULT_BATTERY_CAPACITY_KWH,
    DEFAULT_DISABLE_SELLING,
    DEFAULT_EXPORT_LIMIT_W,
    DEFAULT_IMPORT_LIMIT_W,
    DEFAULT_MORNING_CHARGE_KW,
    DEFAULT_NAME,
    DEFAULT_PV_PEAK_KWP,
    DEFAULT_TARIFF_TYPE,
    DOMAIN,
    MODE_SELF_USE,
    PLAN_REFRESH_INTERVAL_HOURS,
    TARIFF_PROFILES,
)
from .optimizer import (
    SLOTS_PER_DAY,
    OptimizerConfig,
    build_full_and_compressed_schedule,
    generate_g12w_self_use_schedule,
    generate_rce_arbitrage_schedule,
)

_LOGGER = logging.getLogger(__name__)


class SmortEnergyCoordinator:
    """Manages forecast fetching, schedule planning, and native 15-min inverter execution."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        data: dict[str, Any],
        sw_version: str = "0.1.0",
    ) -> None:
        self.hass = hass
        self.entry_id = entry_id
        self.sw_version = sw_version

        self.name: str = data.get(CONF_NAME, DEFAULT_NAME)

        # Linked inverter entities (configured via ConfigFlow)
        self.work_mode_entity: str = data.get(CONF_WORK_MODE_ENTITY, "")
        self.battery_soc_entity: str = data.get(CONF_BATTERY_SOC_ENTITY, "")
        self.export_limit_entity: str = data.get(CONF_EXPORT_LIMIT_ENTITY, "")
        self.import_limit_entity: str = data.get(CONF_IMPORT_LIMIT_ENTITY, "")
        self.force_charge_power_entity: str = data.get(CONF_FORCE_CHARGE_POWER_ENTITY, "")
        self.min_soc_on_grid_entity: str = data.get(CONF_MIN_SOC_ON_GRID_ENTITY, "")
        self.bms1_kwh_entity: str = data.get(CONF_BMS1_KWH_ENTITY, "")
        self.bms2_kwh_entity: str = data.get(CONF_BMS2_KWH_ENTITY, "")
        self.pv_power_entity: str = data.get(CONF_PV_POWER_ENTITY, "")
        self.load_power_entity: str = data.get(CONF_LOAD_POWER_ENTITY, "")
        self.grid_power_entity: str = data.get(CONF_GRID_POWER_ENTITY, "")

        # Runtime adjustable parameters
        self.fallback_battery_capacity_kwh: float = float(
            data.get(CONF_BATTERY_CAPACITY_KWH, DEFAULT_BATTERY_CAPACITY_KWH)
        )
        self.pv_peak_kwp: float = float(data.get(CONF_PV_PEAK_KWP, DEFAULT_PV_PEAK_KWP))
        self.import_limit_w: int = int(data.get(CONF_IMPORT_LIMIT_W, DEFAULT_IMPORT_LIMIT_W))
        self.export_limit_w: int = int(data.get(CONF_EXPORT_LIMIT_W, DEFAULT_EXPORT_LIMIT_W))
        self.morning_charge_kw: float = float(
            data.get(CONF_MORNING_CHARGE_KW, DEFAULT_MORNING_CHARGE_KW)
        )
        self.afternoon_charge_kw: float = float(
            data.get(CONF_AFTERNOON_CHARGE_KW, DEFAULT_AFTERNOON_CHARGE_KW)
        )
        self.tariff_type: str = str(data.get(CONF_TARIFF_TYPE, DEFAULT_TARIFF_TYPE))
        profile = TARIFF_PROFILES.get(self.tariff_type, TARIFF_PROFILES[DEFAULT_TARIFF_TYPE])
        self.morning_start_hour: int = int(
            data.get(CONF_MORNING_START_HOUR, profile["morning_start_hour"])
        )
        self.morning_end_hour: int = int(
            data.get(CONF_MORNING_END_HOUR, profile["morning_end_hour"])
        )

        # Master toggles
        self.automation_enabled: bool = DEFAULT_AUTOMATION_ENABLED
        self.disable_selling: bool = bool(
            data.get(CONF_DISABLE_SELLING_DEFAULT, DEFAULT_DISABLE_SELLING)
        )

        # Cached external data & computed schedule
        self.predicted_pv_kwh: list[float] = [0.0] * SLOTS_PER_DAY
        self.total_pv_tomorrow: float = 0.0
        self.prices_15m: list[float] = [0.0] * SLOTS_PER_DAY
        self.has_rce_prices: bool = False

        self.schedule: list[dict[str, Any]] = []
        self.compressed_schedule: list[dict[str, Any]] = []
        self.status: str = "Initializing"
        self.generated_at: str | None = None
        self.last_applied_slot: str | None = None

        self._unsub_refresh: CALLBACK_TYPE | None = None
        self._unsub_executor: CALLBACK_TYPE | None = None
        self._listeners: list[Callable[[], None]] = []

    def add_listener(self, update_callback: Callable[[], None]) -> CALLBACK_TYPE:
        """Register an entity listener for coordinator updates."""
        self._listeners.append(update_callback)

        def remove_listener() -> None:
            if update_callback in self._listeners:
                self._listeners.remove(update_callback)

        return remove_listener

    def _notify_listeners(self) -> None:
        for callback in list(self._listeners):
            try:
                callback()
            except Exception as err:  # pylint: disable=broad-except
                _LOGGER.error("Error notifying listener in %s: %s", self.name, err)

    def _read_float_state(self, entity_id: str, default: float | None = None) -> float | None:
        if not entity_id:
            return default
        state = self.hass.states.get(entity_id)
        if state is None or state.state in ("unknown", "unavailable", ""):
            return default
        try:
            return float(state.state)
        except (ValueError, TypeError):
            return default

    def get_current_soc(self) -> float:
        """Read current battery SoC percentage from configured entity."""
        val = self._read_float_state(self.battery_soc_entity, 50.0)
        return val if val is not None else 50.0

    def get_battery_capacity_kwh(self) -> float:
        """Determine total battery capacity from BMS entities or fallback config."""
        b1 = self._read_float_state(self.bms1_kwh_entity, None)
        b2 = self._read_float_state(self.bms2_kwh_entity, None)
        total = (b1 or 0.0) + (b2 or 0.0)
        if total > 1.0:
            return round(total, 2)
        return self.fallback_battery_capacity_kwh

    def get_live_telemetry(self) -> dict[str, Any]:
        """Return live telemetry snapshot from configured inverter entities for the card."""
        work_mode_state = (
            self.hass.states.get(self.work_mode_entity).state
            if self.work_mode_entity and self.hass.states.get(self.work_mode_entity)
            else None
        )
        return {
            "battery_soc": self._read_float_state(self.battery_soc_entity),
            "battery_capacity_kwh": self.get_battery_capacity_kwh(),
            "pv_power_kw": self._read_float_state(self.pv_power_entity),
            "load_power_kw": self._read_float_state(self.load_power_entity),
            "grid_power_kw": self._read_float_state(self.grid_power_entity),
            "inverter_work_mode": work_mode_state,
            "work_mode_entity": self.work_mode_entity,
            "battery_soc_entity": self.battery_soc_entity,
            "pv_power_entity": self.pv_power_entity,
            "load_power_entity": self.load_power_entity,
            "grid_power_entity": self.grid_power_entity,
        }

    def get_current_slot_data(self, now: datetime | None = None) -> dict[str, Any] | None:
        """Return the schedule dict for the current 15-minute slot."""
        if not self.schedule:
            return None
        now = now or dt_util.now()
        idx = now.hour * 4 + (now.minute // 15)
        if 0 <= idx < len(self.schedule):
            return self.schedule[idx]
        return None

    def get_next_transition(self, now: datetime | None = None) -> dict[str, Any] | None:
        """Return the next slot where mode or charge rate changes."""
        if not self.schedule:
            return None
        now = now or dt_util.now()
        curr_idx = now.hour * 4 + (now.minute // 15)
        if curr_idx >= len(self.schedule):
            return None
        curr = self.schedule[curr_idx]
        for idx in range(curr_idx + 1, len(self.schedule)):
            slot = self.schedule[idx]
            if (
                slot["mode"] != curr["mode"]
                or slot["force_charge_kw"] != curr["force_charge_kw"]
                or slot["export_limit_w"] != curr["export_limit_w"]
            ):
                return slot
        return None

    async def async_setup(self) -> None:
        """Start periodic forecast refresh and 15-minute inverter executor."""
        await self.async_refresh_and_apply(fetch_external=True)

        # Refresh weather & RCE prices every 2 hours
        self._unsub_refresh = async_track_time_interval(
            self.hass,
            self._async_periodic_refresh,
            timedelta(hours=PLAN_REFRESH_INTERVAL_HOURS),
        )

        # Native 15-minute Executor on exact quarter-hour boundaries
        self._unsub_executor = async_track_time_change(
            self.hass,
            self._async_quarter_hour_tick,
            minute=[0, 15, 30, 45],
            second=0,
        )

    def async_unload(self) -> None:
        """Cancel scheduled timers."""
        if self._unsub_refresh is not None:
            self._unsub_refresh()
            self._unsub_refresh = None
        if self._unsub_executor is not None:
            self._unsub_executor()
            self._unsub_executor = None

    async def _async_periodic_refresh(self, _now: datetime) -> None:
        await self.async_refresh_and_apply(fetch_external=True)

    async def _async_quarter_hour_tick(self, now: datetime) -> None:
        # Refresh external data right after midnight to pull the new day's RCE & PV forecast
        if now.hour == 0 and now.minute == 0:
            await self.async_refresh_and_apply(fetch_external=True)
            return
        await self.async_apply_current_slot(now)
        self._notify_listeners()

    async def async_refresh_and_apply(self, fetch_external: bool = True) -> None:
        """Optionally fetch external APIs, recalculate schedule, and apply current slot."""
        now = dt_util.now()
        if fetch_external:
            session = async_get_clientsession(self.hass)
            tz_name = str(self.hass.config.time_zone or "auto")
            self.predicted_pv_kwh, self.total_pv_tomorrow = await async_fetch_openmeteo_forecast(
                session=session,
                latitude=self.hass.config.latitude,
                longitude=self.hass.config.longitude,
                pv_peak_kwp=self.pv_peak_kwp,
                timezone_name=tz_name,
            )
            self.prices_15m, self.has_rce_prices = await async_fetch_rce_prices(
                session=session,
                target_date=now,
            )

        self.recalculate(now)
        await self.async_apply_current_slot(now)
        self._notify_listeners()

    def recalculate(self, now: datetime | None = None) -> None:
        """Recompute the 96-slot schedule from cached forecasts and current parameters."""
        now = now or dt_util.now()
        profile = TARIFF_PROFILES.get(self.tariff_type, TARIFF_PROFILES[DEFAULT_TARIFF_TYPE])
        cfg = OptimizerConfig(
            tariff_type=self.tariff_type,
            battery_capacity_kwh=self.get_battery_capacity_kwh(),
            import_limit_w=self.import_limit_w,
            export_limit_w=self.export_limit_w,
            morning_charge_kw=self.morning_charge_kw,
            afternoon_charge_kw=self.afternoon_charge_kw,
        )

        if self.disable_selling:
            decisions = generate_g12w_self_use_schedule(
                predicted_pv_kwh=self.predicted_pv_kwh,
                current_soc=self.get_current_soc(),
                config=cfg,
                now=now,
            )
            self.status = f"Force Self-Use ({profile['label']})"
        elif not self.has_rce_prices:
            self.schedule = []
            self.compressed_schedule = []
            self.status = "Waiting for RCE"
            self.generated_at = dt_util.utcnow().isoformat()
            return
        else:
            total_pv_today = sum(self.predicted_pv_kwh)
            decisions = generate_rce_arbitrage_schedule(
                prices_15m=self.prices_15m,
                predicted_pv_kwh=self.predicted_pv_kwh,
                total_pv_today=total_pv_today,
                total_pv_tomorrow=self.total_pv_tomorrow,
                config=cfg,
            )
            self.status = "Market Arbitrage"

        self.schedule, self.compressed_schedule = build_full_and_compressed_schedule(
            decisions=decisions,
            prices_15m=self.prices_15m,
            predicted_pv_kwh=self.predicted_pv_kwh,
        )
        self.generated_at = dt_util.utcnow().isoformat()

    async def async_apply_current_slot(self, now: datetime | None = None) -> None:
        """Push the current 15-minute slot's limits and work mode to the FoxESS inverter."""
        if not self.automation_enabled:
            _LOGGER.debug("%s: Automation paused, skipping inverter write", self.name)
            return

        slot = self.get_current_slot_data(now)
        if slot is None:
            return

        # Write power limits & min SoC BEFORE switching work mode so Force Charge starts at exact rate
        await self._async_set_number(self.export_limit_entity, float(slot["export_limit_w"]))
        await self._async_set_number(self.import_limit_entity, float(slot["import_limit_w"]))
        await self._async_set_number(self.force_charge_power_entity, float(slot["force_charge_kw"]))
        await self._async_set_number(self.min_soc_on_grid_entity, float(slot["min_soc"]))

        if self.work_mode_entity:
            try:
                await self.hass.services.async_call(
                    "select",
                    "select_option",
                    {"entity_id": self.work_mode_entity, "option": slot["mode"]},
                    blocking=True,
                )
            except Exception as err:  # pylint: disable=broad-except
                _LOGGER.error("Failed to set work mode %s on %s: %s", slot["mode"], self.work_mode_entity, err)

        self.last_applied_slot = slot["time"]

    async def _async_set_number(self, entity_id: str, value: float) -> None:
        if not entity_id:
            return
        try:
            await self.hass.services.async_call(
                "number",
                "set_value",
                {"entity_id": entity_id, "value": value},
                blocking=True,
            )
        except Exception as err:  # pylint: disable=broad-except
            _LOGGER.error("Failed to set %s to %s: %s", entity_id, value, err)

    # ---- Runtime setters triggered by HA entities ----

    async def async_set_automation_enabled(self, enabled: bool) -> None:
        self.automation_enabled = enabled
        if enabled:
            await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_disable_selling(self, disabled: bool) -> None:
        self.disable_selling = disabled
        self.recalculate()
        await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_import_limit_w(self, value: int) -> None:
        self.import_limit_w = int(value)
        self.recalculate()
        await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_export_limit_w(self, value: int) -> None:
        self.export_limit_w = int(value)
        self.recalculate()
        await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_morning_charge_kw(self, value: float) -> None:
        self.morning_charge_kw = round(float(value), 1)
        self.recalculate()
        await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_afternoon_charge_kw(self, value: float) -> None:
        self.afternoon_charge_kw = round(float(value), 1)
        self.recalculate()
        await self.async_apply_current_slot()
        self._notify_listeners()

    async def async_set_pv_peak_kwp(self, value: float) -> None:
        self.pv_peak_kwp = round(float(value), 1)
        await self.async_refresh_and_apply(fetch_external=True)

    @property
    def total_pv_predicted_kwh(self) -> float:
        return round(sum(self.predicted_pv_kwh), 2)

    @property
    def current_mode(self) -> str:
        slot = self.get_current_slot_data()
        return slot["mode"] if slot else MODE_SELF_USE
