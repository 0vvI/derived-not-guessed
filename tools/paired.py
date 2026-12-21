"""Descriptive, asset-weighted recount of the separate biped follow-up.

By default use the compact archive. With --source PATH, rebuild it on stdout
from PATH/{W7,W9} (the original run folders are outside this repository).
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

TABLE = Path(__file__).resolve().parents[1] / "docs" / "bipeds.csv"
ARMS = ("D2", "D3", "K10", "E")
FIELDS = ("run", "asset", "size", "case", "feasible", *ARMS)


def extract(root):
    for run in ("W7", "W9"):
        directory = root / run
        for path in sorted((directory / "gpt_stage/eval").glob("*/verdicts.csv")):
            asset = path.parent.name
            probes = directory / "probe_sealed" / asset / "probe_report.json"
            cases = json.loads(probes.read_text())["cases"]
            rows = defaultdict(dict)
            with path.open(newline="") as stream:
                for row in csv.DictReader(stream):
                    arm = row["predictor"]
                    if arm == "gpt" and row["cond"] == "E":
                        arm = "E"
                    if arm not in ARMS or row["case"].startswith("C1_"):
                        continue
                    key = (row["size"], row["case"], arm)
                    test = row["test"]
                    if test in rows[key] or row["asset"] != asset:
                        raise ValueError(f"Unexpected source row in {path}: {key}, {test}")
                    rows[key][test] = row["verdict"]
            for size, case in sorted({(s, c) for s, c, _ in rows}):
                feasible = any(p.split(":")[-1] not in ("D2", "D3") for p in cases[f"{size}:{case}"])
                record = dict(run=run, asset=asset, size=size, case=case, feasible=int(feasible))
                for arm in ARMS:
                    tests = rows[size, case, arm]
                    if set(tests) != {"L1", "L2", "L3", "L4"}:
                        raise ValueError(f"Incomplete tests: {asset} {size} {case} {arm}")
                    record[arm] = int(all(v in ("pass", "na") for v in tests.values()))
                yield record


def read_table(path=TABLE):
    with path.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    for row in rows:
        for field in ("feasible", *ARMS):
            if row[field] not in ("0", "1"):
                raise ValueError(f"Bad {field} in {row}")
            row[field] = int(row[field])
    return rows


def validate(rows):
    expected = {(s, f"C{i}") for s in ("full", "tabletop") for i in range(2, 13)}
    counts = defaultdict(set)
    for row in rows:
        key = row["run"], row["asset"]
        cell = row["size"], row["case"].split("_")[0]
        if cell in counts[key]:
            raise ValueError(f"Duplicate {key} {cell}")
        counts[key].add(cell)
    if sorted(run for run, _ in counts) != ["W7"] * 9 + ["W9"]:
        raise ValueError("Expected nine W7 assets and one W9 asset")
    if any(cells != expected for cells in counts.values()):
        raise ValueError("Missing or unexpected size/case")


def summary(rows, run, first, last):
    grouped = defaultdict(list)
    for row in rows:
        case = int(row["case"].split("_")[0][1:])
        if row["run"] == run and row["feasible"] and first <= case <= last:
            grouped[row["asset"]].append(row)
    gaps = {asset: mean(r["D3"] - r["E"] for r in cells) for asset, cells in grouped.items()}
    failures = {arm: sum(1 - r[arm] for cells in grouped.values() for r in cells) for arm in ARMS}
    return sum(map(len, grouped.values())), failures, gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows = list(extract(args.source)) if args.source else read_table()
    validate(rows)
    if args.source:
        writer = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return
    for run in ("W7", "W9"):
        for label, first, last in (("shove", 9, 12), ("static", 2, 8), ("overall", 2, 12)):
            n, failures, gaps = summary(rows, run, first, last)
            print(f"{run} {label}: {n} feasible cells, non-passes {failures}")
            print(f"  Mean asset difference D3 minus E: {100 * mean(gaps.values()):+.2f} pp")
            if len(gaps) > 1:
                for name, gap in gaps.items():
                    if gap:
                        others = [v for a, v in gaps.items() if a != name]
                        print(f"  {name}: {100*gap:+.2f} pp, mean without it {100*mean(others):+.2f} pp")


if __name__ == "__main__":
    main()
