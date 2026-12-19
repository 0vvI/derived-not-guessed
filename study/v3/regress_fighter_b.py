"""Check that v3/air.py and v3/derive_air.py reproduce the stored v2 fighter results exactly (same verdicts at dt and
dt/2, same derived numbers), and report how the 2% half-step rule would have classified each v2 fighter answer."""
import concurrent.futures as cf
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from air import TESTS
from air_b import run_both_b as run_both  # noqa: E402
from derive_air import derive  # noqa: E402

ROOT = os.path.dirname(HERE)
S = json.load(open(os.path.join(ROOT, "results", "scores_v2_rover_truck_stealth_fighter_robot_dog.json")))
D2 = json.load(open(os.path.join(ROOT, "results", "derived_all_v2.json")))


def job(lab):
    size = lab.split("__")[2]
    return lab, run_both("stealth_fighter", S["params"][lab], size)


if __name__ == "__main__":
    bad = []
    for size in ("full", "tabletop"):
        a, b = derive("stealth_fighter", size), D2[f"stealth_fighter__{size}"]
        for k in ("nose", "main"):
            for q in a[k]:
                if abs(a[k][q] - b[k][q]) > 1e-9 * abs(b[k][q]):
                    bad.append(("derived", size, k, q, a[k][q], b[k][q]))
    labs = [l for l in S["params"] if "stealth_fighter" in l]
    out, mism = {}, []
    with cf.ProcessPoolExecutor(4) as ex:
        for lab, r in ex.map(job, labs):
            old = S["results"][lab]
            for tag in ("dt", "dt_half"):
                for t in TESTS:
                    if r[tag][t]["pass"] != old[tag][t]["pass"]:
                        mism.append((lab, tag, t, r[tag][t]["pass"], old[tag][t]["pass"]))
            out[lab] = {"v2_functional": old["functional_v2"], "v3_tests": r["tests"]}
            print(lab, old["functional_v2"], r["tests"]["verdict"], {k: v for k, v in r["tests"].items() if v == "inconclusive"}, flush=True)
    json.dump({"derived_mismatch": bad, "test_mismatch": mism, "answers": out},
              open(os.path.join(HERE, "results", "regress_fighter_b.json"), "w"), indent=1)
    print("derived mismatches:", bad)
    print("test mismatches:", mism)
    from collections import Counter
    print("v3 verdicts:", Counter(v["v3_tests"]["verdict"] for v in out.values()))
    print("v2 functional:", Counter(v["v2_functional"] for v in out.values()))
