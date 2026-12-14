# A1 editable schematic

Open a1_carrier.kicad_sch in KiCad (10.0.9 is the local target). The embedded symbols are original draft symbols; footprint mapping and visual layout require review. The diagram is for a low-voltage dummy load only. No appliance connection or PCB fabrication.

J1/J3 mapping follows Espressif's DevKitC-1 v1.2 guide: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32c6/esp32-c6-devkitc-1/user_guide.html (accessed 2026-12-14; no separate publication date shown).

AO3400A candidate: https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf (rev 3.1 July 2023; accessed 2026-12-14). Maximum specified on-resistance at 2.5 V gate drive is 48 mΩ.

G5V-1 candidate: https://web.tapr.org/product_docs/TUC52/g5v-1.pdf (Omron GC RLY6, September 1997; accessed 2026-12-14). Coil 5 V, nominal 30 mA; pin mapping derived from bottom view. Current manufacturer's PDF was inaccessible; confirm exact current part revision and minimum contact load before procurement. No appliance compatibility claim. Verify actual header voltage and coil pickup margin under USB load.

The jumper remains physically absent until dummy-load testing. Opening the relay does not imply safe stove shutdown. ERC checks connectivity, not electrical or thermal safety. No PCB or manufacturing release.
