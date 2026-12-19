"""Mass-invariance check of the derived rules: the filled-volume density is a guess; scale it by 0.5 and 2 and rerun
the v2 tests (fighter damping as derived_v2). Writes results/mass_check.json."""
import json, sys
import concurrent.futures as cf
from derive import rover, fighter, dog_masses
from dog import derived_gains
from score import run_one

def params(machine, size, ms):
    if machine == "rover_truck":
        p = rover(size, ms)
    elif machine == "stealth_fighter":
        p = fighter(size, ms)
        for g in ("nose", "main"):
            z = p["_notes"][g]["zeta"]; p[g]["damping_N_s_per_m"] *= max(z, 1.0) / z
    else:
        lim = json.load(open("results/dog_limits.json"))["derived_limits"]
        m = dog_masses(size, ms); g = derived_gains(size, m)
        p = dict(m, hip_range_deg=lim["hip_range_deg"], knee_range_deg=lim["knee_range_deg"],
                 **{k: v for k, v in g.items() if not k.startswith("_")})
    return p

def job(item):
    machine, size, ms = item
    r = run_one(machine, size, params(machine, size, ms))
    keep = {k: v.get("pass") for k, v in r["dt"].items() if isinstance(v, dict)}
    return f"{machine}__{size}__x{ms}", {"functional_v1": r["functional"], "functional_v2": r["functional_v2"], "tests_dt": keep}

if __name__ == "__main__":
    items = [(m, s, x) for m in ("rover_truck", "stealth_fighter", "robot_dog") for s in ("full", "tabletop") for x in (0.5, 2.0)]
    with cf.ProcessPoolExecutor(6) as ex:
        out = dict(ex.map(job, items))
    json.dump(out, open("results/mass_check.json", "w"), indent=1)
    for k, v in out.items(): print(k.ljust(34), "v1", v["functional_v1"], "v2", v["functional_v2"], v["tests_dt"])
