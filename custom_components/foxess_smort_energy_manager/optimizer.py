"""Pure-Python energy schedule optimizer for FoxESS Smort Energy Manager.

Supports two operating modes:
1. Disable Selling Energy (G12w Tariff Self-Use):
   - Zero grid export (`export_limit_w = 0`).
   - Weekends (Sat/Sun): cheap all day -> Self Use.
   - Weekdays:
     - Quiet morning window (default 03:00-06:00 @ 8 kW) scaled by morning solar & season.
     - Afternoon cheap window (13:00-15:00 @ 10 kW) scaled by afternoon PV forecast & season.
2. Market Arbitrage (PSE RCE 15-minute spot prices, Strategy V19 PV-Aware):
   - Exports at top morning/evening price peaks when solar forecast covers battery refill.
   - Blocks export (`export_limit_w = 0`) during negative or near-zero spot prices.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import math
from typing import Any

from .const import (
    DEFAULT_AFTERNOON_CHARGE_KW,
    DEFAULT_EXPORT_LIMIT_W,
    DEFAULT_IMPORT_LIMIT_W,
    DEFAULT_MIN_SOC_PCT,
    DEFAULT_MORNING_CHARGE_KW,
    DEFAULT_MORNING_END_HOUR,
    DEFAULT_MORNING_START_HOUR,
    DEFAULT_SAFETY_RESERVE_PCT,
    DEFAULT_TARIFF_TYPE,
    MODE_FORCE_CHARGE,
    MODE_FORCE_DISCHARGE,
    MODE_SELF_USE,
    TARIFF_PROFILES,
)

SLOTS_PER_HOUR = 4
SLOTS_PER_DAY = 96


@dataclass(frozen=True)
class OptimizerConfig:
    """Runtime parameters for schedule generation."""

    tariff_type: str = DEFAULT_TARIFF_TYPE
    battery_capacity_kwh: float = 20.0
    import_limit_w: int = DEFAULT_IMPORT_LIMIT_W
    export_limit_w: int = DEFAULT_EXPORT_LIMIT_W
    morning_charge_kw: float = DEFAULT_MORNING_CHARGE_KW
    afternoon_charge_kw: float = DEFAULT_AFTERNOON_CHARGE_KW
    morning_start_hour: int | None = None
    morning_end_hour: int | None = None
    min_soc_pct: int = DEFAULT_MIN_SOC_PCT
    safety_reserve_pct: int = DEFAULT_SAFETY_RESERVE_PCT
    dynamic_night_pct: float = 10.0


def get_tariff_profile(tariff_type: str) -> dict[str, Any]:
    """Return the automatic charging window profile for the given tariff."""
    return TARIFF_PROFILES.get(tariff_type, TARIFF_PROFILES[DEFAULT_TARIFF_TYPE])


def build_time_labels() -> list[str]:
    """Return 96 'HH:MM' labels for a full day at 15-minute resolution."""
    return [f"{h:02d}:{m:02d}" for h in range(24) for m in (0, 15, 30, 45)]


def add_15m(time_str: str) -> str:
    """Advance an 'HH:MM' label by 15 minutes (capping 24:00 at 23:59)."""
    h = int(time_str[0:2])
    m = int(time_str[3:5]) + 15
    if m >= 60:
        m -= 60
        h += 1
    if h >= 24:
        return "23:59"
    return f"{h:02d}:{m:02d}"


def get_seasonal_hourly_load_kw(month: int) -> list[float]:
    """Return a 24-element list of expected house load (kW) per hour for the given month."""
    if month in (12, 1, 2):
        # Deep winter: high heating / heat-pump demand (~45-55 kWh/day)
        return [1.6] * 6 + [3.5] * 7 + [2.8] * 2 + [2.8] * 7 + [1.8] * 2
    if month in (11, 3):
        # Early / late winter (~40-48 kWh/day)
        return [1.4] * 6 + [3.3] * 7 + [2.6] * 2 + [2.6] * 7 + [1.6] * 2
    if month in (4, 10):
        # Transition months (~24 kWh/day)
        return [0.5] * 6 + [1.4] * 7 + [1.2] * 2 + [1.3] * 7 + [0.6] * 2
    # Warm / summer months (May - Sep, ~16 kWh/day)
    return [0.35] * 6 + [0.9] * 7 + [0.8] * 2 + [0.8] * 7 + [0.4] * 2


def _max_cumulative_deficit(
    load_15m_kwh: list[float],
    pv_15m_kwh: list[float],
    start_slot: int,
    end_slot: int,
) -> float:
    """Maximum cumulative net energy drain (load - PV) between start_slot and end_slot."""
    cum_drain = 0.0
    max_drain = 0.0
    for s in range(start_slot, end_slot):
        pv = pv_15m_kwh[s] if s < len(pv_15m_kwh) else 0.0
        load = load_15m_kwh[s] if s < len(load_15m_kwh) else 0.0
        cum_drain += load - pv
        if cum_drain > max_drain:
            max_drain = cum_drain
    return max_drain


def _calc_morning_clipped_kwh(
    load_15m_kwh: list[float],
    pv_15m_kwh: list[float],
    start_slot: int,
    end_slot: int,
    battery_capacity_kwh: float,
) -> float:
    """Calculate excess solar kWh that would clip during [start_slot, end_slot) if starting at 100%."""
    soc = battery_capacity_kwh
    clipped = 0.0
    for s in range(start_slot, end_slot):
        pv = pv_15m_kwh[s] if s < len(pv_15m_kwh) else 0.0
        load = load_15m_kwh[s] if s < len(load_15m_kwh) else 0.0
        soc += pv - load
        if soc > battery_capacity_kwh:
            clipped += soc - battery_capacity_kwh
            soc = battery_capacity_kwh
        elif soc < 0.0:
            soc = 0.0
    return clipped


def _select_charge_slots_in_window(
    start_energy_kwh: float,
    target_energy_kwh: float,
    win_start: int,
    win_end: int,
    current_slot: int,
    load_15m_kwh: list[float],
    pv_15m_kwh: list[float],
    battery_capacity_kwh: float,
    min_soc_kwh: float,
    charge_kwh_per_slot: float,
) -> set[int]:
    """Select the minimal set of 15-min slots inside [win_start, win_end) to reach target_energy_kwh."""
    if target_energy_kwh <= min_soc_kwh or charge_kwh_per_slot <= 0 or win_start >= win_end:
        return set()

    sim_start = max(win_start, min(win_end, current_slot))
    max_k = win_end - sim_start

    if current_slot < win_end:
        chosen_k = max_k
        for k in range(0, max_k + 1):
            soc = start_energy_kwh
            for s in range(sim_start, win_end):
                if s < sim_start + k:
                    soc = min(battery_capacity_kwh, soc + charge_kwh_per_slot)
                else:
                    net = pv_15m_kwh[s] - load_15m_kwh[s]
                    if net >= 0:
                        soc = min(battery_capacity_kwh, soc + net)
                    else:
                        soc = max(min_soc_kwh, soc + net)
            if soc >= target_energy_kwh - 1e-6 or soc >= battery_capacity_kwh - 1e-6:
                chosen_k = k
                break

        if current_slot <= win_start:
            return set(range(win_start, win_start + chosen_k))

        baseline_needed = max(0.0, target_energy_kwh - min_soc_kwh)
        baseline_k = min(win_end - win_start, math.ceil(baseline_needed / charge_kwh_per_slot))
        past_slots = set(range(win_start, min(current_slot, win_start + baseline_k)))
        future_slots = set(range(current_slot, current_slot + chosen_k))
        return past_slots | future_slots

    chosen_k = win_end - win_start
    for k in range(0, (win_end - win_start) + 1):
        soc = min_soc_kwh
        for s in range(win_start, win_end):
            if s < win_start + k:
                soc = min(battery_capacity_kwh, soc + charge_kwh_per_slot)
            else:
                net = pv_15m_kwh[s] - load_15m_kwh[s]
                if net >= 0:
                    soc = min(battery_capacity_kwh, soc + net)
                else:
                    soc = max(min_soc_kwh, soc + net)
        if soc >= target_energy_kwh - 1e-6 or soc >= battery_capacity_kwh - 1e-6:
            chosen_k = k
            break
    return set(range(win_start, win_start + chosen_k))


def generate_g12w_self_use_schedule(
    predicted_pv_kwh: list[float],
    current_soc: float,
    config: OptimizerConfig,
    now: datetime,
) -> list[dict[str, Any]]:
    """Generate a 96-slot tariff-aware Disable-Selling schedule."""
    import_limit_w = int(config.import_limit_w)
    morning_charge_kw = round(float(config.morning_charge_kw), 3)
    afternoon_charge_kw = round(float(config.afternoon_charge_kw), 3)
    profile = get_tariff_profile(config.tariff_type)

    # All-day off-peak days (e.g. Sat/Sun for G12w, Sun for G12n, all days for G11) -> Self Use
    if now.weekday() in profile["cheap_weekdays"]:
        return [
            {
                "mode": MODE_SELF_USE,
                "min_soc": config.min_soc_pct,
                "export_limit_w": 0,
                "import_limit_w": import_limit_w,
                "force_charge_kw": morning_charge_kw,
            }
            for _ in range(SLOTS_PER_DAY)
        ]

    hourly_load_kw = get_seasonal_hourly_load_kw(now.month)
    load_15m_kwh: list[float] = []
    for kw in hourly_load_kw:
        load_15m_kwh.extend([kw / 4.0] * 4)

    pv_15m_kwh = (
        list(predicted_pv_kwh)
        if predicted_pv_kwh and len(predicted_pv_kwh) == SLOTS_PER_DAY
        else [0.0] * SLOTS_PER_DAY
    )

    cap = max(1.0, float(config.battery_capacity_kwh))
    min_soc_kwh = cap * (config.min_soc_pct / 100.0)
    reserve_kwh = cap * (config.safety_reserve_pct / 100.0)
    current_energy_kwh = max(min_soc_kwh, min(cap, cap * (current_soc / 100.0)))
    current_slot = now.hour * 4 + (now.minute // 15)

    m_start_h = (
        int(config.morning_start_hour)
        if config.morning_start_hour is not None
        else int(profile["morning_start_hour"])
    )
    m_end_h = (
        int(config.morning_end_hour)
        if config.morning_end_hour is not None
        else int(profile["morning_end_hour"])
    )
    morning_start = max(0, min(23, m_start_h)) * 4
    morning_end = max(morning_start, min(24, m_end_h) * 4)

    has_afternoon = (
        profile["afternoon_start_hour"] is not None
        and profile["afternoon_end_hour"] is not None
    )
    midday_start = int(profile["afternoon_start_hour"]) * 4 if has_afternoon else 22 * 4
    midday_end = int(profile["afternoon_end_hour"]) * 4 if has_afternoon else 22 * 4
    morning_peak_end = midday_start
    evening_peak_end = 22 * 4

    morning_kwh_per_slot = morning_charge_kw * 0.25
    afternoon_kwh_per_slot = afternoon_charge_kw * 0.25

    # 1. Morning / night cheap window (auto-configured from tariff)
    morning_deficit = _max_cumulative_deficit(load_15m_kwh, pv_15m_kwh, morning_end, morning_peak_end)
    full_day_deficit = _max_cumulative_deficit(load_15m_kwh, pv_15m_kwh, morning_end, evening_peak_end)
    clipped_if_full = _calc_morning_clipped_kwh(load_15m_kwh, pv_15m_kwh, morning_end, morning_peak_end, cap)

    min_required_at_06 = min(cap, reserve_kwh + morning_deficit)
    desired_for_day = min(cap, reserve_kwh + full_day_deficit)
    max_non_clipping_at_06 = max(min_soc_kwh, cap - clipped_if_full)
    target_energy_at_06 = max(min_required_at_06, min(desired_for_day, max_non_clipping_at_06))

    if current_slot < morning_start:
        est_energy_morning = current_energy_kwh
        for s in range(current_slot, morning_start):
            net = pv_15m_kwh[s] - load_15m_kwh[s]
            est_energy_morning = (
                min(cap, est_energy_morning + net) if net >= 0 else max(min_soc_kwh, est_energy_morning + net)
            )
    else:
        est_energy_morning = current_energy_kwh

    morning_charge_slots = _select_charge_slots_in_window(
        start_energy_kwh=est_energy_morning,
        target_energy_kwh=target_energy_at_06,
        win_start=morning_start,
        win_end=morning_end,
        current_slot=current_slot,
        load_15m_kwh=load_15m_kwh,
        pv_15m_kwh=pv_15m_kwh,
        battery_capacity_kwh=cap,
        min_soc_kwh=min_soc_kwh,
        charge_kwh_per_slot=morning_kwh_per_slot,
    )

    # 2. Afternoon cheap window (when supported by tariff, e.g. 13:00-15:00 for G12w/G12)
    midday_charge_slots: set[int] = set()
    if has_afternoon and midday_end > midday_start:
        evening_deficit = _max_cumulative_deficit(load_15m_kwh, pv_15m_kwh, midday_end, evening_peak_end)
        target_energy_at_15 = min(cap, reserve_kwh + evening_deficit)

        if current_slot < midday_start:
            est_energy_at_13 = current_energy_kwh
            for s in range(current_slot, midday_start):
                if s in morning_charge_slots:
                    est_energy_at_13 = min(cap, est_energy_at_13 + morning_kwh_per_slot)
                else:
                    net = pv_15m_kwh[s] - load_15m_kwh[s]
                    est_energy_at_13 = (
                        min(cap, est_energy_at_13 + net) if net >= 0 else max(min_soc_kwh, est_energy_at_13 + net)
                    )
        elif current_slot < midday_end:
            est_energy_at_13 = current_energy_kwh
        else:
            est_energy_at_13 = min_soc_kwh
            for s in range(morning_start, midday_start):
                if s in morning_charge_slots:
                    est_energy_at_13 = min(cap, est_energy_at_13 + morning_kwh_per_slot)
                else:
                    net = pv_15m_kwh[s] - load_15m_kwh[s]
                    est_energy_at_13 = (
                        min(cap, est_energy_at_13 + net) if net >= 0 else max(min_soc_kwh, est_energy_at_13 + net)
                    )

        midday_eval_slot = current_slot if current_slot < midday_end else midday_start
        midday_charge_slots = _select_charge_slots_in_window(
            start_energy_kwh=est_energy_at_13,
            target_energy_kwh=target_energy_at_15,
            win_start=midday_start,
            win_end=midday_end,
            current_slot=midday_eval_slot,
            load_15m_kwh=load_15m_kwh,
            pv_15m_kwh=pv_15m_kwh,
            battery_capacity_kwh=cap,
            min_soc_kwh=min_soc_kwh,
            charge_kwh_per_slot=afternoon_kwh_per_slot,
        )

    charge_slots = morning_charge_slots | midday_charge_slots
    schedule: list[dict[str, Any]] = []
    for i in range(SLOTS_PER_DAY):
        mode = MODE_FORCE_CHARGE if i in charge_slots else MODE_SELF_USE
        slot_charge_kw = afternoon_charge_kw if i in midday_charge_slots else morning_charge_kw
        schedule.append(
            {
                "mode": mode,
                "min_soc": config.min_soc_pct,
                "export_limit_w": 0,
                "import_limit_w": import_limit_w,
                "force_charge_kw": slot_charge_kw,
            }
        )
    return schedule


def generate_rce_arbitrage_schedule(
    prices_15m: list[float],
    predicted_pv_kwh: list[float],
    total_pv_today: float,
    total_pv_tomorrow: float,
    config: OptimizerConfig,
) -> list[dict[str, Any]]:
    """Generate a 96-slot RCE Market Arbitrage schedule (Strategy V19 PV-Aware)."""
    negatives = [i for i, p in enumerate(prices_15m) if p < 0]
    first_neg = negatives[0] if negatives else -1
    weather_lock = total_pv_today > config.battery_capacity_kwh

    if total_pv_tomorrow > 60.0:
        wake_up_target = 15
    elif total_pv_tomorrow < 20.0:
        wake_up_target = 30
    else:
        wake_up_target = 20

    night_buffer = int(wake_up_target + config.dynamic_night_pct)

    midday_slots = list(range(10 * 4, 14 * 4))
    midday_prices = [prices_15m[s] for s in midday_slots if s < len(prices_15m)]
    midday_avg = sum(midday_prices) / len(midday_prices) if midday_prices else 100.0

    morning_peak_limit = 4
    solar_export_min = 250.0
    evening_floor = max(midday_avg * 1.2, 150.0)

    morning_indices = list(range(7 * 4, 10 * 4))
    morning_candidates = [i for i in morning_indices if prices_15m[i] > 200.0]
    top_morning_peaks = set(
        sorted(morning_candidates, key=lambda x: prices_15m[x], reverse=True)[:morning_peak_limit]
    )

    max_discharge_kwh_block = max(0.5, (config.export_limit_w / 1000.0) * 0.25)
    usable_evening_kwh = config.battery_capacity_kwh * (1.0 - night_buffer / 100.0)
    max_evening_blocks = max(2, int(usable_evening_kwh / max_discharge_kwh_block))

    evening_indices = list(range(17 * 4, 23 * 4))
    evening_candidates = [
        i for i in evening_indices if prices_15m[i] > evening_floor and i not in negatives
    ]
    top_evening = set(
        sorted(evening_candidates, key=lambda x: prices_15m[x], reverse=True)[:max_evening_blocks]
    )

    schedule: list[dict[str, Any]] = []
    for i in range(SLOTS_PER_DAY):
        mode = MODE_SELF_USE
        export_limit = int(config.export_limit_w)
        target_soc = config.min_soc_pct

        if weather_lock and (7 * 4 <= i < 10 * 4):
            if i in top_morning_peaks:
                mode = MODE_FORCE_DISCHARGE
                target_soc = wake_up_target
            elif prices_15m[i] > solar_export_min and predicted_pv_kwh[i] > 0.1:
                mode = MODE_FORCE_DISCHARGE
                target_soc = wake_up_target
            elif negatives and i < first_neg:
                mode = MODE_FORCE_DISCHARGE
                target_soc = wake_up_target

        if i in top_evening:
            mode = MODE_FORCE_DISCHARGE
            target_soc = night_buffer

        if prices_15m[i] <= 10.0:
            export_limit = 0

        schedule.append(
            {
                "mode": mode,
                "min_soc": target_soc,
                "export_limit_w": export_limit,
                "import_limit_w": int(config.import_limit_w),
                "force_charge_kw": round(float(config.morning_charge_kw), 3),
            }
        )

    return schedule


def build_full_and_compressed_schedule(
    decisions: list[dict[str, Any]],
    prices_15m: list[float],
    predicted_pv_kwh: list[float],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Combine strategy decisions with prices & PV metadata and build compressed blocks."""
    times_15m = build_time_labels()
    schedule: list[dict[str, Any]] = []
    for i, t_str in enumerate(times_15m):
        d = decisions[i]
        schedule.append(
            {
                "time": t_str,
                "price_pln_mwh": round(float(prices_15m[i]), 2) if i < len(prices_15m) else 0.0,
                "expected_pv_kw": round(float(predicted_pv_kwh[i]), 3) if i < len(predicted_pv_kwh) else 0.0,
                "mode": d["mode"],
                "min_soc": int(d["min_soc"]),
                "export_limit_w": int(d["export_limit_w"]),
                "import_limit_w": int(d["import_limit_w"]),
                "force_charge_kw": round(float(d["force_charge_kw"]), 3),
            }
        )

    compressed: list[dict[str, Any]] = []
    curr: dict[str, Any] | None = None

    def _finalize(block: dict[str, Any]) -> dict[str, Any]:
        p_min = round(block["price_min"], 2)
        p_max = round(block["price_max"], 2)
        return {
            "start": block["start"],
            "end": block["end"],
            "time": f"{block['start']} - {add_15m(block['end'])}",
            "mode": block["mode"],
            "min_soc": block["min_soc"],
            "export_limit_w": block["export_limit_w"],
            "import_limit_w": block["import_limit_w"],
            "force_charge_kw": block["force_charge_kw"],
            "price_min": p_min,
            "price_max": p_max,
            "price_pln_mwh": p_min if p_min == p_max else f"{p_min} to {p_max}",
            "expected_pv_kw": round(block["expected_pv_kw"], 2),
        }

    for item in schedule:
        if curr is None:
            curr = {
                "start": item["time"],
                "end": item["time"],
                "mode": item["mode"],
                "min_soc": item["min_soc"],
                "export_limit_w": item["export_limit_w"],
                "import_limit_w": item["import_limit_w"],
                "force_charge_kw": item["force_charge_kw"],
                "price_min": item["price_pln_mwh"],
                "price_max": item["price_pln_mwh"],
                "expected_pv_kw": item["expected_pv_kw"],
            }
        elif (
            item["mode"] == curr["mode"]
            and item["min_soc"] == curr["min_soc"]
            and item["export_limit_w"] == curr["export_limit_w"]
            and item["import_limit_w"] == curr["import_limit_w"]
            and item["force_charge_kw"] == curr["force_charge_kw"]
        ):
            curr["end"] = item["time"]
            curr["price_min"] = min(curr["price_min"], item["price_pln_mwh"])
            curr["price_max"] = max(curr["price_max"], item["price_pln_mwh"])
            curr["expected_pv_kw"] += item["expected_pv_kw"]
        else:
            compressed.append(_finalize(curr))
            curr = {
                "start": item["time"],
                "end": item["time"],
                "mode": item["mode"],
                "min_soc": item["min_soc"],
                "export_limit_w": item["export_limit_w"],
                "import_limit_w": item["import_limit_w"],
                "force_charge_kw": item["force_charge_kw"],
                "price_min": item["price_pln_mwh"],
                "price_max": item["price_pln_mwh"],
                "expected_pv_kw": item["expected_pv_kw"],
            }

    if curr is not None:
        compressed.append(_finalize(curr))

    return schedule, compressed
