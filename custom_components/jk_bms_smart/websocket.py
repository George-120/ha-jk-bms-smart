"""Websocket commands for the cards: pack health history and the list of settings backups."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import (
    DOMAIN,
    NOTIFY_EVENTS,
    NUMBER_LIMITS,
)
from .options import clean_options, current_options, notify_targets


def _resolve(hass: HomeAssistant, entity_id: str):  # noqa: ANN202
    ent = er.async_get(hass).async_get(entity_id)
    if ent is None or ent.platform != DOMAIN:
        return None, None
    entry = hass.config_entries.async_get_entry(ent.config_entry_id)
    manager = getattr(entry, "runtime_data", None) if entry else None
    if manager is None:
        return None, None
    rest = ent.unique_id[len(entry.entry_id) + 1 :]
    return manager, None if rest.startswith("bank_") else int(rest.split("_", 1)[0])


@callback
def async_register_websocket(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_health)
    websocket_api.async_register_command(hass, ws_backups)
    websocket_api.async_register_command(hass, ws_notify_get)
    websocket_api.async_register_command(hass, ws_notify_set)
    websocket_api.async_register_command(hass, ws_notify_action)


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/health", vol.Required("entity_id"): str, vol.Optional("days", default=90): vol.All(int, vol.Range(1, 400))}
)
@callback
def ws_health(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    manager, address = _resolve(hass, msg["entity_id"])
    if manager is None:
        connection.send_error(msg["id"], "not_found", "Not a JK BMS Smart entity")
        return
    units = [u for u in manager.units if address is None or u.address == address]
    connection.send_result(msg["id"], {"packs": [
        {"address": u.address, "name": u.name, "entity": manager.own_entities.get(f"{u.address}:soc"),
         "weak": manager.health.weak_cell(u.address), "days": manager.health.history(u.address, msg["days"])}
        for u in units
    ]})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/backups", vol.Required("entity_id"): str})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_backups(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    manager, _address = _resolve(hass, msg["entity_id"])
    if manager is None:
        connection.send_error(msg["id"], "not_found", "Not a JK BMS Smart entity")
        return
    connection.send_result(msg["id"], {"backups": await manager.async_list_backups()})


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/notify_get", vol.Required("entity_id"): str})
@websocket_api.require_admin
@callback
def ws_notify_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    manager, _address = _resolve(hass, msg["entity_id"])
    if manager is None:
        connection.send_error(msg["id"], "not_found", "Not a JK BMS Smart entity")
        return
    alerts = manager.alerts
    connection.send_result(msg["id"], {
        "options": current_options(manager.entry.options),
        "limits": NUMBER_LIMITS,
        "events": list(NOTIFY_EVENTS),
        "targets": notify_targets(hass),
        "log": alerts.log[-30:][::-1],
        "active": alerts.active(),
        "mute_until": alerts.mute_until if alerts.muted else 0,
        "quiet_now": alerts.quiet_now(),
    })


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/notify_set", vol.Required("entity_id"): str, vol.Required("options"): dict}
)
@websocket_api.require_admin
@callback
def ws_notify_set(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    manager, _address = _resolve(hass, msg["entity_id"])
    if manager is None:
        connection.send_error(msg["id"], "not_found", "Not a JK BMS Smart entity")
        return
    try:
        changes = clean_options(msg["options"])
    except ValueError as err:
        connection.send_error(msg["id"], "invalid", str(err))
        return
    for key, value in changes.items():
        manager.set_option(key, value)
    connection.send_result(msg["id"], {"options": current_options({**manager.entry.options, **changes})})


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/notify_action", vol.Required("entity_id"): str,
     vol.Required("action"): vol.In(["test", "report_day", "report_week", "mute", "unmute"])}
)
@websocket_api.require_admin
@callback
def ws_notify_action(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    manager, _address = _resolve(hass, msg["entity_id"])
    if manager is None:
        connection.send_error(msg["id"], "not_found", "Not a JK BMS Smart entity")
        return
    action, sent = msg["action"], None
    if action == "test":
        sent = manager.alerts.test()
    elif action.startswith("report_"):
        manager.alerts.send_report(7 if action == "report_week" else 1)
    else:
        manager.alerts.mute(8 if action == "mute" else 0)
    connection.send_result(msg["id"], {"sent": sent})
