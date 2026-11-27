"""Sensors for Xiaoxiong oil prices."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CURRENCY_YUAN
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, SOURCE_URL
from .coordinator import YouJieCoordinator


@dataclass(frozen=True, kw_only=True)
class YouJieSensorDescription(SensorEntityDescription):
    price_key: str | None = None


DESCRIPTIONS = (
    YouJieSensorDescription(key="92", name="92号汽油", icon="mdi:gas-station", price_key="92"),
    YouJieSensorDescription(key="95", name="95号汽油", icon="mdi:gas-station", price_key="95"),
    YouJieSensorDescription(key="0", name="0号柴油", icon="mdi:gas-station", price_key="0"),
    YouJieSensorDescription(key="info", name="油价信息", icon="mdi:information-outline"),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up oil price sensors."""
    coordinator: YouJieCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        YouJieSensor(coordinator, entry, description) for description in DESCRIPTIONS
    )


class YouJieSensor(CoordinatorEntity[YouJieCoordinator], SensorEntity):
    """Represent one fuel price or the source information."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: YouJieCoordinator,
        entry: ConfigEntry,
        description: YouJieSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"you_jie_{description.key}"
        self.entity_id = f"sensor.you_jie_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=f"{coordinator.province}油价",
            manufacturer="小熊油耗",
            model="省级油价",
            configuration_url=SOURCE_URL,
        )
        if description.price_key is not None:
            self._attr_native_unit_of_measurement = f"{CURRENCY_YUAN}/升"
            self._attr_suggested_display_precision = 2

    @property
    def native_value(self):
        """Return the price or a compact status summary."""
        data = self.coordinator.data
        if self.entity_description.price_key is not None:
            return data.prices[self.entity_description.price_key]
        parts = [data.province]
        if data.source_date:
            parts.append(data.source_date)
        if data.next_adjustment:
            parts.append(f"下次调价 {data.next_adjustment}")
        return " · ".join(parts)

    @property
    def extra_state_attributes(self):
        """Expose source metadata without fabricating unsupported grades."""
        data = self.coordinator.data
        return {
            "province": data.province,
            "source_date": data.source_date,
            "previous_adjustment": data.previous_adjustment,
            "next_adjustment": data.next_adjustment,
            "source_stale": data.source_stale,
            "source": "小熊油耗",
            "source_url": SOURCE_URL,
        }
