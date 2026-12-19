import json
import os
import shutil
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDY = os.path.join(ROOT, "study")
SLOW = pytest.mark.skipif(os.environ.get("RUN_SLOW") != "1", reason="slow: set RUN_SLOW=1")

DRIVER_V2 = """
import json, sys
sys.path.insert(0, ".")
import score
S = json.load(open("results/scores_v2_rover_truck_stealth_fighter_robot_dog.json"))
machine, size, label = sys.argv[1:4]
r = score.run_one(machine, size, S["params"][label])
def conv(o):
    if hasattr(o, "item"):
        return o.item()
    raise TypeError(type(o))
print(json.dumps(r, default=conv))
"""

DRIVER_V3B = """
import json, sys
sys.path.insert(0, "v3")
import air_b
S = json.load(open("v3/results/scores_v3b.json"))
label = sys.argv[1]
machine, size = label.split("__")[1], label.split("__")[2]
r = air_b.run_both_b(machine, S["params"][label], size)
print(json.dumps({"verdict": r["tests"]["verdict"]}))
"""


def copy_study(tmp_path):
    dst = tmp_path / "study"
    shutil.copytree(STUDY, dst, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    return dst


def run_driver(dst, code, args):
    r = subprocess.run([sys.executable, "-c", code, *args], cwd=dst, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    return json.loads(r.stdout.strip().splitlines()[-1])


def verdicts(res):
    out = {}
    for half in ("dt", "dt_half"):
        for k, v in res[half].items():
            if isinstance(v, dict) and "pass" in v:
                out[(half, k)] = bool(v["pass"])
    out["functional"] = bool(res["functional"])
    return out


@SLOW
def test_v2_rescore_one_derived_and_one_withheld_per_machine(tmp_path):
    dst = copy_study(tmp_path)
    shipped = json.load(open(os.path.join(STUDY, "results", "scores_v2_rover_truck_stealth_fighter_robot_dog.json")))
    labels = []
    for machine, size in (("rover_truck", "full"), ("stealth_fighter", "full"), ("robot_dog", "full")):
        labels.append((machine, size, f"derived__{machine}__{size}__rule__s1"))
        w = sorted(k for k in shipped["results"] if f"__{machine}__{size}__withheld__" in k)[0]
        labels.append((machine, size, w))
    for machine, size, label in labels:
        got = run_driver(dst, DRIVER_V2, [machine, size, label])
        assert verdicts(got) == verdicts(shipped["results"][label]), label


@SLOW
def test_v3b_rescore_bomber_derived_and_withheld(tmp_path):
    dst = copy_study(tmp_path)
    shipped = json.load(open(os.path.join(STUDY, "v3", "results", "scores_v3b.json")))
    w = sorted(k for k in shipped["results"] if "__heavy_bomber__full__withheld__" in k)[0]
    for label in (w, "derived__heavy_bomber__full__rule__s1"):
        got = run_driver(dst, DRIVER_V3B, [label])
        assert got["verdict"] == shipped["results"][label]["tests"]["verdict"], label
