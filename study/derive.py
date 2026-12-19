"""Derived arm: physical numbers from what each part must do (rules frozen in prereg.json).

Every value comes from shared geometry (proxy_geom.py), gravity and the stated test loads. No model is asked.
"""
import json
import math
import sys

import numpy as np

from proxy_geom import GRAV, geometry


def peak_from(x0, v0, omega, zeta, t_end=None):
    """Peak displacement of x'' + 2 zeta omega x' + omega^2 x = 0 from x0 with speed v0 (closed form sampled)."""
    t = np.linspace(0, t_end or 4 * 2 * math.pi / omega, 20001)
    if zeta < 1:
        wd = omega * math.sqrt(1 - zeta ** 2)
        A, B = x0, (v0 + zeta * omega * x0) / wd
        x = np.exp(-zeta * omega * t) * (A * np.cos(wd * t) + B * np.sin(wd * t))
    else:
        r = -omega * zeta
        x = np.exp(r * t) * (x0 + (v0 - r * x0) * t)
    return float(x.max())


def pick_zeta(x0, v0, omega, limit):
    for z in np.arange(0.30, 1.0001, 0.01):
        if peak_from(x0, v0, omega, float(z)) <= limit:
            return round(float(z), 2), True
    return 1.0, False


def rover(size, mass_scale=1.0):
    g = geometry("rover_truck", size)
    m = 500.0 * g["filled_volume"] * mass_scale
    m_w = 0.02 * m
    m_s = m - 6 * m_w
    ys = np.array(g["axles_y"])
    ycg = g["com"][1]
    # minimum-norm axle loads with force and pitch-moment balance
    A = np.vstack([np.ones(3), ys])
    W = A.T @ np.linalg.solve(A @ A.T, np.array([m_s * GRAV, m_s * GRAV * ycg]))
    d, b = g["droop"], g["bump"]
    h = 0.05 * g["L"]
    v_land = math.sqrt(2 * GRAV * h)
    axles = {}
    notes = {}
    for name, Wa in zip(("front", "middle", "rear"), W):
        Wc = Wa / 2                     # per wheel
        k = Wc / d
        mc = Wc / GRAV
        omega = math.sqrt(k / mc)
        zeta, ok = pick_zeta(-d, v_land, omega, 0.9 * b)   # from full droop, gravity on: equilibrium is q = 0
        axles[name] = {"spring_stiffness_N_per_m": k, "damping_N_s_per_m": 2 * zeta * math.sqrt(k * mc),
                       "springref_m": -d}
        notes[name] = {"load_N": Wc, "zeta": zeta, "zeta_feasible": ok}
    return {"total_mass_kg": m, "wheel_mass_kg": m_w, "axles": axles, "_notes": notes}


def fighter(size, mass_scale=1.0):
    g = geometry("stealth_fighter", size)
    m = 500.0 * g["filled_volume"] * mass_scale
    mu = 0.02 * m
    nose, main = g["gear"][0], g["gear"][1]
    m_s = m - 3 * mu
    ycg = g["com"][1]
    Wn = m_s * GRAV * (main["y"] - ycg) / (main["y"] - nose["y"])
    Wm = (m_s * GRAV - Wn) / 2
    vs = 3.05 * math.sqrt(g["L"] / 18.0)
    out = {"total_mass_kg": m, "gear_unsprung_mass_kg": {"nose": mu, "main": mu}, "_notes": {}}
    for name, Wg, gg in (("nose", Wn, nose), ("main", Wm, main)):
        d, b = gg["droop"], gg["bump"]
        k = Wg / d
        mg = Wg / GRAV
        omega = math.sqrt(k / mg)
        # lift = weight: equilibrium at full extension; start there with the sink rate; limit measured from there
        zeta, ok = pick_zeta(0.0, vs, omega, d + 0.9 * b)
        out[name] = {"spring_stiffness_N_per_m": k, "damping_N_s_per_m": 2 * zeta * math.sqrt(k * mg), "springref_m": -d}
        out["_notes"][name] = {"load_N": Wg, "zeta": zeta, "zeta_feasible": ok}
    return out


def dog_masses(size, mass_scale=1.0):
    g = geometry("robot_dog", size)
    m = 1000.0 * g["filled_volume"] * mass_scale
    return {"body_mass_kg": 0.68 * m, "thigh_mass_kg": 0.05 * m, "shin_mass_kg": 0.03 * m}


if __name__ == "__main__":
    out = {}
    for size in ("full", "tabletop"):
        out[f"rover_truck__{size}"] = rover(size)
        out[f"stealth_fighter__{size}"] = fighter(size)
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "results/derived_rover_fighter.json", "w"), indent=1)
    for k, v in out.items():
        print(k, json.dumps(v["_notes"]))
