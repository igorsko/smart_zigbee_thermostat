#!/usr/bin/env python3
"""Generate a provisional dual-relay, automatically routed draft KiCad board, never fabrication files.

Run with KiCad's system Python (pcbnew), using a KiCad XML schematic netlist.
Coordinates are deliberately provisional until physical DevKit verification.
"""
import argparse
import subprocess
from pathlib import Path
import xml.etree.ElementTree as ET

# Relative mm, rotation in degrees. Espressif DevKitC-1 v1.2 top view:
# J3 left, J1 right, both pin 1 toward antenna. Physical fit still untested.
PLACEMENT = {
    "J3": (12, 6, 0), "J1": (34.86, 6, 0),
    "JP1": (44, 13, 0), "R1": (41, 22, 0),
    "R2": (41, 28, 0), "Q1": (53, 25, 0),
    "D1": (60, 17, 0), "K1": (62, 24, 0),
    "JP2": (44, 43, 0), "R7": (41, 52, 0),
    "R8": (41, 58, 0), "Q2": (53, 55, 0),
    "D3": (60, 47, 0), "K2": (62, 54, 0),
    "J4": (83, 35, 90), "J5": (83, 65, 90),
    "C1": (49, 13, 0), "C2": (26, 49, 0),
    "J2": (7, 34, 0),
    "R3": (7, 49, 0), "R4": (7, 55, 0),
    "R5": (17, 63, 0), "SW1": (30, 69, 0),
    "R6": (45, 68, 0), "D2": (56, 68, 0),
    "TP1": (45, 7, 0), "TP2": (51, 7, 0),
    "TP3": (57, 7, 0), "TP4": (63, 7, 0),
    "TP5": (69, 7, 0), "TP6": (75, 7, 0),
}
ORIGIN = (100, 100)


def generate(netlist, output, libraries, back_cost=3, via_cost=60, freerouting_jar=None):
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

    # Keep reference designators, hide long value fields on the assembly side.
    for fp in board.GetFootprints():
        fp.Value().SetVisible(False)
    output.parent.mkdir(parents=True, exist_ok=True)
    if freerouting_jar is None:
        from route_a2 import route
        route(board, pcb, ORIGIN, back_cost=back_cost, via_cost=via_cost)
    else:
        dsn = output.with_suffix(".dsn")
        ses = output.with_suffix(".ses")
        ses.unlink(missing_ok=True)
        board.BuildConnectivity()
        if not pcb.ExportSpecctraDSN(board, str(dsn)):
            raise RuntimeError("KiCad DSN export failed")
        before = {fp.GetReference(): (fp.GetPosition().x, fp.GetPosition().y,
                  fp.GetOrientationDegrees()) for fp in board.GetFootprints()}
        subprocess.run(["java", "-jar", str(freerouting_jar.resolve()),
                        "-de", str(dsn.resolve()), "-do", str(ses.resolve()),
                        "-mp", "30", "-mt", "2", "-da",
                        "--gui.enabled=false", "--api_server.enabled=false",
                        "--user_data_path=" + str((output.parent / "freerouting-data").resolve())],
                       check=True, timeout=300)
        if not ses.is_file() or not ses.stat().st_size:
            raise RuntimeError("Freerouting produced no session")
        if not pcb.ImportSpecctraSES(board, str(ses)):
            raise RuntimeError("KiCad SES import failed")
        after = {fp.GetReference(): (fp.GetPosition().x, fp.GetPosition().y,
                 fp.GetOrientationDegrees()) for fp in board.GetFootprints()}
        if before != after:
            raise RuntimeError("Unexpected component placement change during SES import")
        print("Freerouting session imported successfully")

    # A bounded ground pour, leaving both relay/contact areas and RF strip outside.
    ground = board.FindNet("GND")
    if ground is None:
        raise ValueError("Missing GND net")
    plane = pcb.ZONE(board)
    plane.SetLayer(pcb.B_Cu)
    plane.SetNetCode(ground.GetNetCode())
    plane.SetLocalClearance(pcb.FromMM(0.35))
    plane.SetMinThickness(pcb.FromMM(0.25))
    plane.SetThermalReliefGap(pcb.FromMM(0.25))
    plane.SetThermalReliefSpokeWidth(pcb.FromMM(0.30))
    plane.Outline().NewOutline()
    # Keep the pour away from the narrow upper header and supply-capacitor
    # channels. Their ground connections are already implemented as tracks.
    # Retain thermal spokes in the central and lower logic area.
    for x, y in ((1,15),(56,15),(56,75),(38,75),(38,38),
                 (30,38),(30,75),(1,75)):
        p = point(x,y)
        plane.Outline().Append(int(p.x),int(p.y))
    board.Add(plane)
    board.BuildConnectivity()
    pcb.ZONE_FILLER(board).Fill(board.Zones())

    text = pcb.PCB_TEXT(board)
    text.SetText("A4 THT ASSEMBLY - NOT FOR FABRICATION")
    text.SetPosition(point(45, 78))
    text.SetLayer(pcb.F_SilkS)
    text.SetTextSize(pcb.VECTOR2I(pcb.FromMM(0.8), pcb.FromMM(0.8)))
    board.Add(text)
    # Report actual copper geometry for comparison, excluding zone fill.
    vias = 0
    lengths = {pcb.F_Cu: 0.0, pcb.B_Cu: 0.0}
    segments = 0
    for item in board.GetTracks():
        if isinstance(item, pcb.PCB_VIA):
            vias += 1
        else:
            lengths[item.GetLayer()] += pcb.ToMM(item.GetLength())
            segments += 1
    print(f"A4 metrics: via={vias}, segments={segments}, "
          f"front_mm={lengths[pcb.F_Cu]:.2f}, back_mm={lengths[pcb.B_Cu]:.2f}")
    output.parent.mkdir(parents=True, exist_ok=True)
    pcb.SaveBoard(str(output), board)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("netlist", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--libraries", type=Path, default=Path("/usr/share/kicad/footprints"))
    parser.add_argument("--back-cost", type=int, default=3)
    parser.add_argument("--via-cost", type=int, default=60)
    parser.add_argument("--freerouting-jar", type=Path)
    args = parser.parse_args()
    generate(args.netlist, args.output, args.libraries, args.back_cost, args.via_cost, args.freerouting_jar)


if __name__ == "__main__":
    main()
