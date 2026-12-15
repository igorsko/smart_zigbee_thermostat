# A1 carrier PCB placement specification

Status: mechanical and electrical planning only; not a fabrication release.

## Preliminary envelope

Use an 80 × 60 mm, two-layer FR4 carrier (1.6 mm, 35 µm copper).
Coordinates below are relative to the carrier upper-left corner, in mm.
Four proposed NPTH holes: (4,4), (76,4), (4,56), (76,56), diameter 3.2 mm.
Keep copper away from screw heads and verify enclosure standoff dimensions.

## DevKit sockets

Use the existing two 1×16 female sockets, pitch 2.54 mm and pin span 38.10 mm.
Provisional row spacing is 22.86 mm. Do not lock placement until the exact
DevKit revision, row spacing, pin-one orientation and antenna-end offset have
been checked against the manufacturer's mechanical drawing and actual board.

Place DevKit near a carrier edge, antenna extending beyond that edge.
Reserve a 15 mm antenna clearance region pending exact module guidance.
No copper, traces, components or metal enclosure hardware in that region.
Keep USB connectors accessible. Verify overhang and connector insertion space.

## Placement order

1. DevKit sockets, antenna exclusion and USB access.
2. J4 at a free edge, K1 adjacent; keep its contact nets separate from logic copper.
3. Q1, D1 and JP1 close to the coil circuit; R1/R2 close to Q1.
4. C1/C2 near respective supply entry/load; reserve bulk capacitor space.
5. J2 near the edge; keep R3/R4 near SDA/SCL.
6. SW1 and D2 on accessible edge; TP1–TP6 accessible with DevKit installed.
7. Check courtyard collisions, mounting clearance and cable bend radius.

Starting routing widths: 0.25 mm signal and 0.50 mm supply. These are layout
defaults, not verified current/thermal ratings. Bottom ground plane must
exclude antenna and isolated contact area. Do not treat this arrangement as
a mains-rated isolation barrier.

## Electrical budget

K1 nominal coil load: 5 V / 167 Ω ≈ 30 mA, 150 mW.
Additional current includes DevKit radio peaks, status LED, I2C loads
and regulator losses. Actual source capability and peak current are unknown.
At 3.3 V, a 1 kΩ LED resistor limits current to at most 3.3 mA;
each 4.7 kΩ I2C pull-up draws at most about 0.70 mA when low.
C1/C2 are 100 nF bypass capacitors, not bulk energy storage.
Reserve space for a candidate 47–100 µF capacitor, but do not change the
schematic until USB inrush, supply topology and measured droop are reviewed.

For a hypothetical unsupported 30 mA step, ΔV = I Δt / C:
100 µF gives 0.3 V droop in 1 ms. This is a conservative illustrative
capacitor-only calculation, not a prediction of the actual USB supply.

## Release checklist

- Verify exact DevKit mechanical drawing and physical board.
- Verify diode manufacturer/orderable part, relay footprint and switch/terminal dimensions.
- Check voltage/current budget, USB inrush and radio/relay simultaneous load.
- Generate native board from schematic netlist; verify footprint identity and net mapping.
- Route, run DRC and inspect 3D assembly; no exemptions for unrouted nets.
- Test reset and relay behavior using low-voltage dummy load only; JP1 absent initially.
- No appliance connection or manufacturing release from this planning document.

Reference links (carried forward from earlier review; drawing not independently
rechecked in this change):
- https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html
- https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32c6/pcb-layout-design.html
