"""Run: python -m pytest tests   (or: python tests/test_api.py). Needs only aiohttp; no Home Assistant."""
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location("pitstop_api", pathlib.Path(__file__).parent.parent / "custom_components/pitstop/api.py")
api = importlib.util.module_from_spec(spec)
sys.modules["pitstop_api"] = api
spec.loader.exec_module(api)


def test_parse_full():
    vs = api.parse_summary({
        "status": "ok",
        "vehicles": [{
            "id": "a", "name": "Golf", "make": "VW", "model": "Golf", "fuel_type": "petrol", "odometer_km": 120500,
            "year": 2019, "plate": "WX 1234", "has_image": True, "avg_per_100": {"fuel": 6.4, "bogus": 1, "lpg": "x"},
            "last_fill": {"date_ms": 1700000000000, "kind": "fuel", "amount": 40.5, "cost": 250.0, "currency": "PLN"}, "cost_year": {"amount": 1234.5, "currency": "PLN"},
            "reminders_due": [{"title": "Oil", "due_date_ms": 1700000000000, "due_km": None}, {"title": "Tyres", "due_date_ms": None, "due_km": 121000}],
            "last_service_ms": None,
        }],
    })
    assert len(vs) == 1 and vs[0].odometer_km == 120500
    assert [r.title for r in vs[0].reminders_due] == ["Oil", "Tyres"]
    assert vs[0].reminders_due[0].due_date.year == 2023 and vs[0].reminders_due[1].due_km == 121000
    assert vs[0].last_fill.year == 2023 and vs[0].last_service is None
    assert vs[0].avg_per_100 == {"fuel": 6.4} and vs[0].year == 2019 and vs[0].plate == "WX 1234" and vs[0].has_image
    assert vs[0].last_fill_details["amount"] == 40.5 and vs[0].cost_year == (1234.5, "PLN")


def test_parse_odd_input_never_raises():
    assert api.parse_summary({}) == []
    assert api.parse_summary({"vehicles": [None, 5, {"name": "no id"}, {"id": "b", "odometer_km": "x", "reminders_due": [1, {"title": None}], "last_fill": "oops", "cost_year": {"amount": "x"}, "avg_per_100": 5, "extra": 1}]})[0].odometer_km == 0
    v = api.parse_summary({"vehicles": [{"id": "b", "last_fill": {"date_ms": 10**30}}]})[0]
    assert v.last_fill is None and v.name == "Vehicle"


def test_parse_ev():
    v = api.parse_summary({"vehicles": [{"id": "t", "ev": {
        "battery_pct": 17.3, "battery_at_ms": 1796814483000, "odometer_km": 14805.5, "charging": True, "driving": False, "charging_kw": 10.4,
        "last_drive": {"km": 54.5, "end_ms": 1796814483000, "kwh_per_100": 24.2}, "last_charge": {"kwh": 9.7, "end_ms": 1796404740000}}}]})[0]
    t = v.ev
    assert t.battery_pct == 17.3 and t.odometer_km == 14805.5 and t.charging and not t.driving and t.charging_kw == 10.4
    assert t.drive_km == 54.5 and t.drive_kwh_per_100 == 24.2 and t.charge_kwh == 9.7 and t.drive_end.year == 2026
    # No ev key, a null one or a wrong one: no car data, no error.
    assert api.parse_summary({"vehicles": [{"id": "a"}]})[0].ev is None
    assert api.parse_summary({"vehicles": [{"id": "a", "ev": None}]})[0].ev is None
    assert api.parse_summary({"vehicles": [{"id": "a", "ev": "x"}]})[0].ev is None
    odd = api.parse_summary({"vehicles": [{"id": "a", "ev": {"battery_pct": "x", "charging": "yes", "last_drive": 5, "last_charge": {"kwh": True}}}]})[0].ev
    assert odd.battery_pct is None and odd.charging is False and odd.drive_km is None and odd.charge_kwh is None


def test_card_files_match_the_manifest():
    import json
    from pathlib import Path

    base = Path(__file__).parent.parent / "custom_components" / "pitstop"
    manifest = json.loads((base / "manifest.json").read_text())
    const = (base / "const.py").read_text()
    assert f'CARD_VERSION = "{manifest["version"]}"' in const, "the card version follows the integration version"
    assert (base / "www" / "pitstop-card.js").is_file()
    assert "pitstop-card" in (base / "www" / "pitstop-card.js").read_text()
    assert set(manifest["dependencies"]) == {"http", "frontend"}


if __name__ == "__main__":
    test_card_files_match_the_manifest()
    test_parse_ev()
    test_parse_full()
    test_parse_odd_input_never_raises()
    print("ok")
