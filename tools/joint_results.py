"""Recount the W4–W6 joint studies, excluding the nominal calibration case.

Default: summarize the compact export. --source PATH_TO_RUNS: regenerate CSV on
stdout from the research workspace. Each bit is a case, not a new design.
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys

TABLE = Path(__file__).resolve().parents[1] / "docs" / "joint_results.csv"
BASE = ("D1", "D2", "K10")
W4 = BASE + ("gem_W", "gpt_W", "gem_A", "gpt_A")
FOLLOW = BASE + ("gpt_A", "gpt_R", "gpt_E", "common_A", "common_E")
FIELDS = ("study", "asset", "size", "case", "feasible", *dict.fromkeys(W4 + FOLLOW))


def measurements(path, asset, common=False):
    tests = defaultdict(dict)
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["asset"] != asset:
                raise ValueError(f"Asset mismatch in {path}")
            if row["case"].startswith("C1_"):
                continue
            arm = row["predictor"]
            if arm in ("gem", "gpt"):
                arm = ("common" if common else arm) + "_" + row["cond"]
            elif common:
                continue
            arm = {"derive": "D1", "probe:k10_z1.5": "K10"}.get(arm, arm)
            key = row["size"], row["case"], arm
            if row["test"] in tests[key]:
                raise ValueError(f"Duplicate outcome {key}")
            tests[key][row["test"]] = row["verdict"]
    return tests


def extract(root):
    for study in ("W4", "W5", "W6"):
        folder = root / study
        stage = folder if study == "W4" else folder / "gpt_stage"
        for path in sorted((stage / "eval").glob("*/verdicts.csv")):
            asset = path.parent.name
            probe = folder / "probe" / asset / "probe_report.json"
            if study == "W5" and not probe.exists():
                probe = root / "W4/probe" / asset / "probe_report.json"
            cases = json.loads(probe.read_text())["cases"]
            tests = measurements(path, asset)
            if study == "W4":
                tests.update(measurements(folder / "posthoc_k10" / asset / "verdicts.csv", asset))
            else:
                tests.update(measurements(stage / "eval_common" / asset / "verdicts.csv", asset, True))
            for key, passers in sorted(cases.items()):
                size, case = key.split(":")
                if case.startswith("C1_"):
                    continue
                feasible = any(p.split(":")[-1] != "D2" for p in passers)
                row = dict(study=study, asset=asset, size=size, case=case, feasible=int(feasible))
                for arm in W4 if study == "W4" else FOLLOW:
                    parts = tests[size, case, arm]
                    if set(parts) != {"L1", "L2", "L3", "L4"}:
                        raise ValueError(f"Incomplete tests: {study} {asset} {size} {case} {arm}")
                    row[arm] = int(all(v in ("pass", "na") for v in parts.values()))
                yield row


def summarize(rows, study):
    arms = W4 if study == "W4" else FOLLOW
    cells = defaultdict(set)
    by_asset = defaultdict(list)
    for r in rows:
        if r["study"] != study:
            continue
        key = r["size"], r["case"].split("_")[0]
        if key in cells[r["asset"]] or any(str(r[a]) not in ("0", "1") for a in (*arms, "feasible")):
            raise ValueError(f"Duplicate or invalid entry {r}")
        cells[r["asset"]].add(key)
        if int(r["feasible"]):
            by_asset[r["asset"]].append(r)
    expected = {(s, f"C{i}") for s in ("full", "tabletop") for i in range(2, 9)}
    if len(cells) != {"W4": 5, "W5": 6, "W6": 3}[study] or cells.keys() != by_asset.keys():
        raise ValueError(f"Incomplete asset roster {study}")
    if any(v != expected for v in cells.values()):
        raise ValueError(f"Incomplete case grid {study}")
    rates = [{a: mean(int(r[a]) for r in group) for a in arms} for group in by_asset.values()]
    counts = {a: sum(int(r[a]) for group in by_asset.values() for r in group) for a in arms}
    gaps = {}
    if study == "W4":
        for condition in ("W", "A"):
            gaps[f"D2 minus {condition}"] = mean(
                r["D2"] - (r["gem_" + condition] + r["gpt_" + condition]) / 2 for r in rates)
    else:
        for x, y in (("D2", "gpt_E"), ("gpt_E", "gpt_A"), ("gpt_R", "gpt_A"),
                     ("gpt_E", "gpt_R"), ("common_E", "common_A")):
            gaps[f"{x} minus {y}"] = mean(r[x] - r[y] for r in rates)
    return sum(map(len, by_asset.values())), counts, gaps


def read_table():
    with TABLE.open(newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    rows = list(extract(args.source)) if args.source else read_table()
    for study in ("W4", "W5", "W6"):
        n, counts, gaps = summarize(rows, study)
        if not args.source:
            print(f"{study} passes out of {n} eligible cases: {counts}")
            for key, gap in gaps.items():
                print(f"  {key}: {100 * gap:+.2f} pp, equal weight per asset")
    if args.source:
        writer = csv.DictWriter(sys.stdout, FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
