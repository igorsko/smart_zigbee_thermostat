#!/usr/bin/env python3
"""Report exact library symbols and pin geometry; do not modify the design."""
from pathlib import Path
from migrate_kicad_symbols import parse, children, child, emit

LIBRARY = Path("/usr/share/kicad/symbols")
CANDIDATES = {
    "Transistor_FET": ("AO3400A", "AO3400", "Q_NMOS_GSD"),
    "Device": ("Q_NMOS_GSD",),
    "Relay": ("G5V-1", "G5V_1"),
    "power": ("GND", "+3V3", "VBUS"),
}

for library, names in CANDIDATES.items():
    path = LIBRARY / f"{library}.kicad_sym"
    if not path.exists():
        print(f"Missing library: {path}")
        continue
    root = parse(path.read_text(encoding="utf-8"))
    for symbol in children(root, "symbol"):
        name = symbol[1].strip('"')
        if any(candidate.lower() in name.lower() for candidate in names):
            print(f"BEGIN_SYMBOL {library}:{name}")
            print(emit(symbol))
            print("END_SYMBOL")
