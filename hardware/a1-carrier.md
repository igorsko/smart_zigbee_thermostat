# A1 carrier design — bench only

Use the A0 ESP32-C6-DevKitC-1 as a replaceable module. Do not duplicate its regulator, USB-C CC resistors or USB programming interface on the first carrier. This lowers assembly risk and allows testing before a custom radio PCB.

## Design constraints

- Supply the DevKit through its USB connector; do not connect an independent source to the 5 V or 3.3 V headers at the same time.
- The initial carrier has only low-voltage logic and a dummy-load relay output. Do not attach an appliance.
- Provide physical removal of relay power (normally absent jumper) independent of software. No firmware-controlled enable can substitute for this bench interlock.
- The output has no shared conductor with the controller supply. Final contact ratings, isolation and PCB clearances depend on verified appliance input characteristics.
- The final appliance interface must not be approved solely on a successful ERC/DRC.

## Candidate signals

| Function | Candidate GPIO | Notes |
| --- | --- | --- |
| Relay request | 18 | External pulldown; verify actual DevKit pinout and reset behavior |
| I2C SDA | 6 | Optional 3.3 V peripherals |
| I2C SCL | 7 | Optional 3.3 V peripherals |
| Local button | 10 | Active low; external pullup |
| Status | 11 | External LED and series resistor |

Do not use native USB pins or boot strapping pins for relay control. Verify candidate assignments against the exact board revision before wiring.

## Relay driver candidate

A low-side logic-level N-channel MOSFET drives a 5 V monostable relay coil. Provide a gate series resistor, external gate pulldown and reverse-biased flyback diode across the coil. Separate relay power through removable enable jumper. The unpowered contact is open. This is a bench architecture only; the appliance may restore higher output when its modulation contact opens.

Candidate parts to review: Omron G5V-1 DC5, AO3400A, SS14. No claim of appliance compatibility. Verify coil current, MOSFET on-resistance at 3.3 V drive, minimum contact switching load, diode current and voltage, actual supply headroom and temperature rise using manufacturer datasheets.

## Optional peripherals

I2C connector: 3.3 V, ground, SDA, SCL. One pair of bus pullups, sized for measured bus capacitance and frequency. No 5 V pullups. Temperature sensing on a remote ventilated module, not beside the regulator or relay. RTC and display deferred until needed.

## Release gates

1. Confirm board revision, datasheets, pin mapping and supply budget.
2. Create editable KiCad schematic with test points and documented component footprints.
3. Run ERC; resolve violations without blanket exclusions.
4. Test with dummy load and verify boot/reset/power-loss behavior.
5. Review the intended appliance connection with qualified personnel before any installation.

No circuit has been built or electrically tested.
