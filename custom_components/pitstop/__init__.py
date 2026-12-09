"""Pitstop: your vehicles' odometer, due reminders and last fill-up or service in Home Assistant."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import InvalidToken, PitstopApi, PitstopError, PremiumRequired, Vehicle
from .const import CONF_TOKEN, CONF_URL, DOMAIN, UPDATE_MINUTES, UPDATE_MINUTES_EV

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.IMAGE]

type PitstopConfigEntry = ConfigEntry[DataUpdateCoordinator[dict[str, Vehicle]]]


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry) -> bool:
    api = PitstopApi(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_TOKEN])

    async def _update() -> dict[str, Vehicle]:
        try:
            vehicles = {v.id: v for v in await api.summary()}
        except InvalidToken as err:
            # Revoked or mistyped: ask for a new token instead of retrying forever.
            raise ConfigEntryAuthFailed("The Pitstop token is not valid any more") from err
        except PremiumRequired as err:
            raise UpdateFailed("Pitstop needs a Premium account to share data; it works again after renewal") from err
        except PitstopError as err:
            raise UpdateFailed(str(err)) from err
        # A connected car streams every few minutes, so ask more often while there is one (a charge is worth watching).
        coordinator.update_interval = timedelta(minutes=UPDATE_MINUTES_EV if any(v.ev for v in vehicles.values()) else UPDATE_MINUTES)
        return vehicles

    coordinator = DataUpdateCoordinator[dict[str, Vehicle]](
        hass, _LOGGER, config_entry=entry, name=DOMAIN, update_method=_update, update_interval=timedelta(minutes=UPDATE_MINUTES)
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PitstopConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
