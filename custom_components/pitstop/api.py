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


class ReadOnlyToken(PitstopError):
    """The token was made without the write scope (HTTP 403): make a new one with "Can write too" switched on."""


class Rejected(PitstopError):
    """The server refused a value (HTTP 400, 404, 409 or 429). `code` says why (for example `odometer_lower`); `details` holds extras such as `current_km`."""

    def __init__(self, code: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.details = details or {}


# What a person is told for each code the server answers with; {current_km} and {max_jump_km} come from the answer.
REJECTED_TEXT = {
    "odometer_lower": "The odometer is {current_km} km already; it cannot go down.",
    "odometer_jump": "That is more than {max_jump_km} km above the current {current_km} km. Check the value (miles or km?).",
    "bad_km": "The odometer must be a number of kilometres.",
    "bad_kind": "This vehicle cannot take that kind of entry (it uses: {allowed}).",
    "bad_amount": "The amount must be a number above zero.",
    "bad_cost": "The cost must be a number, zero or more.",
    "bad_currency": "The currency must be a three-letter code such as PLN.",
    "bad_date": "The date must be in the past (or now).",
    "bad_end": "The end time must be after the start and not in the future.",
    "bad_soc": "Battery levels must be between 0 and 100 and are for charges only.",
    "bad_battery_kwh": "Battery energy is for charges only, and must be between 0 and 500 kWh.",
    "vehicle_not_found": "That vehicle is not in the garage this token covers, or you cannot edit it.",
    "rate_limited": "Too many writes in the last hour. Try again later.",
    "bad_vehicle": "The vehicle id is not valid.",
    "bad_request": "The request could not be read.",
}


def rejected_message(err: "Rejected") -> str:
    """A sentence for a refused write."""
    text = REJECTED_TEXT.get(err.code, "The server refused it ({code}).")
    allowed = err.details.get("allowed")
    return text.format(
        code=err.code,
        current_km=err.details.get("current_km", "?"),
        max_jump_km=err.details.get("max_jump_km", "?"),
        allowed=", ".join(allowed) if isinstance(allowed, list) else "?",
    )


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
        # Whether the token may write (odometer, fill-ups, charges); known after the first summary.
        self.can_write = False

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
        self.can_write = data.get("scope") == "write"
        return parse_summary(data)

    async def _write(self, body: dict[str, Any]) -> dict[str, Any]:
        try:
            async with self._session.post(
                self._url, json=body, headers={"Authorization": f"Bearer {self._token}"}, timeout=aiohttp.ClientTimeout(total=20)
            ) as res:
                data = await res.json(content_type=None)
                status = res.status
        except (aiohttp.ClientError, TimeoutError) as err:
            raise PitstopError(str(err)) from err
        if status == 401:
            raise InvalidToken
        if status == 402:
            raise PremiumRequired
        if status == 403:
            raise ReadOnlyToken
        if not isinstance(data, dict):
            raise PitstopError(f"HTTP {status}")
        if status == 200 and data.get("ok") is True:
            return data
        if isinstance(data.get("error"), str):
            raise Rejected(data["error"], {k: x for k, x in data.items() if k not in ("ok", "error")})
        raise PitstopError(f"HTTP {status}")

    async def set_odometer(self, vehicle_id: str, km: float) -> dict[str, Any]:
        """Sets the vehicle's odometer. Never lower than it is now; a jump of more than 5 000 km is refused."""
        return await self._write({"action": "odometer", "vehicle_id": vehicle_id, "km": km})

    async def add_entry(self, vehicle_id: str, kind: str, amount: float, **fields: Any) -> dict[str, Any]:
        """Adds a fill-up (`fuel`, `lpg`) or a charge (`electric`). Optional fields: cost, currency, date_ms, end_ms, km, is_full, place, note,
        battery_kwh, soc_start, soc_end and `ref` (the same ref twice adds it once, so an automation can retry safely). None values are left out."""
        body = {"action": "entry", "vehicle_id": vehicle_id, "kind": kind, "amount": amount}
        body.update({k: v for k, v in fields.items() if v is not None})
        return await self._write(body)
