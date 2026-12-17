"""Button platform for Shanghai Gas (manual immediate refresh)."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DATA_COORDINATOR, DOMAIN
from .coordinator import ShGasDataUpdateCoordinator
from .entity import ShGasEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Shanghai Gas button entities."""
    coordinator: ShGasDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id][
        DATA_COORDINATOR
    ]
    async_add_entities([ShGasRefreshButton(coordinator)])


class ShGasRefreshButton(ShGasEntity, ButtonEntity):
    """Button to trigger an immediate Shanghai Gas data refresh."""

    _attr_translation_key = "refresh_now"
    _attr_icon = "mdi:refresh"

    def __init__(self, coordinator: ShGasDataUpdateCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._customer_id}_refresh_now"
        suffix = (
            self._customer_id[-4:]
            if len(self._customer_id) >= 4
            else self._customer_id
        )
        self._attr_suggested_object_id = f"shanghai_gas_{suffix}_refresh_now"

    async def async_press(self) -> None:
        """Handle button press."""
        await self.coordinator.async_request_refresh()
