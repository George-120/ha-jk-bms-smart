"""1.4: day statistics, quiet hours and time to reserve."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "custom_components" / "jk_bms_smart"))

import stats as st  # noqa: E402


def test_day_energy_peaks_and_full():
    s = st.DayStats()
    s.sample("bank", "2026-12-25", 1000, power=3600, soc=50, dt=100)
    s.sample("bank", "2026-12-25", 1100, power=-1800, soc=100, dt=100)
    s.sample("bank", "2026-12-25", 9999, power=5000, soc=40, dt=999)  # gap: no energy
    d = s.today("bank", "2026-12-25")
    assert round(d["in"], 3) == 0.1 and round(d["out"], 3) == 0.05
    assert (d["peak_in"], d["peak_out"], d["soc_min"], d["soc_max"]) == (5000, 1800, 40, 100)
    assert s.days_since_full("bank", 1100 + 86400) == 1
    assert st.DayStats(s.as_store()).today("bank", "2026-12-25") == d


def test_quiet_hours_cross_midnight():
    assert st.in_quiet_hours(23 * 60, "22:00", "07:00")
    assert st.in_quiet_hours(6 * 60, "22:00:00", "07:00:00")
    assert not st.in_quiet_hours(12 * 60, "22:00", "07:00")
    assert not st.in_quiet_hours(12 * 60, "bad", "07:00")


def test_reserve():
    assert st.minutes_to_reserve(150, 300, -60, 10) == 120
    assert st.minutes_to_reserve(150, 300, 20, 10) is None
    assert round(st.available_kwh(150, 300, 52, 10), 2) == 6.24
