"""Single-group swaps for failing predictions (v2 tests): replace one parameter group with the derived value, scaled to the
prediction's own total mass (the derived rules are mass-invariant, results/mass_check.json), and rerun at dt and dt/2.
usage: python attribution.py results/scores_v2_....json [variant ...]  -> results/attribution_v2.json"""
import copy, json, sys
import concurrent.futures as cf
from score import run_one

D = json.load(open("results/derived_all_v2.json"))
GROUPS = {"rover_truck": ["travel", "spring", "damping", "mass"],
          "stealth_fighter": ["travel", "spring", "damping", "mass"],
          "robot_dog": ["limits", "gains", "mass"]}

def total(machine, p):
    if machine == "robot_dog":
        return p["body_mass_kg"] + 4 * (p["thigh_mass_kg"] + p["shin_mass_kg"])
    return p["total_mass_kg"]

def swap(machine, size, p, grp):
    d = D[f"{machine}__{size}"]
    q = copy.deepcopy(p)
    ratio = total(machine, p) / total(machine, d)
    if machine == "robot_dog":
        if grp == "limits":
            q["hip_range_deg"], q["knee_range_deg"] = d["hip_range_deg"], d["knee_range_deg"]
        elif grp == "gains":
            for k in ("hip_kp_Nm_per_rad", "hip_kd_Nm_s_per_rad", "knee_kp_Nm_per_rad", "knee_kd_Nm_s_per_rad"):
                q[k] = d[k] * ratio
        else:
            for k in ("body_mass_kg", "thigh_mass_kg", "shin_mass_kg"):
                q[k] = d[k]
        return q
    units = ["front", "middle", "rear"] if machine == "rover_truck" else ["nose", "main"]
    get = (lambda x, u: x["axles"][u]) if machine == "rover_truck" else (lambda x, u: x[u])
    for u in units:
        a, b = get(q, u), get(d, u)
        if grp == "travel":
            a.pop("bump_m", None); a.pop("droop_m", None)
        elif grp == "spring":
            a["spring_stiffness_N_per_m"] = b["spring_stiffness_N_per_m"] * ratio
            a["springref_m"] = b["springref_m"]
        elif grp == "damping":
            a["damping_N_s_per_m"] = b["damping_N_s_per_m"] * ratio
    if grp == "mass":
        if machine == "rover_truck":
            q["total_mass_kg"], q["wheel_mass_kg"] = d["total_mass_kg"], d["wheel_mass_kg"]
        else:
            q["total_mass_kg"], q["gear_unsprung_mass_kg"] = d["total_mass_kg"], dict(d["gear_unsprung_mass_kg"])
    return q

def job(item):
    lab, machine, size, grp, q = item
    r = run_one(machine, size, q)
    return lab, grp, r["functional_v2"]

if __name__ == "__main__":
    S = json.load(open(sys.argv[1]))
    variants = sys.argv[2:] or ["withheld"]
    items = []
    for lab, r in S["results"].items():
        pred, machine, size, variant, s = lab.split("__")
        if pred == "derived" or variant not in variants or r["functional_v2"]:
            continue
        for g in GROUPS[machine]:
            items.append((lab, machine, size, g, swap(machine, size, S["params"][lab], g)))
    out = {}
    with cf.ProcessPoolExecutor(6) as ex:
        for lab, g, ok in ex.map(job, items):
            out.setdefault(lab, {})[g] = ok
    json.dump(out, open("results/attribution_v2.json", "w"), indent=1)
    import collections
    agg = collections.defaultdict(collections.Counter)
    for lab, d in out.items():
        m = lab.split("__")[1]
        agg[m]["failing"] += 1
        for g, ok in d.items():
            agg[m][g] += int(ok)
        agg[m]["none_alone"] += int(not any(d.values()))
    for m, c in agg.items():
        print(m.ljust(16), dict(c))
    for lab, d in sorted(out.items()):
        print(lab.ljust(46), " ".join(f"{g}:{'FIX' if ok else '-'}" for g, ok in d.items()))
