"""Data update coordinator for Sungrow Inverter."""

from datetime import timedelta
import logging
import asyncio

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import COORDINATOR_UPDATE_INTERVAL, DOMAIN
from .modbus_client import SungrowModbusClient

_LOGGER = logging.getLogger(__name__)


class SungrowInverterCoordinator(DataUpdateCoordinator):
    """Coordinator to manage data updates from Sungrow Inverter."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator."""
        self.entry = entry
        self.ip_address = entry.data.get("ip_address")
        self.port = entry.data.get("port", 502)
        self.device_id = entry.data.get("device_id", 1)

        self.client = SungrowModbusClient(
            host=self.ip_address,
            port=self.port,
            device_id=self.device_id,
        )

        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{self.ip_address}",
            update_interval=timedelta(seconds=COORDINATOR_UPDATE_INTERVAL),
        )

    async def _async_update_data(self) -> dict:
        """Fetch data from the inverter."""
        loop = asyncio.get_event_loop()

        try:
            if not self.client.is_connected():
                connected = await loop.run_in_executor(None, self.client.connect)
                if not connected:
                    raise UpdateFailed("Failed to connect to inverter")

            data = {}

            total_active_power = await loop.run_in_executor(
                None, self.client.read_input_registers, 5030, 2
            )
            if total_active_power:
                power_value = self.client.decode_uint32s(total_active_power)
                if power_value is not None:
                    data["total_active_power"] = power_value

            total_energy = await loop.run_in_executor(
                None, self.client.read_input_registers, 5003, 2
            )
            if total_energy:
                energy_value = self.client.decode_uint32s(total_energy)
                if energy_value is not None:
                    data["total_energy"] = energy_value

            meter_power = await loop.run_in_executor(
                None, self.client.read_input_registers, 5082, 2
            )
            if meter_power:
                meter_power_value = self.client.decode_int32s(meter_power)
                if meter_power_value is not None:
                    data["meter_power"] = meter_power_value

            total_import_energy = await loop.run_in_executor(
                None, self.client.read_input_registers, 5098, 2
            )
            if total_import_energy:
                import_energy_value = self.client.decode_uint32s(total_import_energy)
                if import_energy_value is not None:
                    data["total_import_energy"] = import_energy_value * 0.1

            daily_energy = await loop.run_in_executor(
                None, self.client.read_input_registers, 5002, 2
            )
            if daily_energy:
                daily_energy_value = self.client.decode_uint32s(daily_energy)
                if daily_energy_value is not None:
                    data["daily_energy"] = daily_energy_value * 0.1

            dc_voltage_1 = await loop.run_in_executor(
                None, self.client.read_input_registers, 5010, 1
            )
            if dc_voltage_1:
                dc_voltage_1_value = self.client.decode_uint16(dc_voltage_1)
                if dc_voltage_1_value is not None:
                    data["dc_voltage_1"] = dc_voltage_1_value * 0.1

            dc_current_1 = await loop.run_in_executor(
                None, self.client.read_input_registers, 5011, 1
            )
            if dc_current_1:
                dc_current_1_value = self.client.decode_uint16(dc_current_1)
                if dc_current_1_value is not None:
                    data["dc_current_1"] = dc_current_1_value * 0.1

            inverter_temperature = await loop.run_in_executor(
                None, self.client.read_input_registers, 5007, 1
            )
            if inverter_temperature:
                temp_value = self.client.decode_uint16(inverter_temperature)
                if temp_value is not None:
                    data["inverter_temperature"] = temp_value * 0.1

            _LOGGER.debug("Updated Sungrow inverter data: %s", data)
            return data

        except Exception as e:
            _LOGGER.error("Error updating Sungrow inverter data: %s", e)
            raise UpdateFailed(f"Error communicating with inverter: {e}")

    async def async_shutdown(self) -> None:
        """Shutdown the coordinator."""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, self.client.disconnect)

    async def async_wait_for_first_data(self) -> None:
        """Wait for first successful data update."""
        try:
            await asyncio.wait_for(
                self.async_config_entry_first_refresh(),
                timeout=30,
            )
        except asyncio.TimeoutError:
            _LOGGER.warning("Timeout waiting for first data update")
        except Exception as e:
            _LOGGER.error("Error during first data update: %s", e)
