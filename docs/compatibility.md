# Compatibility matrix

No devices have passed bench validation yet. A device's inclusion below does not imply compatibility.

| Category | Device or integration | Status |
| --- | --- | --- |
| MCU | ESP32-C6 | Intended target; build pending |
| Heating appliance | Thermorossi Slimquadro 9 Evo | Intended test case; electrical and functional validation pending |
| Zigbee sensors | Commercial temperature sensors | Exact models to be recorded during bench testing |
| Coordinator software | Zigbee2MQTT | Not tested |
| Coordinator software | ZHA | Not tested |
| Home Assistant | MQTT discovery | Planned |

For each sensor record model, firmware, coordinator software/version, endpoint, direct report support, whether original bindings remain functional, observed reporting interval, recovery after reboot and test date. Do not publish private device identifiers or keys.

Use [bench-test.md](bench-test.md) for acceptance criteria. Report build results separately from hardware test results.
