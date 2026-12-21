#!/usr/bin/env python3
"""Rerun the shipped scorers in a scratch copy and compare every verdict with the shipped score files.

usage: python tools/rescore.py      (about a minute with six workers)

Copies study/ to a temporary directory without the expected outputs, then runs in the copy:
  DERIVED=derived_all_v2.json TAG=_v2 python score.py rover_truck stealth_fighter robot_dog
  python v3/score_v3b.py
It then removes the empty v3/results/scores_v3.json that score_v3b.py leaves behind, and compares each reproduced
score file with study/: label sets, params, invalid entries, every pass flag, verdict, functional flag and
inconclusive list, and every numeric leaf. Prints one summary line per round; exits 1 on any difference.
"""
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
STUDY = os.path.join(REPO, "study")
ROUNDS = [
    ("v2", "results/scores_v2_rover_truck_stealth_fighter_robot_dog.json"),
    ("v3b", "v3/results/scores_v3b.json"),
]


def copy_study(dst):
    excluded = [os.path.basename(rel) for _, rel in ROUNDS]
    shutil.copytree(STUDY, dst, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store", *excluded))


def run(dst, args, extra_env=None):
    env = dict(os.environ)
    for key in ("DERIVED", "TAG"):
        env.pop(key, None)
    env.update(extra_env or {})
    r = subprocess.run([sys.executable, *args], cwd=dst, env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode:
        print(r.stdout, file=sys.stderr)
    return r.returncode


def leaves(obj, path=""):
    if isinstance(obj, dict):
        for k in sorted(obj):
            yield from leaves(obj[k], f"{path}/{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, obj


def flags_of(res):
    out = {}
    for p, v in leaves(res):
        if p.endswith(("/pass", "/verdict", "/functional")) or "inconclusive_tests" in p:
            out[p] = v
    return out


def fmt(x):
    return "0.0" if x == 0 else f"{x:.3e}"


def compare(dst, tag, rel):
    shipped = json.load(open(os.path.join(STUDY, rel)))
    new = json.load(open(os.path.join(dst, rel)))
    s, n = shipped["results"], new["results"]
    labels = sorted(set(s) | set(n))
    bad, identical, max_abs = [], 0, 0.0
    for lab in labels:
        if lab not in s or lab not in n:
            bad.append(f"{lab}: missing on one side")
            continue
        a, b = s[lab], n[lab]
        ok = flags_of(a) == flags_of(b)
        la, lb = dict(leaves(a)), dict(leaves(b))
        if set(la) != set(lb):
            ok = False
        for p, x in la.items():
            y = lb.get(p)
            numeric = (isinstance(x, (int, float)) and not isinstance(x, bool)
                       and isinstance(y, (int, float)) and not isinstance(y, bool))
            if not numeric:
                if x != y:
                    ok = False
                continue
            d = abs(float(x) - float(y))
            if math.isnan(d):
                ok = False
                continue
            max_abs = max(max_abs, d)
            if d != 0:
                ok = False
        if ok:
            identical += 1
        else:
            bad.append(lab)
    params_ok = shipped.get("params") == new.get("params")
    invalid_ok = shipped.get("invalid") == new.get("invalid")
    print(f"{tag}: {identical}/{len(labels)} identical, max metric diff {fmt(max_abs)}")
    if bad or not params_ok or not invalid_ok:
        print(f"{tag}: differences: answers {bad[:10]}, params equal {params_ok}, invalid equal {invalid_ok}")
    return not bad and params_ok and invalid_ok


def rescore(dst):
    copy_study(dst)
    failed = False
    rc = run(dst, ["score.py", "rover_truck", "stealth_fighter", "robot_dog"],
             {"DERIVED": "derived_all_v2.json", "TAG": "_v2"})
    if rc != 0:
        print(f"v2 scoring exited {rc}")
        failed = True
    rc = run(dst, ["v3/score_v3b.py"])
    if rc != 0:
        print(f"v3b scoring exited {rc}")
        failed = True
    side = os.path.join(dst, "v3", "results", "scores_v3.json")
    if os.path.exists(side):
        if os.path.getsize(side) == 0:
            os.remove(side)
            print("removed empty side effect in the copy: v3/results/scores_v3.json")
        else:
            print("non-empty v3/results/scores_v3.json in the copy: not a known side effect")
            failed = True
    for tag, rel in ROUNDS:
        if not os.path.exists(os.path.join(dst, rel)):
            print(f"{tag}: reproduced file missing: {rel}")
            failed = True
            continue
        if not compare(dst, tag, rel):
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="rescore-") as tmp:
        sys.exit(rescore(os.path.join(tmp, "study")))
