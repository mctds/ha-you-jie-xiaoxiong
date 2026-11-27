"""Config flow for Xiaoxiong oil prices."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import YouJieApiError, YouJieClient
from .const import CONF_PROVINCE, DEFAULT_PROVINCE, DOMAIN, PROVINCES
from .parser import OilPriceParseError


class YouJieConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle configuration through the Home Assistant UI."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Select and validate a province."""
        errors: dict[str, str] = {}

        if user_input is not None:
            province = user_input[CONF_PROVINCE]
            await self.async_set_unique_id(province)
            self._abort_if_unique_id_configured()
            try:
                client = YouJieClient(async_get_clientsession(self.hass))
                await client.async_get_prices(province)
            except YouJieApiError:
                errors["base"] = "cannot_connect"
            except OilPriceParseError:
                errors["base"] = "invalid_source"
            else:
                return self.async_create_entry(
                    title=f"{province}油价",
                    data={CONF_PROVINCE: province},
                )

        schema = vol.Schema(
            {
                vol.Required(
                    CONF_PROVINCE,
                    default=(user_input or {}).get(CONF_PROVINCE, DEFAULT_PROVINCE),
                ): vol.In(PROVINCES)
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
