"""Constants for JK BMS Smart."""

from __future__ import annotations

DOMAIN = "jk_bms_smart"
NAME = "JK BMS Smart"
VERSION = "1.4.0"

CARD_BASE = f"/{DOMAIN}"
CARD_URL = f"{CARD_BASE}/jk-bms-smart-card.js"

CONF_CONNECTION = "connection"
CONF_DEVICE = "device"
CONF_HOST = "host"
CONF_PORT = "port"
CONF_UNITS = "units"  # list of {"address": int, "name": str}
CONF_MODE = "mode"  # detected mode at setup (informational)

OPT_POLL_INTERVAL = "poll_interval"
OPT_STALE_AFTER = "stale_after"
OPT_LANGUAGE = "language"
OPT_CELL_RESISTANCE = "cell_resistance"
OPT_ALLOW_CHANGES = "allow_changes"

# notifications (1.2)
OPT_NOTIFY_TARGETS = "notify_targets"  # notify services, e.g. ["mobile_app_iphone"]
OPT_NOTIFY_PERSISTENT = "notify_persistent"  # also show in the HA notifications panel
OPT_NOTIFY_EVENTS = "notify_events"
OPT_NOTIFY_RESOLVED = "notify_resolved"
OPT_DELTA_MV = "alert_delta_mv"
OPT_TEMP_HIGH = "alert_temp_high"
OPT_TEMP_LOW = "alert_temp_low"
OPT_SOC_LOW = "alert_soc_low"
NOTIFY_EVENTS = (
    "offline", "alarm", "delta", "temp", "soc_low", "soc_high", "full", "charge_blocked", "discharge_blocked",
    "cell_low", "cell_high", "spread", "current_high", "heating", "full_overdue", "soh_low", "firmware", "mismatch", "settings_changed",
)
DEFAULT_NOTIFY_EVENTS = ["offline", "alarm", "delta", "temp", "firmware", "mismatch", "settings_changed"]
# these may wake you up: they can break through the quiet hours
CRITICAL_EVENTS = ("offline", "alarm", "temp", "cell_low", "cell_high")
DEFAULT_DELTA_MV = 50
DEFAULT_TEMP_HIGH = 50
DEFAULT_TEMP_LOW = 3
DEFAULT_SOC_LOW = 10

# 1.4: more thresholds, quiet hours, reminders, reports, automation
OPT_SOC_HIGH = "alert_soc_high"
OPT_CELL_LOW = "alert_cell_low"
OPT_CELL_HIGH = "alert_cell_high"
OPT_SPREAD = "alert_soc_spread"
OPT_CURRENT_HIGH = "alert_current_high"
OPT_FULL_DAYS = "alert_full_days"
OPT_SOH_LOW = "alert_soh_low"
OPT_NOTIFY_ENABLED = "notify_enabled"
OPT_QUIET = "quiet_hours"
OPT_QUIET_START = "quiet_start"
OPT_QUIET_END = "quiet_end"
OPT_QUIET_CRITICAL = "quiet_allow_critical"
OPT_CRITICAL_PUSH = "critical_push"
OPT_REMIND_HOURS = "remind_hours"
OPT_DAILY_REPORT = "daily_report"
OPT_WEEKLY_REPORT = "weekly_report"
OPT_REPORT_TIME = "report_time"
OPT_RESERVE_SOC = "reserve_soc"
OPT_AUTO_BACKUP = "daily_backup"
OPT_FIRMWARE_CHECK = "firmware_check"

# every option of the notification page with its default (also used by the card)
NOTIFY_DEFAULTS: dict = {
    OPT_NOTIFY_ENABLED: True,
    OPT_NOTIFY_TARGETS: [],
    OPT_NOTIFY_PERSISTENT: True,
    OPT_NOTIFY_EVENTS: DEFAULT_NOTIFY_EVENTS,
    OPT_NOTIFY_RESOLVED: True,
    OPT_DELTA_MV: DEFAULT_DELTA_MV,
    OPT_TEMP_HIGH: DEFAULT_TEMP_HIGH,
    OPT_TEMP_LOW: DEFAULT_TEMP_LOW,
    OPT_SOC_LOW: DEFAULT_SOC_LOW,
    OPT_SOC_HIGH: 95,
    OPT_CELL_LOW: 2.8,
    OPT_CELL_HIGH: 3.62,
    OPT_SPREAD: 15,
    OPT_CURRENT_HIGH: 150,
    OPT_FULL_DAYS: 14,
    OPT_SOH_LOW: 80,
    OPT_QUIET: False,
    OPT_QUIET_START: "22:00",
    OPT_QUIET_END: "07:00",
    OPT_QUIET_CRITICAL: True,
    OPT_CRITICAL_PUSH: False,
    OPT_REMIND_HOURS: 0,
    OPT_DAILY_REPORT: False,
    OPT_WEEKLY_REPORT: False,
    OPT_REPORT_TIME: "20:00",
}
# (min, max, step, unit) of the numeric options
NUMBER_LIMITS: dict = {
    OPT_DELTA_MV: (10, 500, 5, "mV"),
    OPT_TEMP_HIGH: (30, 80, 1, "°C"),
    OPT_TEMP_LOW: (-20, 20, 1, "°C"),
    OPT_SOC_LOW: (0, 50, 1, "%"),
    OPT_SOC_HIGH: (50, 100, 1, "%"),
    OPT_CELL_LOW: (2.0, 3.2, 0.01, "V"),
    OPT_CELL_HIGH: (3.4, 4.3, 0.01, "V"),
    OPT_SPREAD: (3, 50, 1, "%"),
    OPT_CURRENT_HIGH: (10, 600, 5, "A"),
    OPT_FULL_DAYS: (2, 90, 1, "d"),
    OPT_SOH_LOW: (50, 99, 1, "%"),
    OPT_REMIND_HOURS: (0, 72, 1, "h"),
    OPT_RESERVE_SOC: (0, 90, 1, "%"),
}
DEFAULT_RESERVE_SOC = 10
# options the running integration reads directly: changing them needs no reload of the bus
LIVE_OPTIONS = {*NOTIFY_DEFAULTS, OPT_RESERVE_SOC, OPT_AUTO_BACKUP, OPT_FIRMWARE_CHECK}
EVENT_BUS = f"{DOMAIN}_event"

BACKUP_DIR = "jk_bms_smart/backups"  # under the HA config folder

DEFAULT_POLL_INTERVAL = 5
DEFAULT_STALE_AFTER = 60

SIGNAL_UPDATE = f"{DOMAIN}_update_{{}}"

# USB-RS485 adapters people use with JK BMS units (shown first in the port list).
RS485_HINTS = ("rs485", "rs-485", "ft232", "ftdi", "ch340", "ch341", "cp210", "pl2303", "usb-serial", "usb serial", "uart")
