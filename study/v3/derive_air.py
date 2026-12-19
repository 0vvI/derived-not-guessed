"""v3 derived arm for aircraft: the frozen v2 fighter rules (derive.fighter + derived_v2 damping), any machine.

- mass: filled mesh volume x 500 kg/m3; each gear's unsprung mass 2% of the total
- static load per gear from the moment balance of the sprung mass about the centreline gear and the main pair
- spring: k = load / droop, droop = half the visible stroke; springref = -droop, so the pictured pose (q = 0) is the
  static position
- damping: zeta from the stroke limit (pick_zeta: peak compression from full extension at the sink speed stays within
  droop + 0.9 stroke), then zeta = max(that, 1.0) (derived_v2)
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
from derive import pick_zeta  # noqa: E402
from air import GRAV, geometry, kinds, machines, sink_speed  # noqa: E402


def derive(machine, size, mass_scale=1.0):
    g = geometry(machine, size)
    single, pair = kinds(machine)
    m = 500.0 * g["filled_volume"] * mass_scale
    mu = 0.02 * m
    one = [gg for gg in g["gear"] if gg["kind"] == single][0]
    two = [gg for gg in g["gear"] if gg["kind"] == pair][0]
    m_s = m - 3 * mu
    ycg = g["com"][1]
    W1 = m_s * GRAV * (two["y"] - ycg) / (two["y"] - one["y"])
    W2 = (m_s * GRAV - W1) / 2
    vs = sink_speed(machine, size)
    out = {"total_mass_kg": m, "gear_unsprung_mass_kg": {single: mu, pair: mu}, "_notes": {}}
    for name, Wg, gg in ((single, W1, one), (pair, W2, two)):
        d, b = gg["droop"], gg["bump"]
        k = Wg / d
        mg = Wg / GRAV
        omega = math.sqrt(k / mg)
        zeta, ok = pick_zeta(0.0, vs, omega, d + 0.9 * b)
        z = max(zeta, 1.0)
        out[name] = {"spring_stiffness_N_per_m": k, "damping_N_s_per_m": 2 * z * math.sqrt(k * mg), "springref_m": -d}
        out["_notes"][name] = {"load_N": Wg, "zeta_stroke": zeta, "zeta_feasible": ok, "zeta": z}
    return out


if __name__ == "__main__":
    ms = sys.argv[1:] or [k for k in machines() if k != "stealth_fighter"]
    out = {f"{m}__{s}": derive(m, s) for m in ms for s in ("full", "tabletop")}
    path = os.path.join(HERE, "results", "derived_v3.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(out, open(path, "w"), indent=1)
    for k, v in out.items():
        print(k, json.dumps(v["_notes"]))
