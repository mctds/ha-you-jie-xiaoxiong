"""Diagnostics for Xiaoxiong oil prices."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict:
    """Return non-sensitive integration diagnostics."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    data = coordinator.data
    return {
        "province": data.province,
        "prices": data.prices,
        "source_date": data.source_date,
        "previous_adjustment": data.previous_adjustment,
        "next_adjustment": data.next_adjustment,
        "source_stale": data.source_stale,
        "last_update_success": coordinator.last_update_success,
    }
