"""Sensor platform for Sungrow Inverter."""

from __future__ import annotations

import logging

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    UnitOfEnergy,
    UnitOfPower,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SungrowInverterCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sungrow Inverter sensors."""
    coordinator: SungrowInverterCoordinator = hass.data[DOMAIN][entry.entry_id]

    sensors = [
        SungrowSensor(
            coordinator,
            "total_active_power",
            "Total Active Power",
            UnitOfPower.WATT,
            SensorDeviceClass.POWER,
            SensorStateClass.MEASUREMENT,
        ),
        SungrowSensor(
            coordinator,
            "total_energy",
            "Total Energy",
            UnitOfEnergy.KILO_WATT_HOUR,
            SensorDeviceClass.ENERGY,
            SensorStateClass.TOTAL_INCREASING,
        ),
        SungrowSensor(
            coordinator,
            "daily_energy",
            "Daily Energy",
            UnitOfEnergy.KILO_WATT_HOUR,
            SensorDeviceClass.ENERGY,
            SensorStateClass.TOTAL_INCREASING,
        ),
        SungrowSensor(
            coordinator,
            "meter_power",
            "Meter Power",
            UnitOfPower.WATT,
            SensorDeviceClass.POWER,
            SensorStateClass.MEASUREMENT,
        ),
        SungrowSensor(
            coordinator,
            "total_import_energy",
            "Total Import Energy",
            UnitOfEnergy.KILO_WATT_HOUR,
            SensorDeviceClass.ENERGY,
            SensorStateClass.TOTAL_INCREASING,
        ),
        SungrowSensor(
            coordinator,
            "dc_voltage_1",
            "DC Voltage 1",
            UnitOfElectricPotential.VOLT,
            SensorDeviceClass.VOLTAGE,
            SensorStateClass.MEASUREMENT,
        ),
        SungrowSensor(
            coordinator,
            "dc_current_1",
            "DC Current 1",
            UnitOfElectricCurrent.AMPERE,
            SensorDeviceClass.CURRENT,
            SensorStateClass.MEASUREMENT,
        ),
        SungrowSensor(
            coordinator,
            "inverter_temperature",
            "Inverter Temperature",
            UnitOfTemperature.CELSIUS,
            SensorDeviceClass.TEMPERATURE,
            SensorStateClass.MEASUREMENT,
        ),
    ]

    async_add_entities(sensors)


class SungrowSensor(CoordinatorEntity, SensorEntity):
    """Representation of a Sungrow Inverter sensor."""

    def __init__(
        self,
        coordinator: SungrowInverterCoordinator,
        data_key: str,
        name: str,
        unit: str,
        device_class: SensorDeviceClass | None,
        state_class: SensorStateClass | None,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._data_key = data_key
        self._attr_name = f"Sungrow {name}"
        self._attr_unique_id = f"{coordinator.ip_address}_{data_key}"
        self._attr_native_unit_of_measurement = unit
        self._attr_device_class = device_class
        self._attr_state_class = state_class

    @property
    def device_info(self):
        """Return device information."""
        return {
            "identifiers": {(DOMAIN, self.coordinator.ip_address)},
            "name": f"Sungrow Inverter ({self.coordinator.ip_address})",
            "manufacturer": "Sungrow",
            "model": "SG Series Inverter",
        }

    @property
    def native_value(self):
        """Return the state of the sensor."""
        return self.coordinator.data.get(self._data_key)

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return (
            self.coordinator.last_update_success
            and self._data_key in self.coordinator.data
        )
