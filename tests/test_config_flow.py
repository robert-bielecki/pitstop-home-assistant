"""The Reconfigure step, run on a real Home Assistant.
Needs pytest-homeassistant-custom-component (it brings Home Assistant) and its plugin switched on; run this file on its own (see conftest.py):
  uv run --python 3.13 --with pytest-homeassistant-custom-component --with home-assistant-frontend pytest tests/test_config_flow.py -o asyncio_mode=auto
"""
from unittest.mock import AsyncMock, patch

import pytest

pytest.importorskip("pytest_homeassistant_custom_component")

from homeassistant.data_entry_flow import FlowResultType  # noqa: E402
from pytest_homeassistant_custom_component.common import MockConfigEntry  # noqa: E402

from custom_components.pitstop.api import InvalidToken, PremiumRequired  # noqa: E402
from custom_components.pitstop.config_flow import _unique_id  # noqa: E402
from custom_components.pitstop.const import CONF_TOKEN, CONF_URL, DOMAIN  # noqa: E402

OLD_URL = "https://prod.example.com/functions/v1/ha-api"
NEW_URL = "https://dev.example.com/functions/v1/ha-api"


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    yield


def _entry(token: str = "pit_old", url: str = OLD_URL) -> MockConfigEntry:
    return MockConfigEntry(domain=DOMAIN, title="Pitstop", unique_id=_unique_id(token), data={CONF_URL: url, CONF_TOKEN: token})


async def _open(hass, entry):
    entry.add_to_hass(hass)
    result = await entry.start_reconfigure_flow(hass)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "reconfigure"
    return result


def _works():
    return patch("custom_components.pitstop.config_flow.PitstopApi.summary", new=AsyncMock(return_value=[]))


def _no_setup():
    return patch("custom_components.pitstop.async_setup_entry", return_value=True)


async def test_new_token_and_address_are_saved(hass):
    entry = _entry()
    result = await _open(hass, entry)
    with _works(), _no_setup():
        done = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_URL: NEW_URL + "/", CONF_TOKEN: "  pit_new  "})
    assert done["type"] is FlowResultType.ABORT and done["reason"] == "reconfigure_successful"
    assert entry.data == {CONF_URL: NEW_URL, CONF_TOKEN: "pit_new"}
    assert entry.unique_id == _unique_id("pit_new")


async def test_empty_token_keeps_the_current_one(hass):
    entry = _entry()
    result = await _open(hass, entry)
    with _works(), _no_setup():
        done = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_URL: NEW_URL})
    assert done["reason"] == "reconfigure_successful"
    assert entry.data == {CONF_URL: NEW_URL, CONF_TOKEN: "pit_old"}
    assert entry.unique_id == _unique_id("pit_old")


async def test_the_form_starts_from_the_current_address_and_never_shows_the_token(hass):
    result = await _open(hass, _entry())
    schema = result["data_schema"].schema
    assert {str(k): k.default() for k in schema if str(k) == CONF_URL} == {CONF_URL: OLD_URL}
    assert not any(getattr(k, "default", None) is not None and str(k) == CONF_TOKEN and callable(k.default) and k.default() for k in schema)


@pytest.mark.parametrize(("raised", "key"), [(InvalidToken(), "invalid_token"), (PremiumRequired(), "premium_required")])
async def test_a_refused_token_changes_nothing(hass, raised, key):
    entry = _entry()
    result = await _open(hass, entry)
    with patch("custom_components.pitstop.config_flow.PitstopApi.summary", new=AsyncMock(side_effect=raised)), _no_setup():
        again = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_URL: NEW_URL, CONF_TOKEN: "pit_bad"})
    assert again["type"] is FlowResultType.FORM and again["errors"] == {"base": key}
    assert entry.data == {CONF_URL: OLD_URL, CONF_TOKEN: "pit_old"}
    assert entry.unique_id == _unique_id("pit_old")


async def test_a_token_that_another_connection_uses_is_refused(hass):
    other = _entry(token="pit_other", url=NEW_URL)
    other.add_to_hass(hass)
    entry = _entry()
    result = await _open(hass, entry)
    with _works(), _no_setup():
        done = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_URL: NEW_URL, CONF_TOKEN: "pit_other"})
    assert done["type"] is FlowResultType.ABORT and done["reason"] == "already_configured"
    assert entry.data[CONF_TOKEN] == "pit_old"
