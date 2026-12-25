"""Buttons: test message, reports, backups, firmware check, quiet, statistics."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import JkBmsConfigEntry
from .entity import JkEntity
from .manager import JkBmsManager


@dataclass(frozen=True, kw_only=True)
class JkButtonDescription(ButtonEntityDescription):
    press: Callable[[JkBmsManager, int | None], Awaitable[None]]


async def _test(m: JkBmsManager, _a: int | None) -> None:
    if not m.alerts.test():
        raise HomeAssistantError("No notify service chosen yet (Configure → Notifications)")


async def _report(m: JkBmsManager, _a: int | None) -> None:
    m.alerts.send_report(1)


async def _week(m: JkBmsManager, _a: int | None) -> None:
    m.alerts.send_report(7)


async def _mute(m: JkBmsManager, _a: int | None) -> None:
    m.alerts.mute(8)


async def _unmute(m: JkBmsManager, _a: int | None) -> None:
    m.alerts.mute(0)


async def _backup_all(m: JkBmsManager, _a: int | None) -> None:
    errors = []
    for unit in m.units:
        try:
            await m.async_backup(unit.address)
        except HomeAssistantError as err:
            errors.append(str(err))
    if errors and len(errors) == len(m.units):
        raise HomeAssistantError("; ".join(errors))


async def _backup(m: JkBmsManager, a: int | None) -> None:
    await m.async_backup(a)


async def _firmware(m: JkBmsManager, _a: int | None) -> None:
    await m.async_check_firmware()


async def _info(m: JkBmsManager, _a: int | None) -> None:
    m.hass.async_create_background_task(m.bus.fetch_info(force=True), "jk_bms_smart device info")


async def _reset(m: JkBmsManager, a: int | None) -> None:
    m.health.reset(a)


D = JkButtonDescription
DIAG = EntityCategory.DIAGNOSTIC
BANK_BUTTONS = (
    D(key="test_notification", icon="mdi:bell-ring-outline", press=_test),
    D(key="report_day", icon="mdi:file-chart-outline", press=_report),
    D(key="report_week", icon="mdi:calendar-week", press=_week),
    D(key="mute_8h", icon="mdi:bell-sleep-outline", press=_mute),
    D(key="unmute", icon="mdi:bell-outline", press=_unmute),
    D(key="backup_all", icon="mdi:content-save-all-outline", press=_backup_all),
    D(key="check_firmware", icon="mdi:update", entity_category=DIAG, press=_firmware),
    D(key="refresh_info", icon="mdi:card-search-outline", entity_category=DIAG, press=_info),
)
UNIT_BUTTONS = (
    D(key="backup", icon="mdi:content-save-outline", press=_backup),
    D(key="reset_statistics", icon="mdi:restart", entity_category=DIAG, press=_reset),
)


async def async_setup_entry(hass: HomeAssistant, entry: JkBmsConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    manager = entry.runtime_data
    entities = [JkButton(manager, d, None) for d in BANK_BUTTONS]
    entities += [JkButton(manager, d, u.address) for u in manager.units for d in UNIT_BUTTONS]
    async_add_entities(entities)


class JkButton(JkEntity, ButtonEntity):
    entity_description: JkButtonDescription

    def __init__(self, manager: JkBmsManager, description: JkButtonDescription, address: int | None) -> None:
        super().__init__(manager, description.key, address)
        self.entity_description = description

    @property
    def available(self) -> bool:
        # bank buttons (messages, firmware list) also work while the packs are silent
        return True if self.address is None else super().available

    async def async_press(self) -> None:
        await self.entity_description.press(self.manager, self.address)
