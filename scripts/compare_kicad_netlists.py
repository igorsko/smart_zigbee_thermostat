#!/usr/bin/env python3
"""Compare electrical connectivity, ignoring generated net IDs and metadata."""
import sys
import xml.etree.ElementTree as ET


def connectivity(path):
    root = ET.parse(path).getroot()
    result = set()
    for net in root.findall("./nets/net"):
        nodes = frozenset((n.attrib["ref"], n.attrib["pin"])
                          for n in net.findall("node")
                          if not n.attrib["ref"].startswith("#PWR"))
        if nodes:
            result.add(nodes)
    if not result:
        raise ValueError(f"No nets in {path}")
    return result


if __name__ == "__main__":
    before, after = map(connectivity, sys.argv[1:])
    if before != after:
        print("Lost connections:", sorted(map(sorted, before - after)))
        print("Added connections:", sorted(map(sorted, after - before)))
        sys.exit(1)
    print(f"Connectivity preserved: {len(before)} nets")
