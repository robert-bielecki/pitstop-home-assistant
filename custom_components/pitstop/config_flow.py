"""Setting up Pitstop: the address of the read API and a personal access token made in the app."""
from __future__ import annotations

import hashlib
from collections.abc import Mapping
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import InvalidToken, PitstopApi, PitstopError, PremiumRequired
from .const import CONF_TOKEN, CONF_URL, DEFAULT_URL, DOMAIN


def _unique_id(token: str) -> str:
    # One entry per token, without keeping the token in the id.
    return hashlib.sha256(token.encode()).hexdigest()[:16]


class PitstopConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def _check(self, url: str, token: str) -> str | None:
        """None when the token works, else the key of the error to show."""
        try:
            await PitstopApi(async_get_clientsession(self.hass), url, token).summary()
        except InvalidToken:
            return "invalid_token"
        except PremiumRequired:
            return "premium_required"
        except PitstopError:
            return "cannot_connect"
        return None

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip().rstrip("/")
            token = user_input[CONF_TOKEN].strip()
            await self.async_set_unique_id(_unique_id(token))
            self._abort_if_unique_id_configured()
            if error := await self._check(url, token):
                errors["base"] = error
            else:
                return self.async_create_entry(title="Pitstop", data={CONF_URL: url, CONF_TOKEN: token})
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_URL, default=DEFAULT_URL): str, vol.Required(CONF_TOKEN): str}),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: Mapping[str, Any]) -> ConfigFlowResult:
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        entry = self._get_reauth_entry()
        if user_input is not None:
            token = user_input[CONF_TOKEN].strip()
            if error := await self._check(entry.data[CONF_URL], token):
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(entry, data_updates={CONF_TOKEN: token})
        return self.async_show_form(step_id="reauth_confirm", data_schema=vol.Schema({vol.Required(CONF_TOKEN): str}), errors=errors)
