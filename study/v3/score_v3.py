"""v3 scoring: parse every answer in v3/raw/, run the frozen F tests at dt and dt/2 with the half-step rule, write
v3/results/scores_v3.json and print the per-condition table.

Label: <predictor>__<machine>__<size>__<condition>__s<k>; condition in withheld | plain | informed.
An answer that cannot be parsed, or that misses a value, is invalid: it counts as not passing and is listed.
"""
import concurrent.futures as cf
import glob
import json
import os
import sys
import traceback
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from score import parse, num  # noqa: E402
from air import kinds, run_both  # noqa: E402

RAW = os.path.join(HERE, "raw")


def normalise(machine, d, withheld):
    one, two = kinds(machine)
    try:
        p = {"total_mass_kg": num(d["total_mass_kg"]),
             "gear_unsprung_mass_kg": {k: num(d["gear_unsprung_mass_kg"][k]) for k in (one, two)}}
        vals = [p["total_mass_kg"]] + list(p["gear_unsprung_mass_kg"].values())
        for k in (one, two):
            a = d[k]
            p[k] = {"spring_stiffness_N_per_m": num(a["spring_stiffness_N_per_m"]),
                    "damping_N_s_per_m": num(a["damping_N_s_per_m"]), "springref_m": num(a["springref_m"])}
            if withheld:
                p[k]["bump_m"], p[k]["droop_m"] = num(a["bump_m"]), num(a["droop_m"])
            vals += list(p[k].values())
        if any(v is None for v in vals):
            return None, "missing or non-numeric value"
        return p, None
    except Exception as e:
        return None, f"missing field: {e!r}"


def job(item):
    lab, machine, size, p = item
    try:
        return lab, run_both(machine, p, size)
    except Exception:
        return lab, {"error": traceback.format_exc()[-800:]}


def main():
    items, invalid = [], {}
    for fpath in sorted(glob.glob(os.path.join(RAW, "*.txt"))):
        lab = os.path.basename(fpath)[:-4]
        pred, machine, size, cond, sample = lab.split("__")
        d = parse(open(fpath).read())
        p, why = (None, "no JSON found") if d is None else normalise(machine, d, cond == "withheld")
        if p is None:
            invalid[lab] = why
            continue
        items.append((lab, machine, size, p))
    der = json.load(open(os.path.join(HERE, "results", "derived_v3.json")))
    for key, p in der.items():
        machine, size = key.split("__")
        items.append((f"derived__{machine}__{size}__rule__s1", machine, size, p))
    res = {}
    with cf.ProcessPoolExecutor(6) as ex:
        for lab, r in ex.map(job, items):
            res[lab] = r
            print(lab, r["tests"]["verdict"] if "tests" in r else "ERROR", flush=True)
    for lab, why in invalid.items():
        res[lab] = {"invalid": why, "tests": {"verdict": "invalid"}}
    json.dump({"results": res, "invalid": invalid, "params": {lab: p for lab, _, _, p in items}},
              open(os.path.join(HERE, "results", "scores_v3.json"), "w"), indent=1)
    table(res)


def table(res):
    """Pass counts per condition (all predictors), per machine x size, and per predictor."""
    by = defaultdict(lambda: defaultdict(int))
    for lab, r in res.items():
        pred, machine, size, cond, _ = lab.split("__")
        v = r["tests"]["verdict"]
        for key in (cond, f"{cond} | {machine} {size}", f"{cond} | {pred}"):
            by[key][v] += 1
            by[key]["n"] += 1
    for key in sorted(by):
        c = by[key]
        print(f"{key:45s} pass {c['pass']:3d}/{c['n']:<3d} inconclusive {c['inconclusive']} invalid {c['invalid']}")


if __name__ == "__main__":
    main()
