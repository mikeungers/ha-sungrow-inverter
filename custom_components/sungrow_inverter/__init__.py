"""Sungrow Inverter integration."""

import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN
from .coordinator import SungrowInverterCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Sungrow Inverter from a config entry."""
    ip_address = entry.data.get("ip_address", "unknown")
    _LOGGER.info("Setting up Sungrow Inverter integration for device at %s", ip_address)

    coordinator = SungrowInverterCoordinator(hass, entry)

    if DOMAIN not in hass.data:
        hass.data[DOMAIN] = {}
    hass.data[DOMAIN][entry.entry_id] = coordinator

    coordinator.async_set_updated_data({})

    await coordinator.async_wait_for_first_data()

    await hass.config_entries.async_forward_entry_setups(entry, ["sensor"])

    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    _LOGGER.info("Successfully set up Sungrow Inverter at %s", ip_address)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload entry when config data is updated."""
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    ip_address = entry.data.get("ip_address", "unknown")
    _LOGGER.info("Unloading Sungrow Inverter integration for device at %s", ip_address)

    unload_ok = await hass.config_entries.async_unload_platforms(entry, ["sensor"])

    if unload_ok:
        coordinator = hass.data[DOMAIN].pop(entry.entry_id)
        await coordinator.async_shutdown()
        _LOGGER.info("Successfully unloaded Sungrow Inverter at %s", ip_address)
    else:
        _LOGGER.error("Failed to unload Sungrow Inverter at %s", ip_address)

    return unload_ok
