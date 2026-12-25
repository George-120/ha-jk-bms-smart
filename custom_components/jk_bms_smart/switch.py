"""Switches: notification / automation options, plus the BMS MOS switches when changes are switched on."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import JkBmsConfigEntry
from .const import (
    OPT_AUTO_BACKUP,
    OPT_CRITICAL_PUSH,
    OPT_DAILY_REPORT,
    OPT_FIRMWARE_CHECK,
    OPT_NOTIFY_ENABLED,
    OPT_QUIET,
    OPT_WEEKLY_REPORT,
)
from .entity import JkEntity
from .manager import JkBmsManager
from .options import current_options

SWITCHES = {
    "charge_switch": "mdi:battery-arrow-up",
    "discharge_switch": "mdi:battery-arrow-down",
    "balance_switch": "mdi:scale-balance",
}


OPTION_SWITCHES = {
    OPT_NOTIFY_ENABLED: "mdi:bell-outline",
    OPT_QUIET: "mdi:weather-night",
    OPT_CRITICAL_PUSH: "mdi:bell-alert-outline",
    OPT_DAILY_REPORT: "mdi:file-chart-outline",
    OPT_WEEKLY_REPORT: "mdi:calendar-week",
    OPT_AUTO_BACKUP: "mdi:content-save-clock-outline",
    OPT_FIRMWARE_CHECK: "mdi:update",
}


async def async_setup_entry(hass: HomeAssistant, entry: JkBmsConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    manager = entry.runtime_data
    async_add_entities(JkOptionSwitch(manager, key, icon) for key, icon in OPTION_SWITCHES.items())
    if not manager.allow_changes:
        return
    async_add_entities(JkSwitch(manager, unit.address, key, icon) for unit in manager.units for key, icon in SWITCHES.items())


class JkSwitch(JkEntity, SwitchEntity):
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, manager: JkBmsManager, address: int, key: str, icon: str) -> None:
        super().__init__(manager, key, address)
        self._attr_icon = icon

    @property
    def available(self) -> bool:
        state = self.manager.state(self.address)
        return super().available and bool(state and state.settings)

    @property
    def is_on(self) -> bool | None:
        state = self.manager.state(self.address)
        return getattr(state.settings, self.key) if state and state.settings else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.manager.async_write(self.address, self.key, 1)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.manager.async_write(self.address, self.key, 0)


class JkOptionSwitch(JkEntity, SwitchEntity):
    """A setting of the integration itself (not of the BMS)."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, manager: JkBmsManager, key: str, icon: str) -> None:
        super().__init__(manager, key, None)
        self._attr_icon = icon

    @property
    def available(self) -> bool:
        return True

    @property
    def is_on(self) -> bool:
        return bool(current_options(self.manager.entry.options)[self.key])

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.manager.set_option(self.key, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.manager.set_option(self.key, False)
