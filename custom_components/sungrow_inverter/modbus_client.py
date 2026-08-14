"""Modbus client for Sungrow Inverter."""

import logging
import struct
from typing import Any

from pymodbus.client import ModbusTcpClient
from pymodbus.exceptions import ModbusException

_LOGGER = logging.getLogger(__name__)


class SungrowModbusClient:
    """Sungrow Modbus TCP client."""

    def __init__(self, host: str, port: int = 502, device_id: int = 1):
        """Initialize the Modbus client."""
        self.host = host
        self.port = port
        self.device_id = device_id
        self.client = None
        self._connected = False

    def connect(self) -> bool:
        """Connect to the Modbus device."""
        try:
            self.client = ModbusTcpClient(
                host=self.host,
                port=self.port,
                timeout=5,
                retries=3,
                retry_on_empty=True,
            )
            self.client.slave_id = self.device_id
            self._connected = self.client.connect()
            
            if self._connected and hasattr(self.client, 'socket') and self.client.socket:
                import socket
                self.client.socket.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
            if self._connected:
                _LOGGER.info(
                    "Successfully connected to Sungrow inverter at %s:%d",
                    self.host,
                    self.port,
                )
            else:
                _LOGGER.error(
                    "Failed to connect to Sungrow inverter at %s:%d",
                    self.host,
                    self.port,
                )
            return self._connected
        except Exception as e:
            _LOGGER.error(
                "Exception connecting to Sungrow inverter at %s:%d: %s",
                self.host,
                self.port,
                e,
            )
            self._connected = False
            return False

    def disconnect(self) -> None:
        """Disconnect from the Modbus device."""
        if self.client:
            try:
                self.client.close()
                _LOGGER.info(
                    "Disconnected from Sungrow inverter at %s:%d", self.host, self.port
                )
            except Exception as e:
                _LOGGER.debug("Error disconnecting: %s", e)
            finally:
                self._connected = False

    def is_connected(self) -> bool:
        """Check if connected to the Modbus device."""
        return self._connected and self.client is not None

    def read_input_registers(
        self, address: int, count: int = 1
    ) -> list[int] | None:
        """Read input registers from the device."""
        if not self.is_connected():
            _LOGGER.warning("Not connected to device, attempting to reconnect")
            if not self.connect():
                return None

        try:
            result = self.client.read_input_registers(
                address=address,
                count=count,
            )

            if result.isError():
                _LOGGER.error(
                    "Error reading input registers at address %d: %s", address, result
                )
                return None

            return result.registers
        except ModbusException as e:
            _LOGGER.error(
                "Modbus exception reading input registers at address %d: %s",
                address,
                e,
            )
            return None
        except (ConnectionError, OSError, BrokenPipeError) as e:
            _LOGGER.warning(
                "Connection lost reading input registers at address %d: %s. Reconnecting...",
                address,
                e,
            )
            self._connected = False
            if self.connect():
                try:
                    result = self.client.read_input_registers(
                        address=address,
                        count=count,
                    )
                    if not result.isError():
                        return result.registers
                except Exception:
                    pass
            return None
        except Exception as e:
            _LOGGER.error(
                "Unexpected error reading input registers at address %d: %s",
                address,
                e,
            )
            return None

    def read_holding_registers(
        self, address: int, count: int = 1
    ) -> list[int] | None:
        """Read holding registers from the device."""
        if not self.is_connected():
            _LOGGER.warning("Not connected to device, attempting to reconnect")
            if not self.connect():
                return None

        try:
            result = self.client.read_holding_registers(
                address=address,
                count=count,
            )

            if result.isError():
                _LOGGER.error(
                    "Error reading holding registers at address %d: %s", address, result
                )
                return None

            return result.registers
        except ModbusException as e:
            _LOGGER.error(
                "Modbus exception reading holding registers at address %d: %s",
                address,
                e,
            )
            return None
        except (ConnectionError, OSError, BrokenPipeError) as e:
            _LOGGER.warning(
                "Connection lost reading holding registers at address %d: %s. Reconnecting...",
                address,
                e,
            )
            self._connected = False
            if self.connect():
                try:
                    result = self.client.read_holding_registers(
                        address=address,
                        count=count,
                    )
                    if not result.isError():
                        return result.registers
                except Exception:
                    pass
            return None
        except Exception as e:
            _LOGGER.error(
                "Unexpected error reading holding registers at address %d: %s",
                address,
                e,
            )
            return None

    def decode_int32s(self, registers: list[int]) -> int | None:
        """Decode signed 32-bit integer from two registers (little-endian word order)."""
        if len(registers) < 2:
            return None
        try:
            bytes_data = struct.pack(">HH", registers[1], registers[0])
            return struct.unpack(">i", bytes_data)[0]
        except Exception as e:
            _LOGGER.error("Error decoding int32s: %s", e)
            return None

    def decode_uint32s(self, registers: list[int]) -> int | None:
        """Decode unsigned 32-bit integer from two registers (little-endian word order)."""
        if len(registers) < 2:
            return None
        try:
            bytes_data = struct.pack(">HH", registers[1], registers[0])
            return struct.unpack(">I", bytes_data)[0]
        except Exception as e:
            _LOGGER.error("Error decoding uint32s: %s", e)
            return None

    def decode_uint16(self, registers: list[int]) -> int | None:
        """Decode unsigned 16-bit integer from one register."""
        if len(registers) < 1:
            return None
        return registers[0]
