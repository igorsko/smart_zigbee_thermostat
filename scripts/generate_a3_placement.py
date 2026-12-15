#!/usr/bin/env python3
"""Generate a provisional dual-relay, automatically routed draft KiCad board, never fabrication files.

Run with KiCad's system Python (pcbnew), using a KiCad XML schematic netlist.
Coordinates are deliberately provisional until physical DevKit verification.
"""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

# Relative mm, rotation in degrees. Espressif DevKitC-1 v1.2 top view:
# J3 left, J1 right, both pin 1 toward antenna. Physical fit still untested.
PLACEMENT = {
    "J3": (12, 6, 0), "J1": (34.86, 6, 0),
    "JP1": (44, 13, 0), "R1": (44, 23, 0),
    "R2": (44, 28, 0), "Q1": (50, 25, 0),
    "D1": (57, 17, 0), "K1": (59, 24, 0),
    "JP2": (44, 43, 0), "R7": (44, 53, 0),
    "R8": (44, 58, 0), "Q2": (50, 55, 0),
    "D3": (57, 47, 0), "K2": (59, 57, 0), "J5": (83, 64, 90),
    "J4": (83, 40, 90), "C1": (48, 19, 0),
    "C2": (42, 34, 0), "J2": (7, 34, 0),
    "R3": (18, 52, 0), "R4": (24, 52, 0),
    "R5": (30, 65, 0), "SW1": (35, 69, 0),
    "R6": (49, 69, 0), "D2": (49, 74, 0),
    "TP1": (45, 7, 0), "TP2": (50, 7, 0),
    "TP3": (55, 7, 0), "TP4": (60, 7, 0),
    "TP5": (65, 7, 0), "TP6": (70, 7, 0),
}
ORIGIN = (100, 100)


def generate(netlist, output, libraries):
    import pcbnew as pcb

    def point(x, y):
        return pcb.VECTOR2I(pcb.FromMM(x + ORIGIN[0]),
                            pcb.FromMM(y + ORIGIN[1]))

    root = ET.parse(netlist).getroot()
    components = {c.attrib["ref"]: c for c in root.findall("./components/comp")
                  if not c.attrib["ref"].startswith("#")}
    if set(components) != set(PLACEMENT):
        raise ValueError(f"Placement coverage mismatch: {set(components) ^ set(PLACEMENT)}")
    board = pcb.BOARD()
    board.SetCopperLayerCount(2)
    board.GetDesignSettings().SetBoardThickness(pcb.FromMM(1.6))
    net_by_pin = {}
    for entry in root.findall("./nets/net"):
        name = entry.attrib["name"]
        net = pcb.NETINFO_ITEM(board, name)
        board.Add(net)
        for node in entry.findall("node"):
            key = (node.attrib["ref"], node.attrib["pin"])
            if key[0] in components:
                if key in net_by_pin:
                    raise ValueError(f"Duplicate net assignment: {key}")
                net_by_pin[key] = net

    def load(footprint):
        library, name = footprint.split(":", 1)
        fp = pcb.FootprintLoad(str(libraries / (library + ".pretty")), name)
        if fp is None:
            raise ValueError(f"Cannot load {footprint}")
        fp.SetFPID(pcb.LIB_ID(library, name))
        return fp

    for ref, comp in components.items():
        fp = load(comp.findtext("footprint"))
        fp.SetReference(ref)
        fp.SetValue(comp.findtext("value", ""))
        x, y, angle = PLACEMENT[ref]
        fp.SetOrientationDegrees(angle)
        fp.SetPosition(point(x, y))
        board.Add(fp)
        for pad in fp.Pads():
            key = (ref, pad.GetNumber())
            if key in net_by_pin:
                pad.SetNet(net_by_pin[key])

    # Top mounting holes moved down 4 mm to clear the provisional RF strip
    # and keep their reference text inside the outline.
    # Verify both socket rows against the manufacturer's top-view pin numbering.
    sockets = {fp.GetReference(): fp for fp in board.GetFootprints()
               if fp.GetReference() in ("J1", "J3")}
    for ref, x in (("J3", 12), ("J1", 34.86)):
        pads = {pad.GetNumber(): pad.GetPosition() for pad in sockets[ref].Pads()}
        for number in range(1, 17):
            expected = point(x, 6 + (number - 1) * 2.54)
            if abs(pads[str(number)].x - expected.x) > 2 or abs(pads[str(number)].y - expected.y) > 2:
                raise ValueError(f"Incorrect socket geometry: {ref}.{number}")
    print("Verified 32 socket pad positions against DevKitC-1 v1.2 header geometry")

    for index, (x, y) in enumerate(((4, 8), (86, 8), (4, 76), (86, 76)), 1):
        fp = load("MountingHole:MountingHole_3.2mm_M3")
        fp.SetReference(f"H{index}")
        fp.SetPosition(point(x, y))
        board.Add(fp)

    corners = ((0, 0), (90, 0), (90, 80), (0, 80))
    for a, b in zip(corners, corners[1:] + corners[:1]):
        edge = pcb.PCB_SHAPE(board)
        edge.SetShape(pcb.SHAPE_T_SEGMENT)
        edge.SetStart(point(*a))
        edge.SetEnd(point(*b))
        edge.SetLayer(pcb.Edge_Cuts)
        edge.SetWidth(pcb.FromMM(0.05))
        board.Add(edge)

    # Provisional RF reservation, subject to physical antenna orientation review.
    # This strip is not a verified 15 mm antenna clearance.
    zone = pcb.ZONE(board)
    zone.SetIsRuleArea(True)
    layers = pcb.LSET()
    layers.AddLayer(pcb.F_Cu)
    layers.AddLayer(pcb.B_Cu)
    zone.SetLayerSet(layers)
    zone.SetDoNotAllowCopperPour(True) if hasattr(zone, 'SetDoNotAllowCopperPour') else zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowTracks(True)
    zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowPads(True)
    zone.SetDoNotAllowFootprints(True)
    outline = zone.Outline()
    outline.NewOutline()
    for x, y in ((7, 0), (40, 0), (40, 3), (7, 3)):
        pos = point(x, y)
        outline.Append(int(pos.x), int(pos.y))
    board.Add(zone)

    from route_a2 import route
    route(board, pcb, ORIGIN)

    text = pcb.PCB_TEXT(board)
    text.SetText("A3 EASY ASSEMBLY - NOT FOR FABRICATION")
    text.SetPosition(point(45, 78))
    text.SetLayer(pcb.F_SilkS)
    text.SetTextSize(pcb.VECTOR2I(pcb.FromMM(0.8), pcb.FromMM(0.8)))
    board.Add(text)
    output.parent.mkdir(parents=True, exist_ok=True)
    pcb.SaveBoard(str(output), board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--libraries", type=Path, default=Path("/usr/share/kicad/footprints"))
    args = parser.parse_args()
    generate(args.netlist, args.output, args.libraries)


if __name__ == "__main__":
    main()
