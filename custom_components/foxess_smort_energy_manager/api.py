"""Async API clients for Open-Meteo solar forecast and PSE RCE energy prices."""

from __future__ import annotations

import logging
import urllib.parse
from datetime import datetime
from typing import Any

import aiohttp

from .optimizer import SLOTS_PER_DAY, build_time_labels

_LOGGER = logging.getLogger(__name__)


async def async_fetch_openmeteo_forecast(
    session: aiohttp.ClientSession,
    latitude: float,
    longitude: float,
    pv_peak_kwp: float,
    timezone_name: str = "auto",
) -> tuple[list[float], float]:
    """Fetch 2-day hourly radiation forecast and return (today_96_kwh, tomorrow_total_kwh)."""
    tz_encoded = urllib.parse.quote(timezone_name)
    url = (
        "https://api.open-meteo.com/v1/forecast?"
        f"latitude={latitude:.4f}&longitude={longitude:.4f}&"
        "hourly=cloudcover,direct_radiation,diffuse_radiation&"
        "models=icon_eu&"
        f"timezone={tz_encoded}&"
        "forecast_days=2"
    )
    try:
        async with session.get(
            url,
            headers={"User-Agent": "FoxESSSmortEnergyManager/0.1"},
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            if resp.status != 200:
                _LOGGER.warning("Open-Meteo returned HTTP %s", resp.status)
                return [0.0] * SLOTS_PER_DAY, 0.0
            weather: dict[str, Any] = await resp.json()
    except Exception as err:  # pylint: disable=broad-except
        _LOGGER.warning("Failed to fetch Open-Meteo forecast: %s", err)
        return [0.0] * SLOTS_PER_DAY, 0.0

    hourly = weather.get("hourly") or {}
    dir_r = hourly.get("direct_radiation") or []
    diff_r = hourly.get("diffuse_radiation") or []

    predicted_pv_kwh: list[float] = []
    for i in range(24):
        direct = float(dir_r[i]) if i < len(dir_r) and dir_r[i] is not None else 0.0
        diffuse = float(diff_r[i]) if i < len(diff_r) and diff_r[i] is not None else 0.0
        kw_hr = (direct + diffuse) / 1000.0 * pv_peak_kwp
        predicted_pv_kwh.extend([kw_hr / 4.0] * 4)

    total_pv_tomorrow = 0.0
    for i in range(24, 48):
        if i < len(dir_r) and i < len(diff_r):
            direct = float(dir_r[i]) if dir_r[i] is not None else 0.0
            diffuse = float(diff_r[i]) if diff_r[i] is not None else 0.0
            total_pv_tomorrow += (direct + diffuse) / 1000.0 * pv_peak_kwp

    return predicted_pv_kwh, round(total_pv_tomorrow, 2)


async def async_fetch_rce_prices(
    session: aiohttp.ClientSession,
    target_date: datetime,
) -> tuple[list[float], bool]:
    """Fetch 15-minute RCE prices (PLN/MWh) for target_date from PSE API."""
    date_str = target_date.strftime("%Y-%m-%d")
    query = urllib.parse.quote(f"business_date eq '{date_str}'")
    url = f"https://api.raporty.pse.pl/api/rce-pln?$filter={query}"

    try:
        async with session.get(
            url,
            headers={"User-Agent": "FoxESSSmortEnergyManager/0.1"},
            timeout=aiohttp.ClientTimeout(total=10),
        ) as resp:
            if resp.status != 200:
                _LOGGER.warning("PSE RCE API returned HTTP %s", resp.status)
                return [0.0] * SLOTS_PER_DAY, False
            data: dict[str, Any] = await resp.json()
            records = data.get("value") or []
    except Exception as err:  # pylint: disable=broad-except
        _LOGGER.warning("Failed to fetch PSE RCE prices: %s", err)
        return [0.0] * SLOTS_PER_DAY, False

    if not records:
        return [0.0] * SLOTS_PER_DAY, False

    prices_map: dict[str, float] = {}
    for rec in records:
        start_time = str(rec.get("period", "00:00"))[0:5]
        try:
            prices_map[start_time] = float(rec["rce_pln"])
        except (KeyError, TypeError, ValueError):
            continue

    times_15m = build_time_labels()
    return [prices_map.get(t, 0.0) for t in times_15m], True
