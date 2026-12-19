"""Parse every prediction, run the frozen tests at dt and dt/2, write results/scores.json and a flat table.

usage: python score.py [machine ...]
"""
import concurrent.futures as cf
import glob
import json
import os
import re
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "predict", "raw")
DERIVED = os.environ.get("DERIVED", "derived_all.json")   # v2: derived_all_v2.json
TAG = os.environ.get("TAG", "")


def parse(txt):
    m = re.findall(r"```json\s*(\{.*\})\s*```", txt, re.S)
    cands = m or re.findall(r"(\{.*\})", txt, re.S)
    for c in reversed(cands):
        try:
            return json.loads(c)
        except Exception:
            # tolerate trailing commas and comments
            try:
                return json.loads(re.sub(r",\s*([}\]])", r"\1", re.sub(r"//.*", "", c)))
            except Exception:
                pass
            for fix in (c[:-1], c + "}"):   # one surplus or missing closing brace: a syntax repair, content unchanged
                try:
                    return json.loads(fix)
                except Exception:
                    pass
    return None


def num(x):
    return float(x) if isinstance(x, (int, float)) and x == x else None


def normalise(machine, d, withheld=False):
    """Map an answer to the internal parameter dict; return (params, problem)."""
    try:
        if machine == "rover_truck":
            ax = {}
            for k in ("front", "middle", "rear"):
                a = d["axles"][k]
                ax[k] = {"spring_stiffness_N_per_m": num(a["spring_stiffness_N_per_m"]),
                         "damping_N_s_per_m": num(a["damping_N_s_per_m"]), "springref_m": num(a["springref_m"])}
                if withheld:   # v2 condition W: declared travel
                    ax[k]["bump_m"], ax[k]["droop_m"] = num(a["bump_m"]), num(a["droop_m"])
            p = {"total_mass_kg": num(d["total_mass_kg"]), "wheel_mass_kg": num(d["wheel_mass_kg"]), "axles": ax}
            vals = [p["total_mass_kg"], p["wheel_mass_kg"]] + [v for a in ax.values() for v in a.values()]
        elif machine == "stealth_fighter":
            p = {"total_mass_kg": num(d["total_mass_kg"]),
                 "gear_unsprung_mass_kg": {k: num(d["gear_unsprung_mass_kg"][k]) for k in ("nose", "main")}}
            for k in ("nose", "main"):
                a = d[k]
                p[k] = {"spring_stiffness_N_per_m": num(a["spring_stiffness_N_per_m"]),
                        "damping_N_s_per_m": num(a["damping_N_s_per_m"]), "springref_m": num(a["springref_m"])}
                if withheld:
                    p[k]["bump_m"], p[k]["droop_m"] = num(a["bump_m"]), num(a["droop_m"])
            vals = [p["total_mass_kg"]] + list(p["gear_unsprung_mass_kg"].values()) + \
                [v for k in ("nose", "main") for v in p[k].values()]
        else:
            p = {k: num(d[k]) for k in ("body_mass_kg", "thigh_mass_kg", "shin_mass_kg", "hip_kp_Nm_per_rad",
                                        "hip_kd_Nm_s_per_rad", "knee_kp_Nm_per_rad", "knee_kd_Nm_s_per_rad")}
            p["hip_range_deg"] = [num(v) for v in d["hip_range_deg"]]
            p["knee_range_deg"] = [num(v) for v in d["knee_range_deg"]]
            vals = list(p.values())[:7] + p["hip_range_deg"] + p["knee_range_deg"]
        if machine != "robot_dog":
            vals += [v for a in (p["axles"].values() if machine == "rover_truck" else (p["nose"], p["main"]))
                     for v in a.values()]
        if any(v is None for v in vals):
            return None, "missing or non-numeric value"
        return p, None
    except Exception as e:
        return None, f"missing field: {e!r}"


def run_one(machine, size, p):
    from sim import run_fighter, run_rover
    out = {}
    for tag, s in (("dt", 1.0), ("dt_half", 0.5)):
        if machine == "rover_truck":
            r, _, _ = run_rover(p, size, s)
        elif machine == "stealth_fighter":
            r, _, _ = run_fighter(p, size, s)
        else:
            from dog import run_dog
            r = run_dog(p, size, s)
        out[tag] = r
    a, b = out["dt"], out["dt_half"]
    flips = [k for k in a if isinstance(a[k], dict) and a[k].get("pass") != b[k].get("pass")]
    out["inconclusive_tests"] = flips
    out["functional"] = bool(a["functional"] and b["functional"])
    out["functional_v2"] = bool(a.get("functional_v2", a["functional"]) and b.get("functional_v2", b["functional"]))
    return out


def job(item):
    lab, machine, size, p = item
    try:
        return lab, run_one(machine, size, p)
    except Exception:
        return lab, {"error": traceback.format_exc()[-800:]}


def main(machines):
    items, invalid = [], {}
    for f in sorted(glob.glob(os.path.join(RAW, "*.txt"))):
        lab = os.path.basename(f)[:-4]
        pred, machine, size, variant, sample = lab.split("__")
        if machine not in machines:
            continue
        d = parse(open(f).read())
        p, why = (None, "no JSON found") if d is None else normalise(machine, d, withheld=(variant == "withheld"))
        if p is None:
            invalid[lab] = why
            continue
        items.append((lab, machine, size, p))
    der = json.load(open(os.path.join(HERE, "results", DERIVED)))
    for key, p in der.items():
        if key.startswith("_"):
            continue
        machine, size = key.split("__")
        if machine in machines:
            items.append((f"derived__{machine}__{size}__rule__s1", machine, size, p))
    res = {}
    with cf.ProcessPoolExecutor(6) as ex:
        for lab, r in ex.map(job, items):
            res[lab] = r
            print(lab, "FUNCTIONAL" if r.get("functional") else ("ERROR" if "error" in r else "fail"),
                  r.get("inconclusive_tests", ""), flush=True)
    out = os.path.join(HERE, "results", f"scores{TAG}_{'_'.join(machines)}.json")
    json.dump({"results": res, "invalid": invalid, "params": {lab: p for lab, _, _, p in items}}, open(out, "w"), indent=1)
    print("invalid:", json.dumps(invalid, indent=1))
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:] or ["rover_truck", "stealth_fighter"])
