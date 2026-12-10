"""Unit tests for the pure-Python energy schedule optimizer."""

from datetime import datetime

from custom_components.foxess_smort_energy_manager.const import (
    MODE_FORCE_CHARGE,
    MODE_FORCE_DISCHARGE,
    MODE_SELF_USE,
    TARIFF_G11,
    TARIFF_G12,
    TARIFF_G12N,
    TARIFF_G12W,
)
from custom_components.foxess_smort_energy_manager.optimizer import (
    SLOTS_PER_DAY,
    OptimizerConfig,
    add_15m,
    build_full_and_compressed_schedule,
    generate_g12w_self_use_schedule,
    generate_rce_arbitrage_schedule,
    get_seasonal_hourly_load_kw,
)


def test_add_15m_rollover_and_midnight_cap():
    assert add_15m("03:00") == "03:15"
    assert add_15m("03:45") == "04:00"
    assert add_15m("23:45") == "23:59"


def test_seasonal_load_winter_exceeds_summer():
    winter_daily = sum(get_seasonal_hourly_load_kw(1))
    summer_daily = sum(get_seasonal_hourly_load_kw(7))
    assert winter_daily > 45.0
    assert summer_daily < 20.0
    assert winter_daily > summer_daily


def test_g12w_weekend_is_all_self_use_zero_export():
    saturday = datetime(2026, 1, 17, 10, 0)  # Saturday
    cfg = OptimizerConfig(import_limit_w=25000, morning_charge_kw=8.0, afternoon_charge_kw=10.0)
    sched = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg, now=saturday)

    assert len(sched) == SLOTS_PER_DAY
    assert all(slot["mode"] == MODE_SELF_USE for slot in sched)
    assert all(slot["export_limit_w"] == 0 for slot in sched)
    assert all(slot["import_limit_w"] == 25000 for slot in sched)


def test_g12w_winter_weekday_uses_8kw_morning_and_10kw_afternoon():
    thursday = datetime(2026, 1, 15, 2, 0)  # Deep winter weekday before morning window
    cfg = OptimizerConfig(
        battery_capacity_kwh=20.0,
        import_limit_w=25000,
        morning_charge_kw=8.0,
        afternoon_charge_kw=10.0,
        morning_start_hour=3,
        morning_end_hour=6,
    )
    sched = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg, now=thursday)

    morning_slots = sched[3 * 4 : 6 * 4]
    afternoon_slots = sched[13 * 4 : 15 * 4]

    morning_fc = [s for s in morning_slots if s["mode"] == MODE_FORCE_CHARGE]
    afternoon_fc = [s for s in afternoon_slots if s["mode"] == MODE_FORCE_CHARGE]

    assert len(morning_fc) > 0
    assert len(afternoon_fc) > 0
    assert all(s["force_charge_kw"] == 8.0 for s in morning_fc)
    assert all(s["force_charge_kw"] == 10.0 for s in afternoon_fc)
    assert all(s["import_limit_w"] == 25000 for s in sched)
    assert all(s["export_limit_w"] == 0 for s in sched)


def test_g12w_sunny_summer_reduces_grid_charging():
    july_weekday = datetime(2026, 7, 15, 2, 0)
    # Strong sunny day (~55 kWh PV)
    sunny_pv = [1.5 if 7 * 4 <= i < 16 * 4 else 0.0 for i in range(SLOTS_PER_DAY)]
    cfg = OptimizerConfig(battery_capacity_kwh=20.0)

    sched = generate_g12w_self_use_schedule(sunny_pv, current_soc=60.0, config=cfg, now=july_weekday)
    afternoon_fc = [s for s in sched[13 * 4 : 15 * 4] if s["mode"] == MODE_FORCE_CHARGE]
    assert len(afternoon_fc) == 0


def test_rce_arbitrage_blocks_negative_prices_and_exports_at_peaks():
    prices = [300.0] * SLOTS_PER_DAY
    # Morning peak
    for i in range(8 * 4, 9 * 4):
        prices[i] = 750.0
    # Negative midday prices
    for i in range(12 * 4, 14 * 4):
        prices[i] = -50.0
    # Evening peak
    for i in range(19 * 4, 21 * 4):
        prices[i] = 950.0

    pv = [0.8 if 7 * 4 <= i < 16 * 4 else 0.0 for i in range(SLOTS_PER_DAY)]
    cfg = OptimizerConfig(battery_capacity_kwh=20.0, export_limit_w=9000, import_limit_w=25000)

    sched = generate_rce_arbitrage_schedule(
        prices_15m=prices,
        predicted_pv_kwh=pv,
        total_pv_today=sum(pv),
        total_pv_tomorrow=50.0,
        config=cfg,
    )

    # Negative prices must clamp export to 0 W
    for i in range(12 * 4, 14 * 4):
        assert sched[i]["export_limit_w"] == 0

    # Evening peak slots should Force Discharge
    evening_fd = [s for s in sched[19 * 4 : 21 * 4] if s["mode"] == MODE_FORCE_DISCHARGE]
    assert len(evening_fd) > 0
    assert all(s["export_limit_w"] == 9000 for s in evening_fd)


def test_build_full_and_compressed_schedule_merges_contiguous_blocks():
    decisions = [
        {
            "mode": MODE_FORCE_CHARGE if 12 <= i < 20 else MODE_SELF_USE,
            "min_soc": 10,
            "export_limit_w": 0,
            "import_limit_w": 25000,
            "force_charge_kw": 8.0,
        }
        for i in range(SLOTS_PER_DAY)
    ]
    prices = [200.0 + i for i in range(SLOTS_PER_DAY)]
    pv = [0.1] * SLOTS_PER_DAY

    full, compressed = build_full_and_compressed_schedule(decisions, prices, pv)
    assert len(full) == SLOTS_PER_DAY
    assert len(compressed) == 3
    assert compressed[0]["time"] == "00:00 - 03:00"
    assert compressed[1]["time"] == "03:00 - 05:00"
    assert compressed[1]["mode"] == MODE_FORCE_CHARGE
    assert compressed[2]["time"] == "05:00 - 23:59"


def test_g12_charges_on_saturday_unlike_g12w():
    saturday = datetime(2026, 1, 17, 2, 0)  # Winter Saturday
    cfg_g12 = OptimizerConfig(tariff_type=TARIFF_G12, battery_capacity_kwh=20.0)
    sched_g12 = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg_g12, now=saturday)

    assert any(s["mode"] == MODE_FORCE_CHARGE for s in sched_g12[3 * 4 : 6 * 4])
    assert any(s["mode"] == MODE_FORCE_CHARGE for s in sched_g12[13 * 4 : 15 * 4])


def test_g12n_charges_night_only_and_skips_sunday():
    thursday = datetime(2026, 1, 15, 0, 0)
    sunday = datetime(2026, 1, 18, 10, 0)
    cfg = OptimizerConfig(tariff_type=TARIFF_G12N, battery_capacity_kwh=20.0)

    sched_thu = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg, now=thursday)
    assert any(s["mode"] == MODE_FORCE_CHARGE for s in sched_thu[1 * 4 : 5 * 4])
    assert all(s["mode"] == MODE_SELF_USE for s in sched_thu[13 * 4 : 15 * 4])

    sched_sun = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg, now=sunday)
    assert all(s["mode"] == MODE_SELF_USE for s in sched_sun)


def test_g11_is_all_self_use_on_weekday():
    thursday = datetime(2026, 1, 15, 2, 0)
    cfg = OptimizerConfig(tariff_type=TARIFF_G11, battery_capacity_kwh=20.0)
    sched = generate_g12w_self_use_schedule([0.0] * SLOTS_PER_DAY, current_soc=10.0, config=cfg, now=thursday)

    assert all(s["mode"] == MODE_SELF_USE for s in sched)
    assert all(s["export_limit_w"] == 0 for s in sched)
