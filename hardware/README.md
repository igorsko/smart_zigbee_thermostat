# Hardware revision A — design baseline

Status: concept, not a released schematic or installation guide. First prototype is USB-powered and receive-only. No appliance connection.

## Architecture

5 V certified external USB supply -> ESP32-C6-DevKitC-1 -> optional I2C peripherals and separately enabled relay driver -> isolated dry contact. No mains voltage on controller PCB. The first appliance profile uses one normally-open contact only. A second relay is deferred to a future universal variant; no simultaneous Thermorossi inputs.

## Prototype A0

Use official ESP32-C6-DevKitC-1 v1.2 with integrated antenna, USB data cable and two existing Zigbee sensors. Do not mount near hot surfaces or inside metal stove chassis. No relay fitted. Validate radio range and direct reporting first.

## Prototype A1 (bench only)

Candidate: 5 V monostable signal relay with COM/NO/NC, low-level contact rating appropriate to the measured appliance input, transistor driver, gate/base pulldown, flyback suppression, independent hardware enable default disabled, decoupling and protected terminals. Relay rating and isolation category remain open until appliance input characteristics are confirmed. NC is not approved for Thermorossi; use NO as specified by manufacturer. Loss of power opens the contact and may restore higher output, not shut down the appliance. No assertion of fail-safe shutdown.

Optional I2C sensor SHT40 on a remote ventilated daughterboard; optional RTC with battery, display and local button. Keep sensor away from relay, MCU heat and stove radiation. No local sensor used as an automatic fallback without explicit configuration.

## PCB direction

KiCad carrier for DevKit prototype first; later ESP32-C6-WROOM-1 based PCB if radio and thermal tests pass. Reserve antenna keepout per module documentation; separate contact and logic zones; no shared ground on appliance terminals. Final creepage, clearance, enclosure, strain relief and contact rating require electrical review. No PCB fabrication files yet.

See [BOM](bom/rev-a.csv), [interface](thermorossi-interface.md), [bench gates](validation.md).
