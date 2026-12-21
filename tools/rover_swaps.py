"""Exploratory, matched-mass rover ablation. Default: recount. --rerun: replay."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import copy
import csv
from functools import lru_cache
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "study"
TABLE = ROOT / "docs" / "rover_swaps.csv"
SCORES = STUDY / "results/scores_v2_rover_truck_stealth_fighter_robot_dog.json"
sys.path.insert(0, str(STUDY))
import derive  # noqa: E402
from score import run_one  # noqa: E402

ARMS = ("original", "measured", "springs", "damping", "both")
TESTS = ("v2_R0_contact", "R1_rest", "R2_drop", "v2_R3_logs")
CONDITIONS = ("withheld", "plain", "informed")


@lru_cache(maxsize=2)
def reference(size):
    return derive.rover(size)


def sprung(p):
    return p["total_mass_kg"] - 6 * p["wheel_mass_kg"]


def variants(p, size):
    """Hold masses fixed. Recompute support loads for the predicted sprung mass."""
    d = reference(size)
    factor = sprung(p) / sprung(d)
    if factor <= 0:
        raise ValueError("Nonpositive sprung mass")
    out = {arm: copy.deepcopy(p) for arm in ARMS}
    for arm in ARMS[1:]:
        for name, axle in out[arm]["axles"].items():
            axle.pop("bump_m", None)
            axle.pop("droop_m", None)
            derived = d["axles"][name]
            if arm in ("springs", "both"):
                axle["spring_stiffness_N_per_m"] = factor * derived["spring_stiffness_N_per_m"]
                axle["springref_m"] = derived["springref_m"]
            if arm in ("damping", "both"):
                axle["damping_N_s_per_m"] = factor * derived["damping_N_s_per_m"]
    return out


def failures(run):
    codes = [f"R{i}" for i, key in enumerate(TESTS)
             if not all(run[t][key]["pass"] for t in ("dt", "dt_half"))]
    if bool(codes) == bool(run["functional_v2"]):
        raise ValueError("Per-test verdicts disagree with v2")
    return "+".join(codes) or "pass"


def inputs():
    scores = json.loads(SCORES.read_text())
    rows = {}
    for label, p in scores["params"].items():
        model, machine, size, condition, _ = label.split("__")
        if machine == "rover_truck" and model != "derived":
            rows[label] = (size, p, failures(scores["results"][label]))
    if Counter(k.split("__")[3] for k in rows) != Counter({c: 14 for c in CONDITIONS}):
        raise ValueError("Expected all 42 rover predictions")
    return rows


def simulate(job):
    size, p = job
    return failures(run_one("rover_truck", size, p))


def rerun(roster, workers):
    # Plain and informed prompts already use shared travel. Run identical inputs once.
    jobs = {}
    lookup = {}
    for label, (size, p, _) in roster.items():
        for arm, q in variants(p, size).items():
            key = (size, json.dumps(q, sort_keys=True))
            jobs[key] = (size, q)
            lookup[label, arm] = key
    print(f"Replaying {len(jobs)} distinct configurations at both timesteps", file=sys.stderr)
    with ProcessPoolExecutor(workers) as pool:
        scored = dict(zip(jobs, pool.map(simulate, jobs.values()), strict=True))
    return {label: {arm: scored[lookup[label, arm]] for arm in ARMS} for label in roster}


def read_table(path=TABLE):
    rows = {}
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            name = row.pop("label")
            if name in rows:
                raise ValueError(f"Duplicate prediction {name}")
            rows[name] = row
    return rows


def validate(rows, roster):
    if rows.keys() != roster.keys():
        raise ValueError("Rover prediction labels differ from the archive")
    for label, row in rows.items():
        if row.keys() != set(ARMS) or row["original"] != roster[label][2]:
            raise ValueError(f"Baseline mismatch for {label}")
        if "__withheld__" not in label and row["original"] != row["measured"]:
            raise ValueError(f"Unexpected travel change for {label}")
        for cell in row.values():
            if cell != "pass" and not set(cell.split("+")) <= {"R0", "R1", "R2", "R3"}:
                raise ValueError(f"Bad failure codes for {label}")


def report(rows, split):
    groups = defaultdict(list)
    for label, row in sorted(rows.items()):
        model, _, size, condition, _ = label.split("__")
        key = (condition, {"size": size, "model": model, None: ""}[split])
        groups[key].append(row)
    print("Each entry is passes / attempts (+rescued -lost). Measured vs original, then vs measured.")
    for (condition, subgroup), group in sorted(groups.items()):
        print(condition, subgroup)
        for arm in ARMS:
            baseline = "original" if arm in ("original", "measured") else "measured"
            pairs = Counter((r[baseline] == "pass", r[arm] == "pass") for r in group)
            n = pairs[True, True] + pairs[False, True]
            print(f"  {arm:9s} {n:2}/{len(group)} (+{pairs[False, True]} -{pairs[True, False]})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--split", choices=("size", "model"))
    parser.add_argument("--rerun", action="store_true", help="verify the table from MuJoCo")
    parser.add_argument("--csv", action="store_true", help="emit the complete table to stdout")
    parser.add_argument("--workers", type=int, default=3, choices=range(1, 9))
    args = parser.parse_args()
    roster = inputs()
    rows = rerun(roster, args.workers) if args.rerun else read_table()
    validate(rows, roster)
    if args.csv:
        writer = csv.DictWriter(sys.stdout, ("label", *ARMS), lineterminator="\n")
        writer.writeheader()
        for name, row in sorted(rows.items()):
            writer.writerow(dict(label=name, **row))
    else:
        if args.rerun and rows != read_table():
            raise SystemExit("Replayed verdicts differ from the shipped table")
        report(rows, args.split)


if __name__ == "__main__":
    main()
