"""Recompute the published PlaceTube outcomes from event summaries, using Python 3."""

import csv
from collections import Counter
from math import comb
from pathlib import Path


def read_trials(path=Path(__file__).with_suffix(".csv")):
    trials = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["cohort"], row["case"], row["policy"]
            if key in trials:
                raise ValueError(f"Duplicate trial {key}")
            for field in ("first_eight", "terminal_retained", "strict_entry", "strict_end"):
                if row[field] not in ("0", "1"):
                    raise ValueError(f"Invalid {field} for {key}")
                row[field] = row[field] == "1"
            row["steps"] = int(row["steps"])
            depth = int(row["depth_step"] or 0)
            opened = int(row["open_step"] or 0)
            row["placed"] = (
                0 < depth < opened <= row["steps"] - 7
                and row["first_eight"] and row["terminal_retained"]
            )
            trials[key] = row
    expected = {("paired", f"{i:03}", p) for i in range(1, 51) for p in "BC"}
    expected.update(("holdout", f"{i:03}", "C") for i in range(61, 111))
    if trials.keys() != expected:
        raise ValueError("Expected B/C for cases 001–050 and C for cases 061–110")
    return trials


def paired_results(trials):
    counts = Counter()
    for i in range(1, 51):
        b, c = (trials["paired", f"{i:03}", policy] for policy in "BC")
        counts[b["placed"], c["placed"]] += 1
    wins, losses = counts[False, True], counts[True, False]
    n = wins + losses
    # Exact two-sided McNemar test, conditional on discordant pairs.
    tail = sum(comb(n, k) for k in range(min(wins, losses) + 1))
    return counts, min(1.0, 2 * tail / 2**n)


def main():
    trials = read_trials()
    for group, policy in (("paired", "B"), ("paired", "C"), ("holdout", "C")):
        rows = [t for (g, _, p), t in trials.items() if (g, p) == (group, policy)]
        print(group, policy, "n =", len(rows), "steps =", sum(t["steps"] for t in rows))
        for metric in ("placed", "strict_entry", "strict_end"):
            print(f"  {metric}: {sum(t[metric] for t in rows)}/{len(rows)}")
    counts, probability = paired_results(trials)
    print("B/C pairs (both, B only, C only, neither):",
          counts[True, True], counts[True, False], counts[False, True], counts[False, False])
    print(f"Exact paired p = {probability:.6f}")
    print("Additional visual checks:", sum(t["recheck"] == "1" for t in trials.values()))
    endpoints = Counter(t["stage"] for (group, _, _), t in trials.items() if group == "holdout")
    print("Holdout endpoints:", dict(endpoints))


if __name__ == "__main__":
    main()
