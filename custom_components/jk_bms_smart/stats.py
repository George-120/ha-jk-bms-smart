"""Day statistics per pack and for the whole bank (pure Python, unit tested).

Fed with every live-data frame. Keeps per day: charged / discharged kWh, peak power,
state-of-charge range, and remembers when a pack was last completely full.
"""

from __future__ import annotations

from typing import Any

KEEP_DAYS = 400
FULL_SOC = 99.5
EFFICIENCY_DAYS = 30
EFFICIENCY_MIN_KWH = 20.0


def empty_day() -> dict[str, Any]:
    return {"in": 0.0, "out": 0.0, "peak_in": 0.0, "peak_out": 0.0, "soc_min": None, "soc_max": None}


class DayStats:
    def __init__(self, data: dict[str, Any] | None = None) -> None:
        data = data or {}
        self.days: dict[str, dict[str, dict[str, Any]]] = data.get("days") or {}
        self.last_full: dict[str, float] = data.get("last_full") or {}
        self.since: dict[str, float] = data.get("since") or {}

    def _day(self, scope: str, day: str) -> dict[str, Any]:
        days = self.days.setdefault(scope, {})
        if day not in days:
            days[day] = empty_day()
            for old in sorted(days)[:-KEEP_DAYS]:
                del days[old]
        return days[day]

    def sample(self, scope: str, day: str, ts: float, *, power: float, soc: float | None, dt: float) -> None:
        d = self._day(scope, day)
        self.since.setdefault(scope, ts)
        if 0 < dt <= 120:
            kwh = power * dt / 3_600_000
            if kwh >= 0:
                d["in"] += kwh
            else:
                d["out"] -= kwh
        d["peak_in"] = max(d["peak_in"], power)
        d["peak_out"] = max(d["peak_out"], -power)
        if soc is not None:
            d["soc_min"] = soc if d["soc_min"] is None else min(d["soc_min"], soc)
            d["soc_max"] = soc if d["soc_max"] is None else max(d["soc_max"], soc)
            if soc >= FULL_SOC:
                self.last_full[scope] = ts

    def today(self, scope: str, day: str) -> dict[str, Any]:
        return self.days.get(scope, {}).get(day) or empty_day()

    def period(self, scope: str, days: int, until: str) -> dict[str, Any]:
        """Sum of the last ``days`` stored days up to and including ``until``."""
        have = self.days.get(scope, {})
        picked = [have[k] for k in sorted(have) if k <= until][-days:]
        mins = [d["soc_min"] for d in picked if d["soc_min"] is not None]
        maxs = [d["soc_max"] for d in picked if d["soc_max"] is not None]
        return {
            "days": len(picked),
            "in": sum(d["in"] for d in picked),
            "out": sum(d["out"] for d in picked),
            "peak_in": max((d["peak_in"] for d in picked), default=0.0),
            "peak_out": max((d["peak_out"] for d in picked), default=0.0),
            "soc_min": min(mins) if mins else None,
            "soc_max": max(maxs) if maxs else None,
        }

    def efficiency(self, scope: str, until: str) -> float | None:
        """Discharged / charged over the last 30 days, in %; None until there is enough data."""
        p = self.period(scope, EFFICIENCY_DAYS, until)
        if p["in"] < EFFICIENCY_MIN_KWH or p["out"] <= 0:
            return None
        return round(min(100.0, 100 * p["out"] / p["in"]), 1)

    def days_since_full(self, scope: str, now: float) -> float | None:
        """Days since the last full charge; counted from the first sample when never seen full."""
        start = self.last_full.get(scope) or self.since.get(scope)
        return None if start is None else max(0.0, (now - start) / 86400)

    def as_store(self) -> dict[str, Any]:
        return {"days": self.days, "last_full": self.last_full, "since": self.since}


def status_of(current: float | None, idle: float = 0.5) -> str | None:
    if current is None:
        return None
    if current > idle:
        return "charging"
    if current < -idle:
        return "discharging"
    return "idle"


def available_kwh(remaining_ah: float, full_ah: float, voltage: float, reserve_pct: float) -> float:
    """Energy above the reserve the user wants to keep."""
    return max(0.0, remaining_ah - full_ah * reserve_pct / 100) * voltage / 1000


def minutes_to_reserve(remaining_ah: float, full_ah: float, current: float, reserve_pct: float) -> int | None:
    spare = remaining_ah - full_ah * reserve_pct / 100
    if current >= -0.5 or spare <= 0:
        return None
    return round(spare / -current * 60)


def in_quiet_hours(minute_of_day: int, start: str, end: str) -> bool:
    """``start``/``end`` are "HH:MM[:SS]"; a window may cross midnight."""

    def minutes(v: str) -> int:
        h, m = str(v).split(":")[:2]
        return int(h) * 60 + int(m)

    try:
        a, b = minutes(start), minutes(end)
    except (ValueError, AttributeError):
        return False
    if a == b:
        return False
    return a <= minute_of_day < b if a < b else minute_of_day >= a or minute_of_day < b
