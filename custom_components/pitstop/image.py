"""The vehicle's photo, as shown in the app, for cards and dashboards."""
from __future__ import annotations

from datetime import datetime

from homeassistant.components.image import ImageEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from . import PitstopConfigEntry
from .api import PitstopApi
from .const import CONF_TOKEN, CONF_URL, DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = entry.runtime_data
    api = PitstopApi(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_TOKEN])
    known: set[str] = set()

    @callback
    def _add_new() -> None:
        new = [vid for vid, v in coordinator.data.items() if v.has_image and vid not in known]
        known.update(new)
        async_add_entities(PitstopImage(hass, coordinator, api, vid) for vid in new)

    _add_new()
    entry.async_on_unload(coordinator.async_add_listener(_add_new))


class PitstopImage(CoordinatorEntity, ImageEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "photo"

    def __init__(self, hass: HomeAssistant, coordinator, api: PitstopApi, vehicle_id: str) -> None:
        CoordinatorEntity.__init__(self, coordinator)
        ImageEntity.__init__(self, hass)
        self._api = api
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_photo"
        v = coordinator.data[vehicle_id]
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, vehicle_id)}, name=v.name, manufacturer=v.make or None, model=v.model or None)
        self._attr_image_last_updated: datetime | None = None
        self._cached: tuple[bytes, str] | None = None

    @property
    def available(self) -> bool:
        return super().available and self._vehicle_id in self.coordinator.data

    async def async_image(self) -> bytes | None:
        # Fetched once; Home Assistant asks again when the integration reloads (a changed photo shows after that).
        if self._cached is None:
            self._cached = await self._api.image(self._vehicle_id)
            if self._cached:
                self._attr_content_type = self._cached[1]
                self._attr_image_last_updated = dt_util.utcnow()
        return self._cached[0] if self._cached else None
