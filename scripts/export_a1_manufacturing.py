#!/usr/bin/env python3
"""Export fabrication ZIP only for an explicitly reviewed, routed A1 board."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True)


def export(board, schematic, approval, destination):
    # Approval is deliberately absent until mechanical and electrical review.
    if not board.is_file() or not schematic.is_file() or not approval.is_file():
        raise ValueError("A tracked routed board, schematic and explicit review record are required")
    record = json.loads(approval.read_text())
    for key in ("mechanical_review", "electrical_review", "bench_only", "fabrication_approved"):
        if record.get(key) is not True:
            raise ValueError(f"Missing explicit approval: {key}")
    if record.get("board_sha256") != digest(board) or record.get("schematic_sha256") != digest(schematic):
        raise ValueError("Review does not match exact board and schematic revisions")
    if not record.get("reviewer") or not record.get("review_date"):
        raise ValueError("Review must identify responsible reviewer and date")
    if destination.exists():
        raise FileExistsError(destination)
    with tempfile.TemporaryDirectory() as work:
        work = Path(work)
        run("sch", "erc", "--exit-code-violations", "-o", work / "erc.txt", schematic)
        run("pcb", "drc", "--schematic-parity", "--exit-code-violations",
            "-o", work / "drc.txt", board)
        gerber = work / "gerber"
        gerber.mkdir()
        run("pcb", "export", "gerbers", "--layers", LAYERS, "-o", str(gerber) + "/", board)
        run("pcb", "export", "drill", "--format", "excellon", "-o", str(gerber) + "/", board)
        files = sorted(p for p in gerber.iterdir() if p.is_file())
        if len(list(gerber.glob("*.gbr"))) < 7 or not list(gerber.glob("*.drl")):
            raise ValueError("Incomplete Gerber/drill output")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(destination, "x", zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.name)
    print(f"Generated {destination}; low-voltage bench carrier only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    base = ROOT / "hardware" / "kicad"
    export(base / "a1_carrier.kicad_pcb", base / "a1_carrier.kicad_sch",
           base / "fabrication-approval.json", args.destination)


if __name__ == "__main__":
    main()
