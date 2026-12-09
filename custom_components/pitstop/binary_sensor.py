"""Binary sensors for a connected electric car: charging now, driving now."""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity, BinarySensorEntityDescription
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from . import PitstopConfigEntry
from .api import Vehicle
from .const import DOMAIN


@dataclass(frozen=True, kw_only=True)
class PitstopBinaryDescription(BinarySensorEntityDescription):
    value: Callable[[Vehicle], bool]


BINARY_SENSORS: tuple[PitstopBinaryDescription, ...] = (
    PitstopBinaryDescription(
        key="ev_charging",
        translation_key="ev_charging",
        device_class=BinarySensorDeviceClass.BATTERY_CHARGING,
        value=lambda v: bool(v.ev and v.ev.charging),
    ),
    PitstopBinaryDescription(
        key="ev_driving",
        translation_key="ev_driving",
        device_class=BinarySensorDeviceClass.MOVING,
        value=lambda v: bool(v.ev and v.ev.driving),
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    known: set[tuple[str, str]] = set()

    @callback
    def _add_new() -> None:
        new = [(vid, d) for vid, v in coordinator.data.items() if v.ev is not None for d in BINARY_SENSORS if (vid, d.key) not in known]
        known.update((vid, d.key) for vid, d in new)
        async_add_entities(PitstopBinarySensor(coordinator, vid, d) for vid, d in new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class PitstopBinarySensor(CoordinatorEntity[DataUpdateCoordinator[dict[str, Vehicle]]], BinarySensorEntity):
    _attr_has_entity_name = True
    entity_description: PitstopBinaryDescription

    def __init__(self, coordinator: DataUpdateCoordinator[dict[str, Vehicle]], vehicle_id: str, description: PitstopBinaryDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_{description.key}"
        v = coordinator.data[vehicle_id]
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, vehicle_id)}, name=v.name, manufacturer=v.make or None, model=v.model or None)

    @property
    def available(self) -> bool:
        return super().available and self._vehicle_id in self.coordinator.data

    @property
    def is_on(self) -> bool | None:
        v = self.coordinator.data.get(self._vehicle_id)
        return self.entity_description.value(v) if v else None
