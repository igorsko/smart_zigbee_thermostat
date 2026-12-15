#!/usr/bin/env python3
"""Check installed KiCad footprint existence and physical pad numbers for A1."""
import argparse
from pathlib import Path
from migrate_kicad_symbols import parse, children, child

def atom(value):
    return str(value).strip('"')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("/usr/share/kicad/footprints"))
    parser.add_argument("--schematic", type=Path, default=Path("hardware/kicad/a1_carrier.kicad_sch"))
    args = parser.parse_args()
    schematic = parse(args.schematic.read_text())
    failures = []
    for symbol in children(schematic, "symbol"):
        props = {atom(p[1]): atom(p[2]) for p in children(symbol, "property")}
        ref = props.get("Reference", "")
        if ref.startswith("#"):
            continue
        footprint = props.get("Footprint", "")
        pins = {atom(p[1]) for p in children(symbol, "pin")}
        if ":" not in footprint:
            failures.append(f"{ref}: no footprint")
            continue
        lib, name = footprint.split(":", 1)
        path = args.root / (lib + ".pretty") / (name + ".kicad_mod")
        if not path.is_file():
            failures.append(f"{ref}: missing {footprint}")
            continue
        pads = {atom(p[1]) for p in children(parse(path.read_text()), "pad")} - {""}
        print(f"{ref}: {footprint}: pins={sorted(pins)} pads={sorted(pads)}")
        if pins != pads:
            failures.append(f"{ref}: pin/pad mismatch {sorted(pins ^ pads)}")
    if failures:
        raise SystemExit("\n".join(failures))

if __name__ == "__main__":
    main()
