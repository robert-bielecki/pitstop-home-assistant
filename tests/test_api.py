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


if __name__ == "__main__":
    test_parse_full()
    test_parse_odd_input_never_raises()
    print("ok")
