"""Check the 菜问 enclosure against two STEP lid revisions in their source coordinates.

Run with Python 3.10+ and Gmsh 4.15.2. No design files are distributed here.
    python evidence/cover_fit.py BASE.step JUNE.step AUGUST.step

Units are mm and mm³. Each file must use the assembly origin. This compares the
final solid geometry only, not the assembly path, material or printing tolerances.
"""
from __future__ import annotations

import argparse
import json
from math import fsum, isclose, isfinite
from pathlib import Path


def read_solids(occ, path: Path):
    if path.suffix.lower() not in {".step", ".stp"} or not path.is_file():
        raise ValueError(f"Expected a local STEP file: {path.name}")
    entities = occ.importShapes(str(path.resolve()), highestDimOnly=True)
    if not entities or any(d != 3 for d, _ in entities):
        raise ValueError(f"Expected solids in {path.name}")
    for entity in entities:
        size = occ.getMass(*entity)
        if not isfinite(size) or size <= 0:
            raise ValueError(f"Invalid solid volume in {path.name}")
    return entities


def span(occ, entities):
    boxes = [occ.getBoundingBox(*entity) for entity in entities]
    return min(b[1] for b in boxes), max(b[4] for b in boxes)


def compare(occ, base, cover):
    # A touching face has area, but contributes no volume. Check the Boolean
    # result by subtracting the lid from the base in a separate operation.
    def volume(parts):
        return fsum(occ.getMass(d, t) for d, t in parts if d == 3)

    def measure(operation):
        result, _ = operation(base, cover, removeObject=False, removeTool=False)
        value = volume(result)
        added = [part for part in result if part not in base and part not in cover]
        if added:
            occ.remove(added, recursive=True)
        return value

    overlap = measure(occ.intersect)
    removed = volume(base) - measure(occ.cut)
    if overlap < 0 or not isclose(overlap, removed, abs_tol=1e-4, rel_tol=1e-8):
        raise ArithmeticError(f"Intersection {overlap} and cut {removed} disagree")
    lower, upper = span(occ, base)
    start, end = span(occ, cover)
    return {
        "solids": len(cover),
        "overlap_mm3": round(overlap, 5),
        "removed_mm3": round(removed, 5),
        "low_edge_delta_mm": round(start - lower, 3) or 0.0,
        "high_edge_delta_mm": round(end - upper, 3) or 0.0,
    }


def evaluate(occ, base, june, august):
    if len(base) != 1:
        raise ValueError("Expected a single enclosure body")
    # Align the high Y edge of the old lid with the body. Never mutate the input.
    shift = span(occ, base)[1] - span(occ, june)[1]
    moved = occ.copy(june)
    occ.translate(moved, 0, shift, 0)
    return {
        "june": compare(occ, base, june),
        "shift_y_mm": round(shift, 3),
        "translated_june": compare(occ, base, moved),
        "august": compare(occ, base, august),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in ("base", "june", "august"):
        parser.add_argument(role, type=Path)
    args = parser.parse_args()
    import gmsh

    gmsh.initialize(readConfigFiles=False)
    try:
        gmsh.option.setNumber("General.Terminal", 0)
        gmsh.option.setString("Geometry.OCCTargetUnit", "MM")
        gmsh.model.add("cover-fit")
        occ = gmsh.model.occ
        parts = [read_solids(occ, path) for path in (args.base, args.june, args.august)]
        occ.synchronize()
        print(json.dumps(evaluate(occ, *parts), indent=2, allow_nan=False))
    finally:
        gmsh.finalize()


if __name__ == "__main__":
    main()
