#!/usr/bin/env python3
"""Compare original physical connectivity and verify explicitly added A1 probes."""
import sys
import xml.etree.ElementTree as ET

# Each probe must be on the existing net of the specified physical reference pin.
# These anchors deliberately do not depend on generated net names.
PROBES = {
    "TP1": ("J1", "14"),
    "TP2": ("J1", "1"),
    "TP3": ("J1", "15"),
    "TP4": ("J3", "10"),
    "TP5": ("J1", "5"),
    "TP6": ("J1", "6"),
}


def read_nets(path):
    root = ET.parse(path).getroot()
    result = []
    for net in root.findall("./nets/net"):
        nodes = frozenset((n.attrib["ref"], n.attrib["pin"])
                          for n in net.findall("node")
                          if not n.attrib["ref"].startswith("#PWR"))
        if nodes:
            result.append(nodes)
    if not result:
        raise ValueError(f"No nets in {path}")
    return result


def compare(before_path, after_path):
    before = set(read_nets(before_path))
    after = read_nets(after_path)
    for probe, anchor in PROBES.items():
        matches = [net for net in after if (probe, "1") in net]
        if len(matches) != 1 or anchor not in matches[0]:
            raise ValueError(f"{probe}: expected connection to {anchor}")
        print(f"{probe}: verified on net of {anchor}")
    original = {frozenset(node for node in net if node[0] not in PROBES)
                for net in after}
    if frozenset() in original:
        raise ValueError("Unexpected probe-only net")
    if before != original:
        print("Lost connections:", sorted(map(sorted, before - original)))
        print("Added connections:", sorted(map(sorted, original - before)))
        raise ValueError("Original physical connectivity changed")
    print(f"Connectivity preserved: {len(before)} nets; {len(PROBES)} probes verified")


if __name__ == "__main__":
    compare(*sys.argv[1:])
