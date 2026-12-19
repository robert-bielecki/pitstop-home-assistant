"""Needs Home Assistant installed (the services module imports it): python -m pytest tests/test_services.py"""
import importlib.util
import pathlib
import sys
from datetime import datetime

import pytest

pytest.importorskip("homeassistant")

# Load the package without running Home Assistant: `services` only needs its siblings `api` and `const`.
base = pathlib.Path(__file__).parent.parent / "custom_components" / "pitstop"
sys.path.insert(0, str(base.parent))
import pitstop.services as svc  # noqa: E402


def test_odometer_request():
    assert svc.build_request("set_odometer", {"km": 52340.0}) == ("odometer", {"km": 52340.0})


def test_fill_up_request_leaves_empty_fields_out():
    method, f = svc.build_request("add_fill_up", {"amount": 38.4, "cost": 251.3, "place": "Orlen"})
    assert method == "entry"
    assert f == {"amount": 38.4, "cost": 251.3, "place": "Orlen", "kind": "fuel"}


def test_fill_up_full_tank_false_is_sent():
    _, f = svc.build_request("add_fill_up", {"amount": 10.0, "full_tank": False, "kind": "lpg", "odometer": 1000.0, "ref": "r"})
    assert f["is_full"] is False and f["kind"] == "lpg" and f["km"] == 1000.0 and f["ref"] == "r"


def test_charge_request():
    _, f = svc.build_request("add_charge", {"amount": 24.6, "battery_start": 30.0, "battery_end": 80.0, "battery_kwh": 23.1,
                                           "start": datetime(2026, 12, 13, 20, 0), "end": datetime(2026, 12, 13, 22, 0)})
    assert f["kind"] == "electric" and f["soc_start"] == 30.0 and f["soc_end"] == 80.0 and f["battery_kwh"] == 23.1
    assert f["end_ms"] - f["date_ms"] == 2 * 3600 * 1000


def test_schemas_reject_nonsense():
    import voluptuous as vol
    s = svc.SCHEMAS["add_fill_up"]
    assert s({"entity_id": ["sensor.a"], "amount": "38.4"})["amount"] == 38.4
    for bad in ({"entity_id": ["sensor.a"], "amount": 0}, {"entity_id": ["sensor.a"], "amount": 5, "kind": "electric"}, {"entity_id": ["sensor.a"]}):
        with pytest.raises(vol.Invalid):
            s(bad)
    with pytest.raises(vol.Invalid):
        svc.SCHEMAS["add_charge"]({"entity_id": ["sensor.a"], "amount": 5, "battery_start": 120})
    with pytest.raises(vol.Invalid):
        svc.SCHEMAS["set_odometer"]({"entity_id": ["sensor.a"], "km": -5})


def test_a_write_while_premium_is_off_says_so(monkeypatch):
    """A lapsed plan answers 402 to a write too: the message names the plan, not a generic "could not be reached"."""
    import asyncio
    from types import SimpleNamespace

    from homeassistant.exceptions import ServiceValidationError
    from pitstop.api import PremiumRequired
    from pitstop.const import DOMAIN, PREMIUM_OFF

    class Api:
        async def set_odometer(self, vehicle_id, km):
            raise PremiumRequired

    monkeypatch.setattr(svc, "_targets", lambda hass, ids: [("entry-1", "vehicle-1")])
    hass = SimpleNamespace(data={DOMAIN: {"entry-1": Api()}})
    call = SimpleNamespace(service="set_odometer", data={"entity_id": ["number.my_car_odometer"], "km": 1000.0})
    with pytest.raises(ServiceValidationError) as err:
        asyncio.run(svc._handle(hass, call))
    assert str(err.value) == PREMIUM_OFF and "Premium" in PREMIUM_OFF
