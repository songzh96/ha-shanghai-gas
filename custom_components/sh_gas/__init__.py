"""Shanghai Gas integration."""

from __future__ import annotations

from typing import Any

from .const import (
    CONF_COMPANY_CODE,
    CONF_CUSTOMER_ID,
    CONF_MOBILE,
    CONF_OCR_API_URL,
    CONF_PASSWORD_HASH,
    CONF_SCAN_INTERVAL_HOURS,
    DATA_CLIENT,
    DATA_COORDINATOR,
    DEFAULT_COMPANY_CODE,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DOMAIN,
    MAX_SCAN_INTERVAL_HOURS,
    MIN_SCAN_INTERVAL_HOURS,
    PLATFORMS,
)


def _resolve_scan_interval_hours(entry: Any) -> int:
    raw = entry.options.get(
        CONF_SCAN_INTERVAL_HOURS,
        entry.data.get(CONF_SCAN_INTERVAL_HOURS, DEFAULT_SCAN_INTERVAL_HOURS),
    )
    try:
        hours = int(raw)
    except (TypeError, ValueError):
        return DEFAULT_SCAN_INTERVAL_HOURS
    return max(MIN_SCAN_INTERVAL_HOURS, min(MAX_SCAN_INTERVAL_HOURS, hours))


async def async_setup_entry(hass: Any, entry: Any) -> bool:
    """Set up Shanghai Gas from a config entry and read initial data immediately."""
    from homeassistant.helpers.aiohttp_client import async_get_clientsession

    from .api import ShanghaiGasClient
    from .coordinator import ShGasDataUpdateCoordinator

    ocr_api_url = (
        str(
            entry.options.get(
                CONF_OCR_API_URL, entry.data.get(CONF_OCR_API_URL) or ""
            )
        ).strip()
        or None
    )
    scan_interval_hours = _resolve_scan_interval_hours(entry)

    session = async_get_clientsession(hass)
    client = ShanghaiGasClient(
        session=session,
        customer_id=str(entry.data[CONF_CUSTOMER_ID]),
        company_code=str(entry.data.get(CONF_COMPANY_CODE, DEFAULT_COMPANY_CODE)),
        mobile=str(entry.data.get(CONF_MOBILE) or "") or None,
        password_hash=str(entry.data.get(CONF_PASSWORD_HASH) or "") or None,
        ocr_api_url=ocr_api_url,
    )
    coordinator = ShGasDataUpdateCoordinator(
        hass, client, scan_interval_hours=scan_interval_hours
    )
    # Read fresh data immediately on initialization / reload
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        DATA_CLIENT: client,
        DATA_COORDINATOR: coordinator,
    }

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_update_listener(hass: Any, entry: Any) -> None:
    """Reload integration when options (e.g., refresh interval) change."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: Any, entry: Any) -> bool:
    """Unload a Shanghai Gas config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)
        if not hass.data[DOMAIN]:
            hass.data.pop(DOMAIN)
    return unload_ok
