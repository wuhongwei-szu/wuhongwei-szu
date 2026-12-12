"""Check aggregate depth returns in two independently drawn rack regions."""

import csv
from pathlib import Path

DEFAULT = Path(__file__).with_suffix(".csv")
VIEWS = ("base", "side")
INSETS = (0, 4, 8)


def totals(tiles):
    return sum(n for n, _ in tiles.values()), sum(lost for _, lost in tiles.values())


def read_tiles(path=DEFAULT, coverage=DEFAULT.with_name("depth-coverage.csv")):
    results = {view: {px: {} for px in INSETS} for view in VIEWS}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            view, xy = row["view"], (int(row["col"]), int(row["row"]))
            if (view not in results or xy in results[view][0]
                    or not 0 <= xy[0] < 23 or not 0 <= xy[1] < 16):
                raise ValueError(f"Unexpected or repeated tile {view} {xy}")
            # Each cell covers at most 4 x 4 sampling sites. Both valid and
            # missing counts must be nested when the boundary moves inward.
            for inset in INSETS:
                n, missing = int(row[f"n{inset}"]), int(row[f"missing{inset}"])
                if not 0 <= missing <= n <= 16 or (not inset and not n):
                    raise ValueError(f"Invalid depth counts for {view} {xy}")
                if inset:
                    prior, lost = results[view][inset - 4][xy]
                    if missing > lost or n - missing > prior - lost:
                        raise ValueError(f"Non-nested depth counts for {view} {xy}")
                results[view][inset][xy] = (n, missing)
    with coverage.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if sorted(row["view"] for row in rows) != sorted(VIEWS):
        raise ValueError("Expected one coverage row per camera")
    for row in rows:
        for inset, prefix in ((0, "rack"), (8, "rack_inset8")):
            n, missing = totals(results[row["view"]][inset])
            if n <= 0 or n != int(row[prefix+"_sites"]) or n - missing != int(row[prefix+"_valid"]):
                raise ValueError("Tile totals disagree with the source coverage summary")
    return results


if __name__ == "__main__":
    for camera, areas in read_tiles().items():
        for inset, cells in areas.items():
            n, missing = totals(cells)
            print(f"{camera} inset {inset} px: {missing}/{n} missing ({missing/n:.1%})")
