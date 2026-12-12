"""Check final fit and release timing for the 38 completed independent C placements.

Run alongside placetube.py and placetube.csv. All coordinates are in mm, relative
to the target in the rack frame. Each interval is inclusive at 20 Hz. Overlap
means more than 0.01 mm^3 in the finite rack solid, not a contact-force reading.
"""

import csv
import math
from collections import Counter
from pathlib import Path
from statistics import median

if __package__:
    from .placetube import read_trials
else:
    from placetube import read_trials


def runs(text, end):
    intervals = []
    for pair in text.split("|") if text else ():
        start, stop = map(int, pair.split("-"))
        if not (0 <= start <= stop <= end) or (intervals and start <= intervals[-1][1]):
            raise ValueError(f"Invalid interval {pair}")
        intervals.append((start, stop))
    return intervals


def analyze(trials, path=Path(__file__).with_suffix(".csv"), *, verbose=False):
    placed = {case: row for (group, case, policy), row in trials.items()
              if group == "holdout" and policy == "C" and row["placed"]}
    counts, axes, signs, offsets = Counter(), Counter(), Counter(), Counter()
    by_case, missed = {}, []
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            case = row["case"]
            if case in by_case or case not in placed:
                raise ValueError(f"Duplicate or unexpected completed case {case}")
            event = placed[case]
            end, opened = event["steps"], int(event["open_step"])
            full = int(row["full_command_step"])
            # Stock C uses 13 equally spaced right-gripper commands ending at +1.
            # The first ramp step is inferred from the logged final command.
            first = full - 12
            if not int(event["depth_step"]) < first <= full < opened <= end - 7 or full != opened - 2:
                raise ValueError(f"Inconsistent release clock for {case}")
            native = runs(row["native_runs"], end)
            overlap = runs(row["overlap_runs"], end)

            def strict_at(step):
                return any(a <= step <= b for a, b in native)

            values = {k: float(v) for k, v in row.items() if k.endswith(("_mm", "_deg", "_mm3"))}
            if any(not math.isfinite(v) for v in values.values()):
                raise ValueError(f"Non-finite geometry for {case}")
            depth, tilt = values["depth_mm"], values["tilt_deg"]
            margin, volume = values["clearance_mm"], values["overlap_mm3"]
            if not (0 <= tilt <= 180 and volume >= 0):
                raise ValueError(f"Invalid geometry for {case}")
            x = max(abs(values[k]) for k in ("tip_x_mm", "mouth_x_mm"))
            y = max(abs(values[k]) for k in ("tip_y_mm", "mouth_y_mm"))
            # A 28 mm tube in a 30 mm square permits 1 mm per axis at both ends.
            if not math.isclose(margin, 1 - max(x, y), abs_tol=0.00003):
                raise ValueError(f"Clearance mismatch for {case}")
            depth_ok = 25 < depth <= 60.5
            tilt_ok = math.cos(math.radians(tilt)) > 0.995
            fit = depth_ok and tilt_ok and max(x, y) <= 1
            if fit != event["strict_end"] or fit != strict_at(end):
                raise ValueError(f"Strict endpoint disagrees for {case}")
            if (volume > 0.01) != bool(overlap and overlap[-1][1] == end):
                raise ValueError(f"Solid overlap disagrees for {case}")
            counts["strict_end"] += fit
            counts["early_overlap"] += any(a <= first + 2 and b >= first for a, b in overlap)
            counts["recovered_before_full"] += fit and bool(overlap) and overlap[-1][1] < full
            counts["full_command_agrees"] += strict_at(full) == fit
            window = sum(strict_at(step) for step in range(opened, opened + 8))
            counts["all_eight_agree"] += window == 8 * int(fit)
            by_case[case] = {
                "strict_end": fit,
                "open_window_strict_steps": window,
                "clearance_mm": margin,
                "depth_mm": depth,
                "tip": [values["tip_x_mm"], values["tip_y_mm"]],
                "mouth": [values["mouth_x_mm"], values["mouth_y_mm"]],
            }
            if fit:
                continue
            counts["only_clearance_failed"] += depth_ok and tilt_ok and margin < 0
            counts["strict_entry_then_missed"] += event["strict_entry"]
            counts["terminal_overlap"] += volume > 0.01
            axes[("X" if x > 1 else "") + ("Y" if y > 1 else "") or "none"] += 1
            if y > 1:
                side = max((values[k] for k in ("tip_y_mm", "mouth_y_mm")), key=abs)
                signs["+Y" if side > 0 else "-Y"] += 1
            if overlap and overlap[-1][1] == end:
                offset = overlap[-1][0] - first
                offsets[offset] += 1
                by_case[case]["persistent_overlap_offset"] = offset
            missed.append((depth, tilt, margin, volume))
    if by_case.keys() != placed.keys():
        raise ValueError("Completed holdout cases differ from the event table")
    if not verbose:
        return by_case
    print("Completed / strict end / outside tolerance:", len(placed), counts["strict_end"], len(missed))
    print("All completed cases, overlap during first 3 ramp steps:", counts["early_overlap"])
    print("Strict finishes with last overlap before the full-open command:", counts["recovered_before_full"])
    print("Same strict result as terminal at full command / every one of first 8 open samples:",
          counts["full_command_agrees"], counts["all_eight_agree"])
    print("Outside tolerance, clearance only / strict entry achieved / terminal solid overlap:",
          counts["only_clearance_failed"], counts["strict_entry_then_missed"], counts["terminal_overlap"])
    print("Outside tolerance by axis:", dict(axes), "Y directions:", dict(signs))
    print("Persistent overlap start minus inferred first ramp step:", dict(sorted(offsets.items())))
    for label, values in zip(("depth_mm", "tilt_deg", "clearance_mm", "overlap_mm3"), zip(*missed)):
        print(f"{label} for missed fits (min / median / max):",
              " / ".join(f"{v:.6f}" for v in (min(values), median(values), max(values))))
    return by_case


if __name__ == "__main__":
    analyze(read_trials(), verbose=True)
