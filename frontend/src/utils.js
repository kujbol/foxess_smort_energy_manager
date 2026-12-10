/**
 * Pure formatting and tariff utility helpers for FoxESS Smort Energy Card.
 */

import { MODE_THEMES } from "./constants.js";

export function getModeTheme(mode) {
  return MODE_THEMES[mode] || MODE_THEMES["Self Use"];
}

export function getCurrentSlotIndex(date = new Date()) {
  return date.getHours() * 4 + Math.floor(date.getMinutes() / 15);
}

export function isG12wCheapSlot(slotIndex, date = new Date()) {
  const day = date.getDay(); // 0 = Sun, 6 = Sat
  if (day === 0 || day === 6) return true;
  const hour = Math.floor(slotIndex / 4);
  return hour < 6 || hour >= 22 || (hour >= 13 && hour < 15);
}

export function getBatteryColor(soc) {
  if (soc == null || Number.isNaN(Number(soc))) return "#94a3b8";
  const val = Number(soc);
  if (val >= 60) return "#10b981";
  if (val >= 25) return "#f59e0b";
  return "#ef4444";
}

export function formatNumber(val, decimals = 1, fallback = "—") {
  if (val === null || val === undefined || val === "" || val === "unknown" || val === "unavailable") {
    return fallback;
  }
  const n = Number(val);
  if (Number.isNaN(n)) return fallback;
  return n.toFixed(decimals);
}

export function formatWatts(watts) {
  if (watts === null || watts === undefined || Number.isNaN(Number(watts))) return "—";
  const w = Math.round(Number(watts));
  if (w === 0) return "0 W";
  if (Math.abs(w) >= 1000 && w % 100 === 0) {
    return `${(w / 1000).toFixed(w % 1000 === 0 ? 0 : 1)} kW`;
  }
  return `${w} W`;
}

export function formatGeneratedTime(isoStr) {
  if (!isoStr) return "—";
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return "—";
  return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false });
}

export function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

export function readNumericState(hass, entityId, fallback = null) {
  if (!hass || !hass.states || !entityId) return fallback;
  const st = hass.states[entityId];
  if (!st || st.state === "unknown" || st.state === "unavailable") return fallback;
  const num = Number(st.state);
  return Number.isNaN(num) ? fallback : num;
}
