"""Numbers: alert limits of the integration, plus the BMS settings when changes are switched on."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfElectricCurrent, UnitOfElectricPotential, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import JkBmsConfigEntry
from .const import NUMBER_LIMITS, OPT_DELTA_MV, OPT_RESERVE_SOC, OPT_SOC_HIGH, OPT_SOC_LOW, OPT_TEMP_HIGH
from .entity import JkEntity
from .manager import JkBmsManager
from .options import current_options
from .protocol import WRITABLE

V = (NumberDeviceClass.VOLTAGE, UnitOfElectricPotential.VOLT, 0.001)
A = (NumberDeviceClass.CURRENT, UnitOfElectricCurrent.AMPERE, 0.1)
T = (NumberDeviceClass.TEMPERATURE, UnitOfTemperature.CELSIUS, 1)
S = (NumberDeviceClass.DURATION, UnitOfTime.SECONDS, 1)

NUMBERS: dict[str, tuple] = {
    "cell_ovp": V, "cell_ovpr": V, "cell_uvp": V, "cell_uvpr": V,
    "charge_voltage": V, "float_voltage": V, "soc100_voltage": V, "soc0_voltage": V,
    "power_off_voltage": V, "balance_start": V, "balance_trigger": V,
    "max_balance_current": A, "max_charge_current": A, "max_discharge_current": A,
    "design_capacity_ah": (None, "Ah", 1),
    "charge_ot": T, "discharge_ot": T, "charge_ut": T, "mos_ot": T,
    "charge_otpr": T, "discharge_otpr": T, "charge_utpr": T, "mos_otpr": T,
    "charge_ocp_delay": S, "charge_ocp_recovery": S, "discharge_ocp_delay": S, "discharge_ocp_recovery": S,
    "scp_recovery": S, "smart_sleep_voltage": V,
}
OPTIONAL = {"charge_otpr", "discharge_otpr", "charge_utpr", "mos_otpr", "charge_ocp_delay", "charge_ocp_recovery",
            "discharge_ocp_delay", "discharge_ocp_recovery", "scp_recovery", "smart_sleep_voltage"}


OPTION_NUMBERS = {
    OPT_RESERVE_SOC: "mdi:battery-lock",
    OPT_SOC_LOW: "mdi:battery-alert-variant-outline",
    OPT_SOC_HIGH: "mdi:battery-arrow-up-outline",
    OPT_DELTA_MV: "mdi:arrow-expand-vertical",
    OPT_TEMP_HIGH: "mdi:thermometer-alert",
}


async def async_setup_entry(hass: HomeAssistant, entry: JkBmsConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    manager = entry.runtime_data
    async_add_entities(JkOptionNumber(manager, key, icon) for key, icon in OPTION_NUMBERS.items())
    if not manager.allow_changes:
        return
    async_add_entities(JkNumber(manager, unit.address, key) for unit in manager.units for key in NUMBERS)


class JkNumber(JkEntity, NumberEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, manager: JkBmsManager, address: int, key: str) -> None:
        super().__init__(manager, f"set_{key}", address)
        self.setting = key
        device_class, unit, step = NUMBERS[key]
        w = WRITABLE[key]
        self._attr_device_class = device_class
        self._attr_native_unit_of_measurement = unit
        self._attr_native_step = step
        self._attr_native_min_value = w.minimum
        self._attr_native_max_value = w.maximum

    @property
    def available(self) -> bool:
        state = self.manager.state(self.address)
        if not (super().available and state and state.settings):
            return False
        # newer settings: only when this firmware reports them
        return self.setting not in OPTIONAL or getattr(state.settings, self.setting) is not None

    @property
    def native_value(self) -> float | None:
        state = self.manager.state(self.address)
        return getattr(state.settings, self.setting) if state and state.settings else None

    async def async_set_native_value(self, value: float) -> None:
        await self.manager.async_write(self.address, self.setting, value)


class JkOptionNumber(JkEntity, NumberEntity):
    """A limit of the integration itself (not of the BMS)."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_mode = NumberMode.BOX

    def __init__(self, manager: JkBmsManager, key: str, icon: str) -> None:
        super().__init__(manager, key, None)
        low, high, step, unit = NUMBER_LIMITS[key]
        self._attr_icon = icon
        self._attr_native_min_value = low
        self._attr_native_max_value = high
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> float:
        return current_options(self.manager.entry.options)[self.key]

    async def async_set_native_value(self, value: float) -> None:
        self.manager.set_option(self.key, int(value) if float(value).is_integer() else value)
