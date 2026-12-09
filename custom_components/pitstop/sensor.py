"""Sensors: per vehicle the odometer, the reminders that are due, and when it was last filled up or serviced."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfLength, UnitOfPower
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from . import PitstopConfigEntry
from .api import Vehicle
from .const import DOMAIN


@dataclass(frozen=True, kw_only=True)
class PitstopSensorDescription(SensorEntityDescription):
    value: Callable[[Vehicle], Any]
    attributes: Callable[[Vehicle], dict[str, Any]] | None = None
    # Whether the vehicle has this sensor at all (a petrol car has no kWh average). Checked when the vehicle first appears.
    present: Callable[[Vehicle], bool] = lambda v: True
    # The unit when it depends on the vehicle (the currency of its entries).
    unit: Callable[[Vehicle], str | None] | None = None


def _reminder_attributes(v: Vehicle) -> dict[str, Any]:
    return {
        "reminders": [
            {"title": r.title, "due_date": r.due_date.isoformat() if r.due_date else None, "due_km": r.due_km} for r in v.reminders_due
        ]
    }


SENSORS: tuple[PitstopSensorDescription, ...] = (
    PitstopSensorDescription(
        key="odometer",
        translation_key="odometer",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=0,
        value=lambda v: v.odometer_km,
        attributes=lambda v: {k: x for k, x in {"make": v.make, "model": v.model, "year": v.year, "plate": v.plate, "fuel_type": v.fuel_type}.items() if x},
    ),
    PitstopSensorDescription(
        key="avg_fuel",
        translation_key="avg_fuel",
        native_unit_of_measurement="L/100 km",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.avg_per_100.get("fuel"),
        present=lambda v: "fuel" in v.avg_per_100,
    ),
    PitstopSensorDescription(
        key="avg_lpg",
        translation_key="avg_lpg",
        native_unit_of_measurement="L/100 km",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.avg_per_100.get("lpg"),
        present=lambda v: "lpg" in v.avg_per_100,
    ),
    PitstopSensorDescription(
        key="avg_electric",
        translation_key="avg_electric",
        native_unit_of_measurement="kWh/100 km",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.avg_per_100.get("electric"),
        present=lambda v: "electric" in v.avg_per_100,
    ),
    PitstopSensorDescription(
        key="cost_year",
        translation_key="cost_year",
        value=lambda v: v.cost_year[0] if v.cost_year else None,
        present=lambda v: v.cost_year is not None,
        unit=lambda v: v.cost_year[1] if v.cost_year else None,
    ),
    PitstopSensorDescription(
        key="reminders_due",
        translation_key="reminders_due",
        state_class=SensorStateClass.MEASUREMENT,
        value=lambda v: len(v.reminders_due),
        attributes=_reminder_attributes,
    ),
    PitstopSensorDescription(
        key="last_fill",
        translation_key="last_fill",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda v: v.last_fill,
        attributes=lambda v: {k: x for k, x in (v.last_fill_details or {}).items() if x is not None},
    ),
    # Connected car (a vehicle only has these when its data is streamed into Pitstop; the brand does not matter).
    PitstopSensorDescription(
        key="ev_battery",
        translation_key="ev_battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        value=lambda v: v.ev.battery_pct if v.ev else None,
        present=lambda v: v.ev is not None and v.ev.battery_pct is not None,
        attributes=lambda v: {"as_of": v.ev.battery_at.isoformat()} if v.ev and v.ev.battery_at else {},
    ),
    PitstopSensorDescription(
        key="ev_odometer",
        translation_key="ev_odometer",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=1,
        value=lambda v: v.ev.odometer_km if v.ev else None,
        present=lambda v: v.ev is not None and v.ev.odometer_km is not None,
    ),
    PitstopSensorDescription(
        key="ev_charging_power",
        translation_key="ev_charging_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.KILO_WATT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        # Zero when it is not charging, so the graph falls back to the baseline after a charge.
        value=lambda v: (v.ev.charging_kw or 0.0) if v.ev and v.ev.charging else 0.0,
        present=lambda v: v.ev is not None,
    ),
    PitstopSensorDescription(
        key="ev_last_drive_distance",
        translation_key="ev_last_drive_distance",
        device_class=SensorDeviceClass.DISTANCE,
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.ev.drive_km if v.ev else None,
        present=lambda v: v.ev is not None and v.ev.drive_km is not None,
        attributes=lambda v: {"ended": v.ev.drive_end.isoformat()} if v.ev and v.ev.drive_end else {},
    ),
    PitstopSensorDescription(
        key="ev_last_drive_consumption",
        translation_key="ev_last_drive_consumption",
        native_unit_of_measurement="kWh/100 km",
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.ev.drive_kwh_per_100 if v.ev else None,
        present=lambda v: v.ev is not None and v.ev.drive_kwh_per_100 is not None,
    ),
    PitstopSensorDescription(
        key="ev_last_charge_energy",
        translation_key="ev_last_charge_energy",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value=lambda v: v.ev.charge_kwh if v.ev else None,
        present=lambda v: v.ev is not None and v.ev.charge_kwh is not None,
        attributes=lambda v: {"ended": v.ev.charge_end.isoformat()} if v.ev and v.ev.charge_end else {},
    ),
    PitstopSensorDescription(
        key="last_service",
        translation_key="last_service",
        device_class=SensorDeviceClass.TIMESTAMP,
        value=lambda v: v.last_service,
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    known: set[tuple[str, str]] = set()

    @callback
    def _add_new() -> None:
        # A vehicle added in the app, or a first fill-up that gives it an average, adds its sensors without reloading.
        new = [(vid, d) for vid, v in coordinator.data.items() for d in SENSORS if (vid, d.key) not in known and d.present(v)]
        known.update((vid, d.key) for vid, d in new)
        async_add_entities(PitstopSensor(coordinator, entry, vid, d) for vid, d in new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class PitstopSensor(CoordinatorEntity[DataUpdateCoordinator[dict[str, Vehicle]]], SensorEntity):
    _attr_has_entity_name = True
    entity_description: PitstopSensorDescription

    def __init__(self, coordinator: DataUpdateCoordinator[dict[str, Vehicle]], entry: PitstopConfigEntry, vehicle_id: str, description: PitstopSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_{description.key}"
        v = coordinator.data[vehicle_id]
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, vehicle_id)}, name=v.name, manufacturer=v.make or None, model=v.model or None
        )

    @property
    def _vehicle(self) -> Vehicle | None:
        return self.coordinator.data.get(self._vehicle_id)

    @property
    def available(self) -> bool:
        # A vehicle deleted or archived in the app disappears from the summary.
        return super().available and self._vehicle is not None

    @property
    def native_unit_of_measurement(self) -> str | None:
        d = self.entity_description
        return d.unit(self._vehicle) if d.unit and self._vehicle else d.native_unit_of_measurement

    @property
    def native_value(self) -> int | datetime | None:
        return self.entity_description.value(self._vehicle) if self._vehicle else None

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        d = self.entity_description
        return d.attributes(self._vehicle) if d.attributes and self._vehicle else None
