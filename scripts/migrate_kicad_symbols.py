#!/usr/bin/env python3
"""Replace simple draft symbols with installed KiCad library definitions.

Preserve pin numbers and existing wire endpoints by relocating wire ends.
Refuse ambiguous pin layouts rather than guessing. Run on a backup first.
"""
import argparse
import re
from pathlib import Path

TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+')

def parse(text):
    stack = []
    root = []
    for token in TOKEN.findall(text):
        if token == "(":
            node = []
            (stack[-1] if stack else root).append(node)
            stack.append(node)
        elif token == ")":
            stack.pop()
        else:
            stack[-1].append(token)
    if stack or len(root) != 1:
        raise ValueError("Malformed document")
    return root[0]

def emit(node):
    if not isinstance(node, list):
        return node
    return "(" + " ".join(emit(x) for x in node) + ")"

def children(node, key):
    return [x for x in node if isinstance(x, list) and x[0] == key]

def child(node, key):
    return children(node, key)[0]

def pins(symbol):
    result = {}
    for unit in children(symbol, "symbol"):
        for pin in children(unit, "pin"):
            number = child(pin, "number")[1]
            if number in result:
                raise ValueError("Duplicate pin: " + number)
            result[number] = tuple(float(v) for v in child(pin, "at")[1:3])
    return result

# Start with unambiguous two-pin passive symbols; other parts require review.
MAPPING = {"Resistor": "Device:R", "Capacitor": "Device:C",
           "Diode": "Device:D_Schottky", "LED": "Device:LED",
           "Switch": "Switch:SW_Push", "Jumper": "Jumper:Jumper_2_Open",
           "I2C_4": "Connector_Generic:Conn_01x04",
           "Dry_contact_2": "Connector_Generic:Conn_01x02"}

def migrate(path, libraries):
    root = parse(path.read_text())
    embedded = child(root, "lib_symbols")
    for old, new in MAPPING.items():
        old_id = '"SZT:' + old + '"'
        old_symbol = next((x for x in children(embedded, "symbol")
                           if x[1] == old_id), None)
        if old_symbol is None:
            continue
        library, name = new.split(":")
        source = parse((libraries / (library + ".kicad_sym")).read_text())
        symbol = next(x for x in children(source, "symbol") if x[1] == '"' + name + '"')
        if children(symbol, "extends"):
            raise ValueError("Derived symbol requires explicit review: " + new)
        before, after = pins(old_symbol), pins(symbol)
        if set(before) != set(after):
            raise ValueError("Pin mismatch: " + new)
        symbol[1] = '"' + new + '"'
        for instance in children(root, "symbol"):
            lib_id = child(instance, "lib_id")
            if lib_id[1] != old_id:
                continue
            at = child(instance, "at")
            x, y = map(float, at[1:3])
            if float(at[3]) != 0:
                raise ValueError("Unexpected rotation")
            # Find a cardinal rotation preserving both pin directions.
            def rotate(p, angle):
                a, b = p
                return [(a,b),(-b,a),(-a,-b),(b,-a)][angle]
            # Preserve the side of every terminal and its vertical order.
            # Connector symbols can have a different vertical origin.
            candidates = []
            for i in range(4):
                rotated = {n: rotate(after[n], i) for n in before}
                if not all(before[n][0] * rotated[n][0] > 0 for n in before):
                    continue
                shifts = {round(before[n][1] - rotated[n][1], 4) for n in before}
                if len(shifts) == 1:
                    candidates.append((i, shifts.pop()))
            if len(candidates) != 1:
                raise ValueError("Cannot preserve pin layout: " + new)
            angle, shift = candidates[0]
            at[2] = str(round(y - shift, 4))
            for number, p in before.items():
                previous = (round(x+p[0], 4), round(y-p[1], 4))
                a,b = rotate(after[number], angle)
                replacement = (round(x+a, 4), round(y-b-shift, 4))
                matches = []
                for wire in children(root, "wire"):
                    for point in children(child(wire, "pts"), "xy"):
                        if tuple(round(float(v),4) for v in point[1:3]) == previous:
                            matches.append(point)
                if len(matches) != 1:
                    raise ValueError("Expected one wire endpoint: " + new)
                matches[0][1:] = [str(v) for v in replacement]
            at[3] = str(angle * 90)
            lib_id[1] = symbol[1]
        embedded.remove(old_symbol)
        embedded.append(symbol)
    path.write_text("(kicad_sch\n" + "\n".join(emit(x) for x in root[1:]) + "\n)\n")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schematic", type=Path)
    parser.add_argument("--libraries", type=Path, default=Path("/usr/share/kicad/symbols"))
    args = parser.parse_args()
    migrate(args.schematic, args.libraries)
