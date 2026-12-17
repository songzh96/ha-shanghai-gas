"""Data coordinator for the Shanghai Gas integration."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    GasData,
    ShanghaiGasClient,
    ShGasAuthError,
    ShGasConnectionError,
    ShGasError,
)
from .const import DEFAULT_SCAN_INTERVAL_HOURS, DOMAIN

_LOGGER = logging.getLogger(__name__)


class ShGasDataUpdateCoordinator(DataUpdateCoordinator[GasData]):
    """Fetch Shanghai Gas account data at a configurable hourly interval."""

    def __init__(
        self,
        hass: HomeAssistant,
        client: ShanghaiGasClient,
        scan_interval_hours: int = DEFAULT_SCAN_INTERVAL_HOURS,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{client.customer_id}",
            update_interval=timedelta(hours=scan_interval_hours),
        )
        self.client = client

    async def _async_update_data(self) -> GasData:
        """Fetch fresh data from Shanghai Gas."""
        try:
            data = await self.client.async_refresh()
        except ShGasAuthError as err:
            raise ConfigEntryAuthFailed(str(err)) from err
        except ShGasConnectionError as err:
            raise UpdateFailed(str(err)) from err
        except ShGasError as err:
            raise UpdateFailed(str(err)) from err

        latest = data.latest
        insurance = data.latest_insurance
        _LOGGER.info(
            "Shanghai Gas refreshed: period=%s consumption=%s reading=%s amount=%s insurance=%s(%s)",
            latest.period if latest else None,
            latest.consumption if latest else None,
            latest.current_reading if latest else None,
            latest.amount if latest else None,
            insurance.amount if insurance else None,
            insurance.payment_status if insurance else None,
        )
        return data
