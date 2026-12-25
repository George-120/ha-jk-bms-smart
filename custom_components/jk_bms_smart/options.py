"""Notification / automation options: defaults, validation and the list of notify services."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from homeassistant.core import HomeAssistant

from .const import (
    DEFAULT_RESERVE_SOC,
    NOTIFY_DEFAULTS,
    NOTIFY_EVENTS,
    NUMBER_LIMITS,
    OPT_AUTO_BACKUP,
    OPT_FIRMWARE_CHECK,
    OPT_NOTIFY_EVENTS,
    OPT_NOTIFY_TARGETS,
    OPT_QUIET_END,
    OPT_QUIET_START,
    OPT_REPORT_TIME,
    OPT_RESERVE_SOC,
)

DEFAULTS: dict[str, Any] = {**NOTIFY_DEFAULTS, OPT_RESERVE_SOC: DEFAULT_RESERVE_SOC, OPT_AUTO_BACKUP: True, OPT_FIRMWARE_CHECK: True}
TIMES = (OPT_QUIET_START, OPT_QUIET_END, OPT_REPORT_TIME)


def current_options(options: Mapping[str, Any]) -> dict[str, Any]:
    return {key: options.get(key, default) for key, default in DEFAULTS.items()}


def notify_targets(hass: HomeAssistant) -> list[str]:
    """Notify services, phones first."""
    services = hass.services.async_services_for_domain("notify")
    targets = [s for s in services if s not in ("notify", "persistent_notification", "send_message")]
    return sorted(targets, key=lambda s: (not s.startswith("mobile_app_"), s))


def clean_options(raw: Mapping[str, Any]) -> dict[str, Any]:
    """Check values coming from the settings card; raises ValueError."""
    out: dict[str, Any] = {}
    for key, value in raw.items():
        if key not in DEFAULTS:
            raise ValueError(f"Unknown option {key}")
        if key in (OPT_NOTIFY_TARGETS, OPT_NOTIFY_EVENTS):
            if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                raise ValueError(f"{key} must be a list")
            if key == OPT_NOTIFY_EVENTS and any(v not in NOTIFY_EVENTS for v in value):
                raise ValueError("Unknown event")
        elif key in TIMES:
            if not isinstance(value, str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d(:[0-5]\d)?", value):
                raise ValueError(f"{key} must be a time")
        elif key in NUMBER_LIMITS:
            low, high, _step, _unit = NUMBER_LIMITS[key]
            try:
                value = float(value)
            except (TypeError, ValueError) as err:
                raise ValueError(f"{key} must be a number") from err
            if not low <= value <= high:
                raise ValueError(f"{key} must be between {low} and {high}")
            if value.is_integer():
                value = int(value)
        elif not isinstance(value, bool):
            raise ValueError(f"{key} must be on or off")
        out[key] = value
    return out
