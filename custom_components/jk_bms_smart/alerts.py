"""Notifications (phone / HA panel), reports, automation events and Repairs issues.

Every condition has a hold time (it must last that long before anyone is told) and a
hysteresis (it must clearly be gone before "resolved" is sent), so a short balancing
spike or one missed frame never wakes anybody up. Which conditions are active is stored,
so a restart of Home Assistant does not repeat every message.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CRITICAL_EVENTS,
    DOMAIN,
    EVENT_BUS,
    NOTIFY_DEFAULTS,
    OPT_CELL_HIGH,
    OPT_CELL_LOW,
    OPT_CRITICAL_PUSH,
    OPT_CURRENT_HIGH,
    OPT_DAILY_REPORT,
    OPT_DELTA_MV,
    OPT_FULL_DAYS,
    OPT_NOTIFY_ENABLED,
    OPT_NOTIFY_EVENTS,
    OPT_NOTIFY_PERSISTENT,
    OPT_NOTIFY_RESOLVED,
    OPT_NOTIFY_TARGETS,
    OPT_QUIET,
    OPT_QUIET_CRITICAL,
    OPT_QUIET_END,
    OPT_QUIET_START,
    OPT_REMIND_HOURS,
    OPT_REPORT_TIME,
    OPT_SOC_HIGH,
    OPT_SOC_LOW,
    OPT_SOH_LOW,
    OPT_SPREAD,
    OPT_TEMP_HIGH,
    OPT_TEMP_LOW,
    OPT_WEEKLY_REPORT,
)
from .firmware import newer
from .messages import ACTIONS, ALARM_NAMES, REPORT, TEXT
from .stats import in_quiet_hours

if TYPE_CHECKING:
    from .manager import JkBmsManager

_LOGGER = logging.getLogger(__name__)

STARTUP_GRACE_S = 120
EVAL_EVERY_S = 10
OFFLINE_REPAIR_S = 600
PORT_REPAIR_S = 120
LOG_KEEP = 100
# conditions that are announced once and have no "resolved" message
NO_RESOLVED = ("firmware", "full", "heating", "full_overdue")


@dataclass
class _Cond:
    since: float | None = None
    active: bool = False
    sent: float = 0.0  # wall clock of the last message


class Alerts:
    def __init__(self, manager: JkBmsManager) -> None:
        self.manager = manager
        self.hass: HomeAssistant = manager.hass
        self._conds: dict[str, _Cond] = {}
        self._started = time.monotonic()
        self._last_eval = 0.0
        self._issues: set[str] = set()
        self._store: Store = Store(self.hass, 1, f"{DOMAIN}.{manager.entry.entry_id}.alerts")
        self.log: list[dict[str, Any]] = []
        self.mute_until = 0.0
        self.firmware_told: dict[str, str] = {}
        self._queue: list[tuple[str, str]] = []  # held back during quiet hours
        self._reports_sent: dict[str, str] = {}
        self._dirty = False
        self._settings_seen: dict[str, dict[str, Any]] = {}

    # ---- storage

    async def async_load(self) -> None:
        data = await self._store.async_load() or {}
        self.log = data.get("log") or []
        self.mute_until = float(data.get("mute_until") or 0)
        self.firmware_told = data.get("firmware_told") or {}
        self._reports_sent = data.get("reports") or {}
        self._settings_seen = data.get("settings") or {}
        self._queue = [tuple(x) for x in data.get("queue") or []]
        for key, sent in (data.get("active") or {}).items():
            self._conds[key] = _Cond(since=time.monotonic(), active=True, sent=float(sent))

    async def async_save(self) -> None:
        await self._store.async_save(self._snapshot())

    def _changed(self) -> None:
        if not self._dirty:
            self._dirty = True
            self._store.async_delay_save(self._snapshot, 10)

    def _snapshot(self) -> dict[str, Any]:
        self._dirty = False
        return {
            "log": self.log[-LOG_KEEP:], "mute_until": self.mute_until, "firmware_told": self.firmware_told,
            "reports": self._reports_sent, "queue": self._queue[-30:], "settings": self._settings_seen,
            "active": {k: c.sent for k, c in self._conds.items() if c.active},
        }

    # ---- options

    def opt(self, key: str) -> Any:
        return self.manager.entry.options.get(key, NOTIFY_DEFAULTS.get(key))

    @property
    def lang(self) -> str:
        lang = (self.hass.config.language or "en").split("-")[0]
        return lang if lang in TEXT else "en"

    def _alarm_name(self, alarm: str) -> str:
        names = ALARM_NAMES.get(self.lang, {})
        return names.get(alarm, alarm.replace("_", " "))

    def quiet_now(self) -> bool:
        if not self.opt(OPT_QUIET):
            return False
        now = dt_util.now()
        return in_quiet_hours(now.hour * 60 + now.minute, self.opt(OPT_QUIET_START), self.opt(OPT_QUIET_END))

    @property
    def muted(self) -> bool:
        return time.time() < self.mute_until

    def mute(self, hours: float) -> None:
        """Hold non-critical messages for a while (0 = stop muting)."""
        self.mute_until = time.time() + hours * 3600 if hours > 0 else 0.0
        self._changed()

    def active(self) -> list[str]:
        return sorted(k for k, c in self._conds.items() if c.active)

    # ---- evaluation

    @callback
    def evaluate(self) -> None:
        now = time.monotonic()
        if now - self._last_eval < EVAL_EVERY_S:
            return
        self._last_eval = now
        try:
            self._evaluate(now)
            self._flush_queue()
        except Exception:  # noqa: BLE001 - alerts must never break the integration
            _LOGGER.exception("JK BMS Smart alert check failed")

    def _evaluate(self, now: float) -> None:
        m = self.manager
        grace = now - self._started < STARTUP_GRACE_S
        delta_lim = float(self.opt(OPT_DELTA_MV))
        t_high = float(self.opt(OPT_TEMP_HIGH))
        t_low = float(self.opt(OPT_TEMP_LOW))
        soc_low = float(self.opt(OPT_SOC_LOW))
        soc_high = float(self.opt(OPT_SOC_HIGH))
        cell_low = float(self.opt(OPT_CELL_LOW))
        cell_high = float(self.opt(OPT_CELL_HIGH))
        spread = float(self.opt(OPT_SPREAD))
        current_high = float(self.opt(OPT_CURRENT_HIGH))
        full_days = float(self.opt(OPT_FULL_DAYS))
        soh_low = float(self.opt(OPT_SOH_LOW))
        remind = float(self.opt(OPT_REMIND_HOURS)) * 3600
        seen: set[str] = set()

        def was(key: str) -> bool:
            c = self._conds.get(key)
            return bool(c and c.active)

        def cond(key: str, on: bool, hold: float, event: str, args: dict[str, Any]) -> None:
            seen.add(key)
            c = self._conds.setdefault(key, _Cond())
            if on:
                c.since = c.since or now
                if not c.active and now - c.since >= hold and not grace:
                    c.active = True
                    c.sent = time.time()
                    self._fire(key, event, args, resolved=False)
                elif c.active and remind and event in CRITICAL_EVENTS and time.time() - c.sent >= remind:
                    c.sent = time.time()
                    self._send(key, event, args, resolved=False)
            else:
                c.since = None
                if c.active and not grace:
                    c.active = False
                    self._fire(key, event, args, resolved=True)

        # bus
        cond("port", not m.bus.connected, PORT_REPAIR_S, "offline", {"error": m.bus.last_error or "—"})
        self._issue("port_lost", not m.bus.connected and self._held("port", now, PORT_REPAIR_S),
                    {"error": m.bus.last_error or "—"})

        for unit in m.units:
            a = unit.address
            pack = unit.name
            online = m.online(a)
            cond(f"offline:{a}", not online and m.bus.connected, 60, "offline", {"pack": pack})
            self._issue(f"pack_offline_{a}", not online and m.bus.connected and self._held(f"offline:{a}", now, OFFLINE_REPAIR_S),
                        {"pack": pack}, key="pack_offline")
            self._firmware(a, pack, cond)
            self._settings_change(a, pack)
            s = m.state(a)
            c = s.cells if s and online else None
            if c is None:
                # no data: keep what was active, do not report it as solved
                seen.update(k for k in self._conds if k.partition(":")[2].split(":")[0] == str(a))
                continue
            for alarm in c.problems:
                cond(f"alarm:{a}:{alarm}", True, 5, "alarm", {"pack": pack, "alarm": self._alarm_name(alarm)})
            for key in [k for k in self._conds if k.startswith(f"alarm:{a}:")]:
                if key.split(":", 2)[2] not in c.problems:
                    cond(key, False, 5, "alarm", {"pack": pack, "alarm": self._alarm_name(key.split(":", 2)[2])})
            low_no = c.cells.index(c.cell_min) + 1
            high_no = c.cells.index(c.cell_max) + 1
            delta = round((c.cell_max - c.cell_min) * 1000)
            cond(f"delta:{a}", delta >= (delta_lim - 10 if was(f"delta:{a}") else delta_lim), 300, "delta",
                 {"pack": pack, "value": delta, "limit": int(delta_lim), "low": low_no, "high": high_no})
            temps = [t for t in [c.mos_temp, *c.temps] if t is not None]
            if temps:
                hi, lo = max(temps), min(temps)
                cond(f"temp_high:{a}", hi >= (t_high - 3 if was(f"temp_high:{a}") else t_high), 60, "temp",
                     {"pack": pack, "value": round(hi, 1), "limit": int(t_high)})
                cond(f"temp_low:{a}", lo <= (t_low + 2 if was(f"temp_low:{a}") else t_low), 300, "temp",
                     {"pack": pack, "value": round(lo, 1), "limit": int(t_low)})
            cond(f"cell_low:{a}", c.cell_min <= (cell_low + 0.1 if was(f"cell_low:{a}") else cell_low), 30, "cell_low",
                 {"pack": pack, "cell": low_no, "value": f"{c.cell_min:.3f}", "limit": f"{cell_low:.2f}"})
            cond(f"cell_high:{a}", c.cell_max >= (cell_high - 0.05 if was(f"cell_high:{a}") else cell_high), 30, "cell_high",
                 {"pack": pack, "cell": high_no, "value": f"{c.cell_max:.3f}", "limit": f"{cell_high:.2f}"})
            cond(f"charge_blocked:{a}", not c.charging_enabled, 60, "charge_blocked", {"pack": pack, "soc": round(c.soc)})
            cond(f"discharge_blocked:{a}", not c.discharging_enabled, 60, "discharge_blocked", {"pack": pack, "soc": round(c.soc)})
            amps = abs(c.current)
            cond(f"current_high:{a}", amps >= (current_high * 0.9 if was(f"current_high:{a}") else current_high), 60, "current_high",
                 {"pack": pack, "value": round(amps), "limit": int(current_high)})
            cond(f"heating:{a}", bool(c.heating), 60, "heating", {"pack": pack})
            if c.soh is not None:
                cond(f"soh_low:{a}", c.soh <= soh_low, 3600, "soh_low", {"pack": pack, "value": c.soh, "limit": int(soh_low)})
            since = m.stats.days_since_full(str(a), time.time())
            if since is not None:
                cond(f"full_overdue:{a}", since >= full_days, 300, "full_overdue", {"pack": pack, "days": int(since)})

        bank = m.bank()
        soc = bank.get("soc")
        if soc is not None:
            if soc_low > 0:
                cond("soc_low", soc <= (soc_low + 5 if was("soc_low") else soc_low), 60, "soc_low",
                     {"value": round(soc), "limit": int(soc_low)})
            cond("soc_high", soc >= (soc_high - 5 if was("soc_high") else soc_high), 60, "soc_high",
                 {"value": round(soc), "limit": int(soc_high)})
            cond("full", soc >= (95 if was("full") else 99.5), 60, "full", {"value": round(soc)})
            gap = bank.get("soc_spread") or 0
            cond("spread", gap >= (spread - 3 if was("spread") else spread), 900, "spread",
                 {"value": round(gap), "limit": int(spread)})
        else:
            seen.update({"soc_low", "soc_high", "full", "spread"})

        diff = m.settings_mismatch()
        names = ", ".join(m.setting_label(k) for k in diff)
        cond("mismatch", bool(diff), 600, "mismatch", {"keys": names})
        self._issue("settings_mismatch", bool(diff) and self._held("mismatch", now, 600), {"keys": names or "—"})

        # conditions that no longer exist (pack removed): forget silently
        for key in [k for k in self._conds if k not in seen and not k.startswith("alarm:")]:
            del self._conds[key]

    def _firmware(self, address: int, pack: str, cond: Any) -> None:
        """Tell once per new JK firmware version (not again after a restart, not when skipped in HA)."""
        key = f"firmware:{address}"
        state = self.manager.state(address)
        fw = self.manager.firmware_for(address)
        if not state or not state.info or not state.info.software or not fw:
            return
        latest = fw["latest"]
        is_new = newer(state.info.software, latest)
        entity_id = self.manager.own_entities.get(f"{address}:firmware")
        entity = self.hass.states.get(entity_id) if entity_id else None
        skipped = bool(entity and entity.attributes.get("skipped_version") == latest)
        if is_new and (skipped or self.firmware_told.get(str(address)) == latest):
            return
        if is_new:
            self._conds.pop(key, None)  # a newer version than the one told before: announce again
        cond(key, is_new, 0, "firmware", {"pack": pack, "latest": latest, "installed": state.info.software,
                                          "model": state.info.model or "JK BMS", "url": fw.get("url") or "",
                                          "entity": entity_id or ""})
        if is_new and self._conds[key].active:
            self.firmware_told[str(address)] = latest
            self._changed()

    def _settings_change(self, address: int, pack: str) -> None:
        """Somebody (card, service or the JK app) changed a setting of this pack."""
        now = self.manager.settings_of(address)
        if not now or not self.manager.online(address):
            return
        key = str(address)
        before = self._settings_seen.get(key)
        if before == now:
            return
        self._settings_seen[key] = now
        self._changed()
        if before is None:
            return
        changed = [k for k, v in now.items() if k in before and before[k] != v and v is not None and before[k] is not None]
        if not changed:
            return
        keys = ", ".join(f"{self.manager.setting_label(k)} {_num(before[k])} → {_num(now[k])}" for k in changed[:6])
        self._fire(f"settings_changed:{address}", "settings_changed", {"pack": pack, "keys": keys}, resolved=False)

    def _held(self, key: str, now: float, hold: float) -> bool:
        c = self._conds.get(key)
        return bool(c and c.since and now - c.since >= hold)

    # ---- output

    def _fire(self, key: str, event: str, args: dict[str, Any], *, resolved: bool) -> None:
        """Always tell automations; message the user only for the chosen events."""
        self.hass.bus.async_fire(EVENT_BUS, {"entry_id": self.manager.entry.entry_id, "type": event, "key": key,
                                             "resolved": resolved, **args})
        self._changed()
        if event not in set(self.opt(OPT_NOTIFY_EVENTS) or []):
            return
        if resolved and (not self.opt(OPT_NOTIFY_RESOLVED) or event in NO_RESOLVED):
            return
        self._send(key, event, args, resolved=resolved)

    def _tag(self, key: str) -> str:
        return f"jk_bms_smart_{self.manager.entry.entry_id[:6]}_{key}".replace(":", "_")

    def _send(self, key: str, event: str, args: dict[str, Any], *, resolved: bool) -> None:
        text_key = {"offline": "port" if key == "port" else "offline", "temp": key.split(":")[0]}.get(event, event)
        if resolved:
            text_key += "_ok"
        title_t, body_t = TEXT[self.lang].get(text_key) or TEXT["en"][text_key]
        safe = _SafeDict(args)
        critical = event in CRITICAL_EVENTS and not resolved
        actions = []
        if event == "firmware":
            words = ACTIONS[self.lang]
            if args.get("url"):
                actions.append({"action": "URI", "title": words["download"], "uri": args["url"]})
            actions.append({"action": f"JKBMS_SKIP_{args.get('entity')}", "title": words["skip"]})
        elif critical:
            actions.append({"action": "JKBMS_MUTE_8", "title": ACTIONS[self.lang]["mute"]})
        self.deliver(title_t.format_map(safe), body_t.format_map(safe), tag=self._tag(key),
                     critical=critical, resolved=resolved, actions=actions, url=args.get("url"))

    def deliver(self, title: str, body: str, *, tag: str, critical: bool = False, resolved: bool = False,
                actions: list | None = None, url: str | None = None) -> None:
        _LOGGER.info("JK BMS Smart: %s — %s", title, body)
        self.log.append({"time": dt_util.now().isoformat(timespec="seconds"), "title": title, "message": body,
                         "resolved": resolved, "critical": critical})
        del self.log[:-LOG_KEEP]
        self._changed()
        if self.opt(OPT_NOTIFY_PERSISTENT):
            from homeassistant.components import persistent_notification

            if resolved:
                persistent_notification.async_dismiss(self.hass, tag)
            else:
                text = f"{body}\n\n[Download]({url})" if url else body
                persistent_notification.async_create(self.hass, text, title=f"🔋 {title}", notification_id=tag)
        if not self.opt(OPT_NOTIFY_ENABLED):
            return
        breaks = critical and self.opt(OPT_QUIET_CRITICAL)
        if (self.quiet_now() or self.muted) and not breaks:
            if not resolved:
                self._queue.append((title, body))
                del self._queue[:-30]
            return
        self._push(title, body, tag=tag, critical=critical, resolved=resolved, actions=actions)

    def _push(self, title: str, body: str, *, tag: str, critical: bool = False, resolved: bool = False,
              actions: list | None = None) -> None:
        loud = critical and self.opt(OPT_CRITICAL_PUSH)
        push: dict[str, Any] = {"interruption-level": "critical" if loud else "passive" if resolved else "time-sensitive"}
        if loud:
            push["sound"] = {"name": "default", "critical": 1, "volume": 1.0}
        extra: dict[str, Any] = {"tag": tag, "group": "jk-bms-smart", "push": push}
        if actions:
            extra["actions"] = actions
        if loud:
            extra.update(ttl=0, priority="high", channel="alarm_stream")
        for target in self.opt(OPT_NOTIFY_TARGETS) or []:
            service = target.split(".", 1)[-1]
            if not self.hass.services.has_service("notify", service):
                continue
            data: dict[str, Any] = {"title": title, "message": body}
            if service.startswith("mobile_app_"):  # other notifiers reject unknown data
                data["data"] = extra
            self.hass.async_create_task(self._call(service, data))

    def _flush_queue(self) -> None:
        """Quiet hours or mute over: send what was held back as one message."""
        if not self._queue or self.quiet_now() or self.muted or not self.opt(OPT_NOTIFY_ENABLED):
            return
        held, self._queue = self._queue, []
        title = REPORT[self.lang]["held"].format(count=len(held))
        body = "\n".join(f"• {t}" for t, _b in held[-12:])
        self._push(title, body, tag=self._tag("held"))
        self._changed()

    async def _call(self, service: str, data: dict[str, Any]) -> None:
        try:
            await self.hass.services.async_call("notify", service, data, blocking=True)
        except Exception as err:  # noqa: BLE001 - a broken notifier must not stop the rest
            _LOGGER.warning("JK BMS Smart could not send a notification via notify.%s: %s", service, err)

    @callback
    def handle_action(self, event: Event) -> None:
        """Buttons on the phone notification."""
        action = str(event.data.get("action", ""))
        if action == "JKBMS_MUTE_8":
            self.mute(8)
        elif action.startswith("JKBMS_SKIP_"):
            entity_id = action.removeprefix("JKBMS_SKIP_")
            if entity_id in self.manager.own_entities.values():
                self.hass.async_create_task(
                    self.hass.services.async_call("update", "skip", {"entity_id": entity_id}))

    # ---- reports

    def report_text(self, days: int) -> tuple[str, str]:
        m = self.manager
        words = REPORT[self.lang]
        today = dt_util.now().date().isoformat()
        p = m.stats.period("bank", days, today)
        bank = m.bank()
        lines = [words["energy"].format(charged=f"{p['in']:.1f}", discharged=f"{p['out']:.1f}")]
        if p["soc_min"] is not None:
            lines.append(words["soc"].format(low=round(p["soc_min"]), high=round(p["soc_max"]),
                                             now=round(bank.get("soc") or 0)))
        lines.append(words["peak"].format(charge=round(p["peak_in"]), discharge=round(p["peak_out"])))
        if "cell_delta" in bank:
            lines.append(words["cells"].format(delta=round(bank["cell_delta"] * 1000),
                                               low=bank.get("cell_min_where", "?"), temp=bank.get("temp_max", "?")))
        for u in m.units:
            s = m.state(u.address)
            if m.online(u.address) and s and s.cells:
                lines.append(f"• {u.name}: {round(s.cells.soc)} % · {s.cells.voltage:.2f} V · SoH {s.cells.soh} %")
            else:
                lines.append(f"• {u.name}: {words['offline']}")
        return words["week" if days > 1 else "day"], "\n".join(lines)

    def send_report(self, days: int = 1) -> None:
        title, body = self.report_text(days)
        self.deliver(title, body, tag=self._tag("report_week" if days > 1 else "report_day"))

    @callback
    def check_reports(self, _now: Any = None) -> None:
        """Called every minute: daily report at the chosen time, weekly one on Sunday."""
        now = dt_util.now()
        if now.strftime("%H:%M") < str(self.opt(OPT_REPORT_TIME))[:5]:
            return
        today = now.date().isoformat()
        due = []
        if self.opt(OPT_DAILY_REPORT):
            due.append(("day", 1))
        if self.opt(OPT_WEEKLY_REPORT) and now.weekday() == 6:
            due.append(("week", 7))
        for name, days in due:
            if self._reports_sent.get(name) == today:
                continue
            # not hours late after a restart
            target = now.replace(hour=int(str(self.opt(OPT_REPORT_TIME))[:2]), minute=int(str(self.opt(OPT_REPORT_TIME))[3:5]))
            if now - target > timedelta(hours=1) or not self.manager.bank().get("online"):
                continue
            self._reports_sent[name] = today
            self.send_report(days)

    def _issue(self, issue_id: str, on: bool, placeholders: dict[str, Any], key: str | None = None) -> None:
        full = f"{self.manager.entry.entry_id}_{issue_id}"
        if on and full not in self._issues:
            self._issues.add(full)
            ir.async_create_issue(
                self.hass, DOMAIN, full, is_fixable=False, is_persistent=False,
                severity=ir.IssueSeverity.ERROR if issue_id == "port_lost" else ir.IssueSeverity.WARNING,
                translation_key=key or issue_id, translation_placeholders={k: str(v) for k, v in placeholders.items()},
            )
        elif not on and full in self._issues:
            self._issues.discard(full)
            ir.async_delete_issue(self.hass, DOMAIN, full)

    def clear(self) -> None:
        for full in list(self._issues):
            ir.async_delete_issue(self.hass, DOMAIN, full)
        self._issues.clear()

    def test(self, targets: list[str] | None = None) -> int:
        """Send one test message; returns to how many notify services it went."""
        words = ACTIONS[self.lang]
        sent = 0
        for target in targets if targets is not None else self.opt(OPT_NOTIFY_TARGETS) or []:
            service = target.split(".", 1)[-1]
            if self.hass.services.has_service("notify", service):
                data: dict[str, Any] = {"title": words["test_title"], "message": words["test_body"]}
                if service.startswith("mobile_app_"):
                    data["data"] = {"group": "jk-bms-smart"}
                self.hass.async_create_task(self._call(service, data))
                sent += 1
        return sent


def _num(v: Any) -> str:
    if isinstance(v, bool):
        return "on" if v else "off"
    return f"{v:g}" if isinstance(v, float) else str(v)


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return "?"
