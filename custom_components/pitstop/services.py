"""Services that write to Pitstop: set the odometer, add a fill-up, add a charge. They need a token that can write."""
from __future__ import annotations

from datetime import datetime
from typing import Any

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import config_validation as cv, device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from .api import PitstopApi, PitstopError, PremiumRequired, ReadOnlyToken, Rejected, rejected_message
from .const import DOMAIN, PREMIUM_OFF

SERVICE_SET_ODOMETER = "set_odometer"
SERVICE_ADD_FILL_UP = "add_fill_up"
SERVICE_ADD_CHARGE = "add_charge"

_TARGET = {vol.Required("entity_id"): cv.entity_ids}
_COMMON = {
    vol.Optional("cost"): vol.All(vol.Coerce(float), vol.Range(min=0)),
    vol.Optional("currency"): cv.string,
    vol.Optional("odometer"): vol.All(vol.Coerce(float), vol.Range(min=0)),
    vol.Optional("place"): cv.string,
    vol.Optional("note"): cv.string,
    vol.Optional("ref"): cv.string,
}
SCHEMAS = {
    SERVICE_SET_ODOMETER: vol.Schema({**_TARGET, vol.Required("km"): vol.All(vol.Coerce(float), vol.Range(min=1))}),
    SERVICE_ADD_FILL_UP: vol.Schema({
        **_TARGET, **_COMMON,
        vol.Required("amount"): vol.All(vol.Coerce(float), vol.Range(min=0.001)),
        vol.Optional("kind", default="fuel"): vol.In(["fuel", "lpg"]),
        vol.Optional("full_tank"): cv.boolean,
        vol.Optional("date"): cv.datetime,
    }),
    SERVICE_ADD_CHARGE: vol.Schema({
        **_TARGET, **_COMMON,
        vol.Required("amount"): vol.All(vol.Coerce(float), vol.Range(min=0.001)),
        vol.Optional("start"): cv.datetime,
        vol.Optional("end"): cv.datetime,
        vol.Optional("battery_start"): vol.All(vol.Coerce(float), vol.Range(min=0, max=100)),
        vol.Optional("battery_end"): vol.All(vol.Coerce(float), vol.Range(min=0, max=100)),
        vol.Optional("battery_kwh"): vol.All(vol.Coerce(float), vol.Range(min=0)),
    }),
}


def ms(moment: datetime | None) -> int | None:
    """A datetime from a service call (no time zone means Home Assistant's own) as milliseconds since 1970."""
    return None if moment is None else int(dt_util.as_utc(moment).timestamp() * 1000)


def build_request(service: str, data: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """What a service call becomes for the API: the method name and its fields (empty ones left out). Pure, so it can be tested without Home Assistant."""
    if service == SERVICE_SET_ODOMETER:
        return "odometer", {"km": data["km"]}
    fields: dict[str, Any] = {
        "cost": data.get("cost"), "currency": data.get("currency"), "km": data.get("odometer"),
        "place": data.get("place"), "note": data.get("note"), "ref": data.get("ref"),
    }
    if service == SERVICE_ADD_FILL_UP:
        fields.update(kind=data.get("kind", "fuel"), is_full=data.get("full_tank"), date_ms=ms(data.get("date")))
    else:
        fields.update(
            kind="electric", date_ms=ms(data.get("start")), end_ms=ms(data.get("end")),
            soc_start=data.get("battery_start"), soc_end=data.get("battery_end"), battery_kwh=data.get("battery_kwh"),
        )
    return "entry", {"amount": data["amount"], **{k: v for k, v in fields.items() if v is not None}}


def _targets(hass: HomeAssistant, entity_ids: list[str]) -> list[tuple[str, str]]:
    """The (config entry id, vehicle id) behind each chosen entity, once each."""
    ents = er.async_get(hass)
    devs = dr.async_get(hass)
    out: list[tuple[str, str]] = []
    for entity_id in entity_ids:
        entry = ents.async_get(entity_id)
        device = devs.async_get(entry.device_id) if entry and entry.device_id else None
        vehicle = next((ident[1] for ident in (device.identifiers if device else ()) if ident[0] == DOMAIN), None)
        if entry is None or entry.config_entry_id is None or vehicle is None:
            raise ServiceValidationError(f"{entity_id} is not a Pitstop vehicle entity.")
        if (entry.config_entry_id, vehicle) not in out:
            out.append((entry.config_entry_id, vehicle))
    return out


async def _handle(hass: HomeAssistant, call: ServiceCall) -> None:
    method, fields = build_request(call.service, dict(call.data))
    for entry_id, vehicle_id in _targets(hass, list(call.data["entity_id"])):
        api: PitstopApi | None = hass.data.get(DOMAIN, {}).get(entry_id)
        if api is None:
            raise ServiceValidationError("That Pitstop connection is not loaded.")
        try:
            if method == "odometer":
                await api.set_odometer(vehicle_id, fields["km"])
            else:
                await api.add_entry(vehicle_id, fields.pop("kind"), fields.pop("amount"), **fields)
        except ReadOnlyToken as err:
            raise ServiceValidationError("This token cannot write. Make a new token with \"Can write too\" switched on and set it up again.") from err
        except PremiumRequired as err:
            raise ServiceValidationError(PREMIUM_OFF) from err
        except Rejected as err:
            raise ServiceValidationError(rejected_message(err)) from err
        except PitstopError as err:
            raise HomeAssistantError(f"Pitstop could not be reached or refused the request: {err}") from err
        entry = hass.config_entries.async_get_entry(entry_id)
        if entry is not None and getattr(entry, "runtime_data", None) is not None:
            await entry.runtime_data.async_refresh()


def async_register(hass: HomeAssistant) -> None:
    for name, schema in SCHEMAS.items():
        if hass.services.has_service(DOMAIN, name):
            continue

        async def handler(call: ServiceCall, _hass: HomeAssistant = hass) -> None:
            await _handle(_hass, call)

        hass.services.async_register(DOMAIN, name, handler, schema=schema)
