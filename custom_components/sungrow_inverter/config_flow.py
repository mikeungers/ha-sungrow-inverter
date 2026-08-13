"""Config flow for Sungrow Inverter integration."""

from __future__ import annotations

import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    DOMAIN,
    ERROR_INVALID_IP,
    ERROR_CANNOT_CONNECT,
    DEFAULT_MODBUS_PORT,
    DEFAULT_DEVICE_ID,
    CONF_MODBUS_TYPE,
    MODBUS_TYPE_TCP,
    MODBUS_TYPE_RS485,
    CONF_BAUDRATE,
    CONF_SERIAL_PORT,
)
from .modbus_client import SungrowModbusClient

_LOGGER = logging.getLogger(__name__)


class SungrowInverterConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Sungrow Inverter."""

    VERSION = 1

    def _validate_ipv4(self, ip_address: str) -> bool:
        """Validate IPv4 address."""
        ipv4_pattern = r"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"
        return bool(re.match(ipv4_pattern, ip_address.strip()))

    async def _test_modbus_connection(
        self, ip_address: str, port: int = 502, device_id: int = 1
    ) -> bool:
        """Test Modbus TCP connection to the device."""
        import asyncio

        loop = asyncio.get_event_loop()
        client = None
        try:
            client = SungrowModbusClient(ip_address, port, device_id)
            return await loop.run_in_executor(None, client.connect)
        except Exception as e:
            _LOGGER.warning(
                "Failed to test Modbus connection to %s:%d: %s", ip_address, port, e
            )
            return False
        finally:
            try:
                if client:
                    await loop.run_in_executor(None, client.disconnect)
            except Exception as e:
                _LOGGER.debug("Error disconnecting during connection test: %s", e)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            ip_address = user_input.get("ip_address", "").strip()
            port = user_input.get("port", DEFAULT_MODBUS_PORT)
            device_id = user_input.get("device_id", DEFAULT_DEVICE_ID)

            if not self._validate_ipv4(ip_address):
                errors["ip_address"] = ERROR_INVALID_IP
            else:
                await self.async_set_unique_id(f"{ip_address}_{port}_{device_id}")
                self._abort_if_unique_id_configured()

                if await self._test_modbus_connection(ip_address, port, device_id):
                    return self.async_create_entry(
                        title=f"Sungrow Inverter ({ip_address})",
                        data={
                            "ip_address": ip_address,
                            "port": port,
                            "device_id": device_id,
                            "modbus_type": MODBUS_TYPE_TCP,
                        },
                    )
                else:
                    errors["base"] = ERROR_CANNOT_CONNECT

        data_schema = vol.Schema(
            {
                vol.Required("ip_address"): str,
                vol.Optional("port", default=DEFAULT_MODBUS_PORT): int,
                vol.Optional("device_id", default=DEFAULT_DEVICE_ID): int,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=data_schema,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> SungrowInverterOptionsFlow:
        """Get the options flow for this handler."""
        return SungrowInverterOptionsFlow(config_entry)


class SungrowInverterOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Sungrow Inverter."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({}),
        )
