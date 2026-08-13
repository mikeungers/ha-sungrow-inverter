# Sungrow Inverter Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/custom-components/hacs)

Home Assistant integration for Sungrow SG Series Inverters via Modbus TCP. This integration allows you to monitor your Sungrow inverter locally without cloud dependencies.

## Features

- **Local Communication**: Direct Modbus TCP connection to your inverter - no cloud required
- **Real-time Monitoring**: Track power production, energy generation, and inverter status
- **Multiple Sensors**: Access to key inverter metrics including:
  - Total Active Power (W)
  - Total Energy Production (kWh)
  - Daily Energy Production (kWh)
  - Grid Meter Power (W)
  - Total Import Energy (kWh)
  - DC Voltage and Current
  - Inverter Temperature

## Supported Devices

This integration is designed for Sungrow SG Series Inverters with Modbus TCP support, including but not limited to:
- SG5K-D
- SG8K-D
- SG10KTL-M
- SG12KTL-M
- And other SG series models with Modbus TCP

## Prerequisites

### Enable Modbus TCP on Your Inverter

1. Access your inverter's configuration interface
2. Enable Modbus TCP communication
3. Note the IP address assigned to your inverter
4. Default Modbus port is 502
5. Default Device ID (Slave ID) is 1

## Installation

### HACS (Recommended)

1. Open HACS in Home Assistant
2. Go to "Integrations"
3. Click the three dots in the top right corner
4. Select "Custom repositories"
5. Add this repository URL: `https://github.com/mikeungers/ha-sungrow-inverter`
6. Select category "Integration"
7. Click "Add"
8. Find "Sungrow Inverter" in the integration list
9. Click "Download"
10. Restart Home Assistant

### Manual Installation

1. Download the [latest release](https://github.com/mikeungers/ha-sungrow-inverter/releases)
2. Copy the `custom_components/sungrow_inverter/` directory to your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant

## Setup

1. Go to **Settings** → **Devices & Services**
2. Click **+ Add Integration**
3. Search for "Sungrow Inverter"
4. Enter your inverter's connection details:
   - **IP Address**: The IP address of your inverter
   - **Port**: Modbus TCP port (default: 502)
   - **Device ID**: Modbus slave ID (default: 1)
5. Click **Submit**

The integration will automatically discover and create sensors for your inverter.

## Available Sensors

| Sensor | Description | Unit |
|--------|-------------|------|
| Total Active Power | Current power output | W |
| Total Energy | Lifetime energy production | kWh |
| Daily Energy | Today's energy production | kWh |
| Meter Power | Grid meter power reading | W |
| Total Import Energy | Total energy imported from grid | kWh |
| DC Voltage 1 | DC input voltage (string 1) | V |
| DC Current 1 | DC input current (string 1) | A |
| Inverter Temperature | Internal temperature | °C |

## Troubleshooting

### Connection Issues

- **Cannot connect**: Verify the IP address is correct and the inverter is reachable on your network
- **Timeout errors**: Check that Modbus TCP is enabled on the inverter
- **Wrong data**: Verify the Device ID (Slave ID) matches your inverter's configuration

### Data Issues

- **Missing sensors**: Some sensors may not be available on all inverter models
- **Incorrect values**: Check the Modbus register mapping for your specific inverter model

## Configuration

The integration polls the inverter every 5 seconds by default. This interval is optimized for real-time monitoring without overwhelming the inverter.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Credits

This integration is based on:
- [ha-anker-solix-official](https://github.com/anker-charging/ha-anker-solix-official) - Reference structure
- [evcc](https://github.com/evcc-io/evcc) - Modbus register mapping

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Disclaimer

This is an unofficial integration and is not affiliated with or endorsed by Sungrow Power Supply Co., Ltd.
