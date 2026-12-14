"""Validate hardware BOM structure; not an electrical safety assessment."""
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["stage", "qty", "component", "selection", "status"]
STAGES = {"A0", "A1", "Optional"}


def validate_bom(path):
    errors = []
    seen = set()
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            return [f"{path}: unexpected CSV header"]
        for line, row in enumerate(reader, 2):
            prefix = f"{path}:{line}"
            if None in row or any(not row.get(key) or not row[key].strip() for key in FIELDS):
                errors.append(f"{prefix}: missing or extra field")
                continue
            if row["stage"] not in STAGES:
                errors.append(f"{prefix}: invalid stage")
            try:
                if int(row["qty"]) < 1:
                    raise ValueError
            except ValueError:
                errors.append(f"{prefix}: quantity must be a positive integer")
            key = (row["stage"], row["component"].strip().casefold())
            if key in seen:
                errors.append(f"{prefix}: duplicate component in stage")
            seen.add(key)
    if not seen:
        errors.append(f"{path}: empty BOM")
    return errors


def main():
    files = sorted((ROOT / "hardware" / "bom").glob("*.csv"))
    if not files:
        print("No BOM files found", file=sys.stderr)
        return 1
    errors = [error for path in files for error in validate_bom(path)]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Validated {len(files)} BOM file(s); electrical approval not assessed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
