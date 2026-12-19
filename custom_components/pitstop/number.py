"""The odometer as a number you can set (only with a token that can write)."""
from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.const import UnitOfLength
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity, DataUpdateCoordinator

from . import PitstopConfigEntry
from .api import PitstopApi, PitstopError, PremiumRequired, Rejected, Vehicle, rejected_message
from .const import DOMAIN, PREMIUM_OFF


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    api: PitstopApi = hass.data[DOMAIN][entry.entry_id]
    if not api.can_write:
        return  # a read-only token: nothing to set
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def _add_new() -> None:
        new = [vid for vid in coordinator.data if vid not in known]
        known.update(new)
        async_add_entities(PitstopOdometerNumber(coordinator, api, vid) for vid in new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class PitstopOdometerNumber(CoordinatorEntity[DataUpdateCoordinator[dict[str, Vehicle]]], NumberEntity):
    """Set the odometer in Pitstop from Home Assistant. It never goes down, and a jump of more than 5 000 km is refused (a wrong unit or a typo)."""

    _attr_has_entity_name = True
    _attr_translation_key = "odometer_set"
    _attr_device_class = NumberDeviceClass.DISTANCE
    _attr_native_unit_of_measurement = UnitOfLength.KILOMETERS
    _attr_native_min_value = 1
    _attr_native_max_value = 3_000_000
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX

    def __init__(self, coordinator: DataUpdateCoordinator[dict[str, Vehicle]], api: PitstopApi, vehicle_id: str) -> None:
        super().__init__(coordinator)
        self._api = api
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_odometer_set"
        v = coordinator.data[vehicle_id]
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, vehicle_id)}, name=v.name, manufacturer=v.make or None, model=v.model or None)

    @property
    def available(self) -> bool:
        return super().available and self._vehicle_id in self.coordinator.data

    @property
    def native_value(self) -> float | None:
        v = self.coordinator.data.get(self._vehicle_id)
        return v.odometer_km if v else None

    async def async_set_native_value(self, value: float) -> None:
        try:
            await self._api.set_odometer(self._vehicle_id, value)
        except PremiumRequired as err:
            raise ServiceValidationError(PREMIUM_OFF) from err
        except Rejected as err:
            raise ServiceValidationError(rejected_message(err)) from err
        except PitstopError as err:
            raise HomeAssistantError(f"Pitstop could not be reached or refused the value: {err}") from err
        await self.coordinator.async_refresh()
