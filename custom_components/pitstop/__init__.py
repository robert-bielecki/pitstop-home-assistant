"""Pitstop: your vehicles' odometer, due reminders and last fill-up or service in Home Assistant."""
from __future__ import annotations

from datetime import timedelta
import logging
from pathlib import Path

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.typing import ConfigType
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from . import services as pitstop_services
from .api import InvalidToken, PitstopApi, PitstopError, PremiumRequired, Vehicle
from .const import CARD_URL, CARD_VERSION, CONF_TOKEN, CONF_URL, DOMAIN, UPDATE_MINUTES, UPDATE_MINUTES_EV

_LOGGER = logging.getLogger(__name__)
PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.IMAGE, Platform.NUMBER]

type PitstopConfigEntry = ConfigEntry[DataUpdateCoordinator[dict[str, Vehicle]]]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the vehicle card and load it on every dashboard (a failure here never stops the sensors), and register the writing services."""
    pitstop_services.async_register(hass)
    try:
        from homeassistant.components.frontend import add_extra_js_url
        from homeassistant.components.http import StaticPathConfig

        await hass.http.async_register_static_paths([StaticPathConfig(CARD_URL, str(Path(__file__).parent / "www" / "pitstop-card.js"), False)])
        add_extra_js_url(hass, f"{CARD_URL}?v={CARD_VERSION}")
    except Exception:  # noqa: BLE001
        _LOGGER.warning("Could not register the Pitstop card; the sensors still work", exc_info=True)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: PitstopConfigEntry) -> bool:
    api = PitstopApi(async_get_clientsession(hass), entry.data[CONF_URL], entry.data[CONF_TOKEN])

    issue_id = f"premium_required_{entry.entry_id}"

    async def _update() -> dict[str, Vehicle]:
        try:
            vehicles = {v.id: v for v in await api.summary()}
        except InvalidToken as err:
            # Revoked or mistyped: ask for a new token instead of retrying forever.
            raise ConfigEntryAuthFailed("The Pitstop token is not valid any more") from err
        except PremiumRequired as err:
            # The entities go unavailable (the cards say "paused") and a notice appears under Settings, Repairs; both clear by themselves on renewal.
            ir.async_create_issue(
                hass, DOMAIN, issue_id, is_fixable=False, severity=ir.IssueSeverity.WARNING, translation_key="premium_required",
                learn_more_url="https://mypitstop.app",
            )
            raise UpdateFailed("Pitstop needs a Premium account to share data; it works again after renewal") from err
        except PitstopError as err:
            raise UpdateFailed(str(err)) from err
        ir.async_delete_issue(hass, DOMAIN, issue_id)
        # A connected car streams every few minutes, so ask more often while there is one (a charge is worth watching).
        coordinator.update_interval = timedelta(minutes=UPDATE_MINUTES_EV if any(v.ev for v in vehicles.values()) else UPDATE_MINUTES)
        return vehicles

    coordinator = DataUpdateCoordinator[dict[str, Vehicle]](
        hass, _LOGGER, config_entry=entry, name=DOMAIN, update_method=_update, update_interval=timedelta(minutes=UPDATE_MINUTES)
    )
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = api
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: PitstopConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        ir.async_delete_issue(hass, DOMAIN, f"premium_required_{entry.entry_id}")
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    return unloaded
