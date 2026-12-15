#!/usr/bin/env python3
"""Generate a provisional, partially routed KiCad board, never fabrication files.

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
    "R2": (44, 27, 0), "Q1": (50, 25, 0),
    "D1": (57, 17, 0), "K1": (59, 27, 0),
    "J4": (74, 46, 90), "C1": (48, 19, 0),
    "C2": (42, 34, 0), "J2": (7, 34, 0),
    "R3": (18, 52, 0), "R4": (24, 52, 0),
    "R5": (44, 43, 0), "SW1": (43, 49, 0),
    "R6": (53, 47, 0), "D2": (53, 52, 0),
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

    for index, (x, y) in enumerate(((4, 8), (76, 8), (4, 56), (76, 56)), 1):
        fp = load("MountingHole:MountingHole_3.2mm_M3")
        fp.SetReference(f"H{index}")
        fp.SetPosition(point(x, y))
        board.Add(fp)

    corners = ((0, 0), (80, 0), (80, 60), (0, 60))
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

    # First routing pass: short, explicit same-net links. Coordinates below
    # are board-relative millimetres. DRC checks every generated segment.
    # No connections to the appliance or fabrication approval are implied.
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}

    def connect(a, b, layer, width, bends=(), end_via=None):
        def pad(key):
            ref, number = key.split(".")
            return next(p for p in footprints[ref].Pads() if p.GetNumber() == number)
        start, end = pad(a), pad(b)
        if start.GetNetCode() <= 0 or start.GetNetCode() != end.GetNetCode():
            raise ValueError(f"Refusing cross-net connection {a} -> {b}")
        destination = end.GetPosition()
        if end_via is not None:
            if layer != pcb.B_Cu:
                raise ValueError("End via is intended for back-to-front routing")
            destination = point(*end_via)
            via = pcb.PCB_VIA(board)
            via.SetPosition(destination)
            via.SetWidth(pcb.FromMM(0.65))
            via.SetDrill(pcb.FromMM(0.30))
            via.SetViaType(pcb.VIATYPE_THROUGH)
            via.SetLayerPair(pcb.F_Cu, pcb.B_Cu)
            via.SetNetCode(start.GetNetCode())
            board.Add(via)
            stub = pcb.PCB_TRACK(board)
            stub.SetStart(destination)
            stub.SetEnd(end.GetPosition())
            stub.SetWidth(pcb.FromMM(width))
            stub.SetLayer(pcb.F_Cu)
            stub.SetNetCode(start.GetNetCode())
            board.Add(stub)
        vertices = [start.GetPosition(), *(point(*xy) for xy in bends), destination]
        for first, last in zip(vertices, vertices[1:]):
            if first == last:
                continue
            track = pcb.PCB_TRACK(board)
            track.SetStart(first)
            track.SetEnd(last)
            track.SetWidth(pcb.FromMM(width))
            track.SetLayer(layer)
            track.SetNetCode(start.GetNetCode())
            board.Add(track)

    # Local relay driver, LED and jumper supply.
    connect("R6.2", "D2.2", pcb.F_Cu, 0.25)
    connect("R1.2", "Q1.1", pcb.F_Cu, 0.25)
    connect("R1.2", "R2.1", pcb.F_Cu, 0.25, ((43.0875, 24.825),))
    connect("R2.2", "Q1.2", pcb.F_Cu, 0.30)
    connect("JP1.1", "TP1.1", pcb.F_Cu, 0.40)
    connect("JP1.1", "C1.1", pcb.F_Cu, 0.40,
            ((41, 13), (41, 19), (47.05, 19)))
    connect("JP1.2", "D1.1", pcb.F_Cu, 0.40)
    connect("K1.5", "K1.6", pcb.B_Cu, 0.40)
    connect("K1.6", "J4.1", pcb.B_Cu, 0.40, ((68, 42), (70, 46)))
    connect("K1.10", "J4.2", pcb.B_Cu, 0.40,
            ((71, 27), (74, 30)))
    connect("J1.1", "TP2.1", pcb.F_Cu, 0.30, ((38, 4), (50, 4)))
    connect("J1.15", "J3.15", pcb.B_Cu, 0.40)
    connect("J2.2", "J3.12", pcb.B_Cu, 0.30)
    connect("J2.2", "J3.15", pcb.B_Cu, 0.30, ((9.5, 36.54), (9.5, 41.56)))
    connect("J1.10", "R5.2", pcb.B_Cu, 0.25,
            ((38, 28.86), (46, 36)), end_via=(46, 43))
    connect("R5.2", "SW1.1", pcb.F_Cu, 0.25)
    connect("J3.10", "R1.1", pcb.F_Cu, 0.25,
            ((24, 28.86), (29, 25.05), (37, 25.05), (40, 23)))
    # Additional local connections, separated from the dry-contact routing.
    connect("D1.2", "Q1.3", pcb.F_Cu, 0.40, ((59, 20), (56, 23), (53, 25)))
    connect("D1.2", "K1.9", pcb.F_Cu, 0.40, ((67, 25), (67, 29.54)))
    connect("D1.1", "K1.2", pcb.F_Cu, 0.40, ((54, 18), (54, 27), (56, 29.54)))
    connect("C2.1", "R5.1", pcb.F_Cu, 0.30)
    connect("R3.1", "R4.1", pcb.F_Cu, 0.30, ((17.0875, 55), (23.0875, 55)))
    connect("SW1.2", "D2.1", pcb.F_Cu, 0.30, ((43, 55), (52.0625, 55)))
    connect("J3.1", "J3.12", pcb.B_Cu, 0.40, ((15, 6), (15, 33.94)))
    # Third pass: establish additional logic paths and ground returns.
    connect("J1.15", "SW1.2", pcb.B_Cu, 0.40, ((40, 46), (40, 53.5)))
    connect("J1.15", "C2.2", pcb.B_Cu, 0.30, ((38, 38.42),),
            end_via=(44.5, 34))
    connect("J1.11", "R6.1", pcb.B_Cu, 0.25, ((38, 31.4), (52.0875, 45)),
            end_via=(52.0875, 45.5))
    connect("J1.5", "TP5.1", pcb.B_Cu, 0.25, ((39, 16.16), (65, 10)),
            end_via=(65, 9.0))
    connect("J1.6", "TP6.1", pcb.B_Cu, 0.25, ((39, 18.7), (70, 13)),
            end_via=(70, 9.0))
    connect("J2.3", "R3.2", pcb.F_Cu, 0.25, ((8.5, 39.08), (9.5, 46), (18.9125, 49)))
    connect("J2.4", "R4.2", pcb.B_Cu, 0.25, ((9, 44), (24.9125, 49)),
            end_via=(24.9125, 50.5))
    print("Third routing pass generated; inspect DRC before further routing")

    text = pcb.PCB_TEXT(board)
    text.SetText("A1 ROUTING DRAFT - NOT FOR FABRICATION")
    text.SetPosition(point(40, 58))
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
