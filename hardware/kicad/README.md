# A1 editable schematic

Open a1_carrier.kicad_sch in KiCad 10.0.9. This is a USB-powered, low-voltage dummy-load prototype only. No appliance connection or PCB fabrication is approved.

## Datasheet review — 2026-12-15

Reference board: Espressif ESP32-C6-DevKitC-1 v1.2. The published J1/J3 tables agree with the draft header mapping. Connected pins:

| Header | Function |
|---|---|
| J1.1 | 3.3 V |
| J1.5 / J1.6 | GPIO6 SDA / GPIO7 SCL |
| J1.10 / J1.11 | GPIO10 button / GPIO11 LED |
| J1.14 / J1.15 | 5 V / ground |
| J3.10 | GPIO18 relay request |
| J3.1 / J3.12 / J3.15 | Ground |

Selected GPIOs are outside the documented strapping set. This does not establish reset-time output behavior; measure it on the actual board. Header power pins are modeled as sources for the USB-powered carrier configuration only. No parallel external supply. Verify actual header voltage and available current.

Source: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html (accessed 2026-12-15, no separate publication date shown).

### Q1 — AO3400A

SOT-23 N-MOSFET, 30 V drain-source rating, maximum on-resistance 48 mΩ at 2.5 V gate drive. Datasheet top-view orientation agrees with gate/source/drain pin sequence 1/2/3 used by KiCad. At 30 mA nominal coil current the calculated conduction loss is approximately 43 µW using 48 mΩ; this is a design estimate, not a measured result. Verify footprint orientation and gate behavior at startup.

Source: https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf (rev 3.1, July 2023, p. 1; accessed 2026-12-15).

### K1 — G5V-1 DC5

Manufacturer drawing (bottom view, p. 4) confirms coil terminals 2 and 9, NC 1, NO 10, interconnected common terminals 5 and 6. Coil nominal 5 V, 167 Ω, 30 mA, 150 mW; standard pickup specification 80% of rated voltage at 23 °C (4 V). Measure actual pickup margin, supply sag and release time with flyback diode. The manufacturer gives a reference low-load reliability point of 1 mA at 5 V DC, not an unconditional minimum-load guarantee. Its continuous-energization precaution requires evaluation for the intended duty cycle. Verify exact orderable variant and availability. Appliance input characteristics are not established.

Source: https://components.omron.com/eu-en/sites/components.omron.com.eu/files/datasheet_pdf/K048-E1.pdf (K048-E1-08, November 2022, pp. 1, 2, 4; accessed 2026-12-15).

## Remaining release gates

- Compare actual KiCad footprint pad positions and numbering with manufacturer mechanical drawings, including DevKit socket spacing and orientation.
- Select an exact SS14 manufacturer part and verify package, polarity and ratings.
- Verify supply budget, decoupling, startup/reset behavior, relay pickup/release and continuous duty on a dummy load.
- Keep JP1 physically absent until controlled bench testing.
- No appliance connection without independent review of its interface voltage/current and failure behavior. Opening the relay does not imply safe stove shutdown.
- ERC and netlist equivalence are not physical validation or safety approval. No PCB or manufacturing release.
