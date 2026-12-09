"""A small client for the Pitstop read API. No Home Assistant imports, so it can be tried on its own."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

import aiohttp


class PitstopError(Exception):
    """The API could not be reached or answered something unexpected."""


class InvalidToken(PitstopError):
    """The token is unknown or was revoked (HTTP 401)."""


class PremiumRequired(PitstopError):
    """The account's plan is not Premium (HTTP 402); it works again on renewal."""


@dataclass
class Reminder:
    title: str
    due_date: datetime | None
    due_km: int | None


@dataclass
class ConnectedCar:
    """What a connected electric car reports (battery, charging, last drive and charge), whatever its brand. Every field may be missing."""

    battery_pct: float | None = None
    battery_at: datetime | None = None
    odometer_km: float | None = None
    charging: bool = False
    driving: bool = False
    charging_kw: float | None = None
    drive_km: float | None = None
    drive_kwh_per_100: float | None = None
    drive_end: datetime | None = None
    charge_kwh: float | None = None
    charge_end: datetime | None = None


@dataclass
class Vehicle:
    id: str
    name: str
    make: str
    model: str
    fuel_type: str
    odometer_km: int
    year: int | None = None
    plate: str | None = None
    has_image: bool = False
    # Lifetime average per 100 km, full-to-full: litres for "fuel" and "lpg", kWh for "electric". Only the kinds the vehicle has.
    avg_per_100: dict[str, float] = field(default_factory=dict)
    reminders_due: list[Reminder] = field(default_factory=list)
    last_fill: datetime | None = None
    # The latest fill-up or charge: {"kind", "amount", "cost", "currency"}; None when there is none.
    last_fill_details: dict[str, Any] | None = None
    last_service: datetime | None = None
    # This year's spending in the currency of the latest entry: (amount, currency).
    cost_year: tuple[float, str] | None = None
    ev: ConnectedCar | None = None


def _num(x: Any) -> float | None:
    return float(x) if isinstance(x, (int, float)) and not isinstance(x, bool) else None


def _parse_ev(t: Any) -> ConnectedCar | None:
    if not isinstance(t, dict):
        return None
    drive = t.get("last_drive") if isinstance(t.get("last_drive"), dict) else {}
    charge = t.get("last_charge") if isinstance(t.get("last_charge"), dict) else {}
    return ConnectedCar(
        battery_pct=_num(t.get("battery_pct")),
        battery_at=_when(t.get("battery_at_ms")),
        odometer_km=_num(t.get("odometer_km")),
        charging=t.get("charging") is True,
        driving=t.get("driving") is True,
        charging_kw=_num(t.get("charging_kw")),
        drive_km=_num(drive.get("km")),
        drive_kwh_per_100=_num(drive.get("kwh_per_100")),
        drive_end=_when(drive.get("end_ms")),
        charge_kwh=_num(charge.get("kwh")),
        charge_end=_when(charge.get("end_ms")),
    )


def _when(ms: Any) -> datetime | None:
    """Milliseconds since 1970 (what the API sends) as an aware datetime, or None."""
    if not isinstance(ms, (int, float)) or isinstance(ms, bool):
        return None
    try:
        return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    except (OverflowError, OSError, ValueError):
        return None


def parse_summary(data: dict[str, Any]) -> list[Vehicle]:
    """The vehicles of an `ok` summary. Missing or odd fields never raise: a newer server may add fields, an older one lack some."""
    vehicles: list[Vehicle] = []
    for v in data.get("vehicles") or []:
        if not isinstance(v, dict) or not isinstance(v.get("id"), str):
            continue
        reminders = [
            Reminder(
                title=str(r.get("title") or ""),
                due_date=_when(r.get("due_date_ms")),
                due_km=r.get("due_km") if isinstance(r.get("due_km"), int) else None,
            )
            for r in (v.get("reminders_due") or [])
            if isinstance(r, dict)
        ]
        odometer = v.get("odometer_km")
        avg = {k: float(x) for k, x in (v.get("avg_per_100") or {}).items() if k in ("fuel", "lpg", "electric") and isinstance(x, (int, float)) and not isinstance(x, bool)} if isinstance(v.get("avg_per_100"), dict) else {}
        fill = v.get("last_fill") if isinstance(v.get("last_fill"), dict) else None
        cost = v.get("cost_year") if isinstance(v.get("cost_year"), dict) else None
        vehicles.append(
            Vehicle(
                id=v["id"],
                name=str(v.get("name") or "Vehicle"),
                make=str(v.get("make") or ""),
                model=str(v.get("model") or ""),
                fuel_type=str(v.get("fuel_type") or ""),
                odometer_km=odometer if isinstance(odometer, int) else 0,
                year=v["year"] if isinstance(v.get("year"), int) else None,
                plate=v["plate"] if isinstance(v.get("plate"), str) and v["plate"] else None,
                has_image=v.get("has_image") is True,
                avg_per_100=avg,
                reminders_due=reminders,
                last_fill=_when(fill.get("date_ms")) if fill else None,
                last_fill_details={k: fill.get(k) for k in ("kind", "amount", "cost", "currency")} if fill else None,
                last_service=_when(v.get("last_service_ms")),
                cost_year=(float(cost["amount"]), str(cost.get("currency") or "")) if cost and isinstance(cost.get("amount"), (int, float)) else None,
                ev=_parse_ev(v.get("ev")),
            )
        )
    return vehicles


class PitstopApi:
    """Reads the summary of one garage with a personal access token."""

    def __init__(self, session: aiohttp.ClientSession, url: str, token: str) -> None:
        self._session = session
        self._url = url
        self._token = token

    async def image(self, vehicle_id: str) -> tuple[bytes, str] | None:
        """The vehicle's photo and its content type, or None when it has none."""
        try:
            async with self._session.get(
                self._url, params={"image": vehicle_id}, headers={"Authorization": f"Bearer {self._token}"}, timeout=aiohttp.ClientTimeout(total=30)
            ) as res:
                if res.status != 200:
                    return None
                return await res.read(), res.content_type
        except (aiohttp.ClientError, TimeoutError):
            return None

    async def summary(self) -> list[Vehicle]:
        try:
            async with self._session.get(
                self._url, headers={"Authorization": f"Bearer {self._token}"}, timeout=aiohttp.ClientTimeout(total=20)
            ) as res:
                if res.status == 401:
                    raise InvalidToken
                if res.status == 402:
                    raise PremiumRequired
                if res.status != 200:
                    raise PitstopError(f"HTTP {res.status}")
                data = await res.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError) as err:
            raise PitstopError(str(err)) from err
        if not isinstance(data, dict) or data.get("status") != "ok":
            raise PitstopError("unexpected answer")
        return parse_summary(data)
