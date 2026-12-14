# Smart Zigbee Thermostat

**An open-source, multi-room thermostat for pellet stoves, boilers and home heating.**

[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue.svg)](LICENSE) [![Status: pre-alpha](https://img.shields.io/badge/status-pre--alpha-orange.svg)](ROADMAP.md)

English | [Italiano](docs/it/README.md) | [Slovenščina](docs/sl/README.md)

Why control your heating using the temperature of just one room when you already have wireless temperature sensors throughout your home?

Smart Zigbee Thermostat aims to reuse your existing Zigbee sensors to make heating decisions locally, without a cloud account or an always-running Home Assistant server. It is designed around the ESP32-C6 and an isolated dry-contact interface for compatible heating appliances.

> **Development status:** pre-alpha. This is a design-stage project, not a working thermostat or an installation guide. No firmware release, sensor compatibility or appliance connection has been validated yet.

## Why this project?

- **Use the sensors you already own:** retain your existing Zigbee network rather than create a separate one.
- **Heat according to multiple rooms:** combine readings using a simple or weighted average, or prioritize a particular room.
- **Keep control local:** the intended direct Zigbee reporting mode should work without internet or Home Assistant, subject to device and network compatibility.
- **Upgrade existing heating:** use manufacturer-supported thermostat inputs rather than replace the appliance.
- **Respect pellet stove operating limits:** avoid unnecessary ignition cycles and preserve the original safety controls.

## How it is intended to work

```mermaid
flowchart TD
    A[Sitting room sensor] --> D[Local Zigbee thermostat]
    B[Bedroom sensor] --> D
    C[Kitchen sensor] --> D
    D --> E[Combine valid temperatures]
    E --> F[Thermostat and appliance policy]
    F --> G[Isolated dry contact]
    G --> H[Compatible heating appliance]
    D -. Optional supervision .-> I[Home Assistant]
```

The controller is intended to join your existing Zigbee network as a router. Compatible sensors would send temperature reports directly to it, while retaining their existing coordinator bindings. This is the first engineering milestone, not a demonstrated feature.

### Example: a multi-room thermostat

| Room | Temperature | Weight |
| --- | ---: | ---: |
| Living room | 22 °C | 50% |
| Kitchen | 20 °C | 20% |
| Bedroom | 18 °C | 30% |
| **Weighted temperature** | **20.4 °C** | **100%** |

The planned thermostat compares this result with a target temperature and applies the selected appliance policy. Stale or invalid readings must be excluded; loss of all valid measurements must trigger an explicit fault state.

## Planned features

| Feature | Status |
| --- | --- |
| Join an existing Zigbee network and receive direct sensor reports | First milestone |
| Multiple sensors, calibration and weighted temperature average | Planned |
| Local thermostat, hysteresis and fault handling | Planned |
| Weekly schedules and room priorities | Planned |
| Local web configuration and authenticated updates | Planned |
| Home Assistant and MQTT integration | Planned |
| Isolated dry-contact outputs and appliance profiles | Planned |
| Open hardware PCB and printable enclosure | Planned |

## Heating system compatibility

| System | Status |
| --- | --- |
| Thermorossi Slimquadro 9 Evo pellet stove | First intended test case; not validated |
| Other pellet stoves | Planned; model-specific review required |
| Boilers with compatible dry-contact thermostat inputs | Planned; not tested |
| Other heating or cooling systems | Future consideration |

The initial Thermorossi profile is intended for modulation through the manufacturer-supported thermostat input, not frequent on/off cycling. Exact electrical characteristics and failure behavior must be confirmed before any connection. The project never intends to interrupt appliance mains power or bypass its protective controls.

See the [compatibility matrix](docs/compatibility.md) for the latest recorded validation status.

## Hardware and getting started

The first bench experiment needs only an ESP32-C6 development board, a USB data cable, an existing Zigbee network and at least two commercial temperature sensors. **Do not connect a relay or heating appliance during this milestone.**

See the [bench test plan](docs/bench-test.md) for acceptance criteria and the [roadmap](ROADMAP.md) for development progress. Firmware installation instructions will be added when a reproducible build is available.

## Home Assistant integration

Home Assistant and MQTT discovery are planned for configuration, monitoring and coordination with other heating systems. Zigbee2MQTT and ZHA interoperability must be tested separately. The direct Zigbee control loop is intended to remain independent of these integrations.

## Safety and contribution

This is experimental software and hardware, not a certified safety controller. Any future appliance installation requires verification against the exact manufacturer documentation and qualified review. Do not use this repository as an installation guide.

Contributions are welcome through GitHub issues and focused pull requests. Sensor compatibility reports are especially useful once bench testing begins; never include network keys or private device identifiers.

## License

Source code is licensed under [GNU GPL v3](LICENSE). Hardware licensing and redistribution compatibility of third-party SDK components are still under review.
