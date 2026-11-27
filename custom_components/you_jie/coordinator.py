"""Data coordinator for Xiaoxiong oil prices."""

from __future__ import annotations

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import YouJieApiError, YouJieClient
from .const import CONF_PROVINCE, DOMAIN, UPDATE_INTERVAL
from .parser import OilPriceData, OilPriceParseError

_LOGGER = logging.getLogger(__name__)


class YouJieCoordinator(DataUpdateCoordinator[OilPriceData]):
    """Coordinate source updates for one selected province."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.province: str = entry.data[CONF_PROVINCE]
        self.client = YouJieClient(async_get_clientsession(hass))
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{self.province}",
            update_interval=UPDATE_INTERVAL,
        )

    async def _async_update_data(self) -> OilPriceData:
        try:
            return await self.client.async_get_prices(self.province)
        except (YouJieApiError, OilPriceParseError) as err:
            raise UpdateFailed(str(err)) from err
