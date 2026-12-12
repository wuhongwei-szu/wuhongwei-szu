"""Read frame-level outcomes from the centred side camera. Python 3, no dependencies."""

import csv
from pathlib import Path


def read_tracks(path=Path(__file__).with_suffix(".csv")):
    tracks = {"table": [], "image-right": [], "image-left": []}
    with path.open(encoding="utf-8", newline="") as source:
        for number, row in enumerate(csv.DictReader(source)):
            if int(row["frame"]) != number:
                raise ValueError(f"Gap or duplicate at frame {number}")
            for name, values in tracks.items():
                status = int(row[name])
                if status not in (0, 1, 2):
                    raise ValueError(f"Unexpected detection label at {number}, {name}")
                values.append(status)
    if len(tracks["table"]) != 421:
        raise ValueError("Expected all 421 side-camera observations")
    return tracks


def joint_detections(tracks):
    """Frames with complete table and image-right grids in one side-camera view."""
    pairs = zip(tracks["table"], tracks["image-right"], strict=True)
    return [i for i, states in enumerate(pairs) if states == (2, 2)]


if __name__ == "__main__":
    results = read_tracks()
    for area, observations in results.items():
        total = len(observations)
        localized = sum(state > 0 for state in observations)
        complete = observations.count(2)
        print(f"{area}: region {localized}/{total}, full grid {complete}/{total}")
    print("Both full grids in the same image:", joint_detections(results))
