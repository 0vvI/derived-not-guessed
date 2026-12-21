"""Post-hoc timestep sensitivity. Reuse the v3b solver, settings and verdict rule.

Default: one derived helicopter. --all: all 46 v3b answers and 40 helicopter grid
points. No stored simulation output is used as input to the judge.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys

V3 = Path(__file__).resolve().parents[1] / "study" / "v3"
sys.path.insert(0, str(V3))
from air_b import judge, run_b  # noqa: E402
from feasibility_b import params  # noqa: E402

SINGLE = "derived__helicopter__full__rule__s1"
STEPS = (1, 2, 4, 8)


def cases(all_cases):
    data = json.loads((V3 / "results/scores_v3b.json").read_text())
    for label in sorted(data["params"]) if all_cases else [SINGLE]:
        _, machine, size, condition, _ = label.split("__")
        yield (label, machine, size, condition, data["params"][label],
               data["results"][label]["tests"]["verdict"])
    if all_cases:
        grid = json.loads((V3 / "results/feasibility_b.json").read_text())["grid"]
        for key, sag, damping, verdict, *_ in grid:
            machine, size = key.split("__")
            if machine == "helicopter":
                yield (f"{key}/{sag}/{damping}", machine, size, "grid",
                       params(key, sag, damping), verdict)


def refine(case):
    label, machine, size, condition, p, expected = case
    runs = [run_b(machine, p, size, 1 / divisor) for divisor in STEPS]
    tests = [judge(a, b) for a, b in zip(runs, runs[1:])]
    if tests[0]["verdict"] != expected:
        raise ValueError(f"{label}: frozen verdict {expected} differs from {tests[0]}")
    group = f"{machine} {condition}" + (f" {size}" if condition == "grid" else "")
    return label, group, [r["v2_F2_drop"]["metric"] for r in runs], tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="include both sizes, grid and bomber")
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 9))
    args = parser.parse_args()
    tally = defaultdict(lambda: [Counter() for _ in STEPS[1:]])
    jobs = list(cases(args.all))
    with ProcessPoolExecutor(max_workers=args.workers if args.all else 1) as pool:
        for label, group, peak, tests in pool.map(refine, jobs):
            if label == SINGLE:
                print("Full-size helicopter, derived settings")
                print("Peak fraction of strut travel at dt, dt/2, dt/4, dt/8 (limit 0.98)")
                print("  ".join(f"{x:.6f}" for x in peak))
                print("Change between successive runs (tolerance 0.0196)")
                print("  ".join(f"{abs(x-y):.6f}" for x, y in zip(peak, peak[1:])), flush=True)
            for count, result in zip(tally[group], tests):
                count[result["verdict"]] += 1
    print(f"All {len(jobs)} original verdicts matched. Counts are pass/inconclusive/fail.")
    print(f"{'Group':30} {'dt vs dt/2':>12} {'dt/2 vs dt/4':>14} {'dt/4 vs dt/8':>14}")
    for group, counts in sorted(tally.items()):
        cells = [f"{c['pass']}/{c['inconclusive']}/{c['fail']}" for c in counts]
        print(f"{group:30} {cells[0]:>12} {cells[1]:>14} {cells[2]:>14}")


if __name__ == "__main__":
    main()
