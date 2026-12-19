"""v3: the fighter's proxy and F tests, generalised to any aircraft with one centreline gear and a pair of mains.

Frozen in prereg_v3.json. For the stealth fighter it reproduces sim.run_fighter (checked by v3/regress_fighter.py),
with two changes that only matter for other aircraft:
- sink speed 3.05 m/s at the machine's full size, Froude-scaled by sqrt(L / L_full) (v1/v2 used sqrt(L / 18 m), right
  only for the 18 m fighter);
- the half-step rule of prereg.json is implemented: a test is inconclusive if its verdict flips between dt and dt/2
  or its metric moves by more than 2% of its threshold.
Geometry: v3/measure/geom_v3.json, mesh frame (nose toward -Y, up +Z, tyre bottoms on z = 0), mesh units.
"""
import json
import math
import os
import sys

import mujoco
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from sim import SOLVER, box_inertia, common, contacts_of  # noqa: E402

GRAV = 9.81
TABLE_L = 0.30
VS_FULL = 3.05          # m/s at full size: the certification limit drop (10 ft/s)
GEOM_FILE = os.path.join(HERE, "measure", "geom_v3.json")


def machines():
    return json.load(open(GEOM_FILE))


def length(machine, size):
    return machines()[machine]["full_L"] if size == "full" else TABLE_L


def sink_speed(machine, size):
    return VS_FULL * math.sqrt(length(machine, size) / machines()[machine]["full_L"])


def kinds(machine):
    """(centreline gear name, pair name), e.g. ("nose", "main") or ("tail", "main")."""
    m = machines()[machine]
    return m["single"], m["pair"]


def geometry(machine, size):
    m = machines()[machine]
    L = length(machine, size)
    s = L / m["mesh_length"]
    gear = []
    for w in m["gear"]:
        b = w["stroke"] * s
        gear.append({"name": w["name"], "kind": w["kind"], "x": w["x"] * s, "y": w["y"] * s, "z": w["r"] * s,
                     "r": w["r"] * s, "width": w["width"] * s, "bump": b, "droop": 0.5 * b, "stroke": b})
    return {"machine": machine, "size": size, "L": L, "s": s, "tau": (L / GRAV) ** 0.5,
            "com": [c * s for c in m["com"]], "body_half": [h * s for h in m["body_half"]],
            "filled_volume": m["filled_volume"] * s ** 3, "gear": gear, "belly": m.get("belly_geoms", [])}


def air_geom(machine, p, size):
    """Condition W: the agent's declared travel replaces the measured one (stroke stays the measured one)."""
    g = geometry(machine, size)
    for gg in g["gear"]:
        a = p[gg["kind"]]
        gg["bump"], gg["droop"] = a.get("bump_m", gg["bump"]), a.get("droop_m", gg["droop"])
    return g


def xml(machine, p, size, dt_scale=1.0):
    g = air_geom(machine, p, size)
    L = g["L"]
    dt, tc, dflt = common(L, 2e-4 * math.sqrt(L) * dt_scale)
    m = p["total_mass_kg"]
    mu = p["gear_unsprung_mass_kg"]
    ms = m - sum(mu[gg["kind"]] for gg in g["gear"])
    I = box_inertia(ms, g["body_half"])
    gears = []
    for i, gg in enumerate(g["gear"]):
        a = p[gg["kind"]]
        mw = mu[gg["kind"]]
        r = gg["r"]
        gears.append(f'''
      <body name="strut{i}" pos="{gg['x']} {gg['y']} {gg['z']}">
        <joint name="strut{i}" type="slide" axis="0 0 1" limited="true" range="{-gg['droop']} {gg['bump']}" stiffness="{a['spring_stiffness_N_per_m']}"
               springref="{a['springref_m']}" damping="{a['damping_N_s_per_m']}"/>
        <inertial pos="0 0 0" mass="{1e-3 * mw}" diaginertia="{1e-3 * mw * r * r} {1e-3 * mw * r * r} {1e-3 * mw * r * r}"/>
        <body name="gwheel{i}">
          <joint name="gspin{i}" type="hinge" axis="1 0 0"/>
          <geom name="gtyre{i}" type="cylinder" size="{r} {gg['width'] / 2}" quat="0.7071068 0 0.7071068 0" mass="{mw}" rgba=".1 .1 .1 1"/>
        </body>
      </body>''')
    belly = "".join(
        f'<geom name="belly{k}" type="box" size="{b["half"][0] * g["s"]} {b["half"][1] * g["s"]} {b["half"][2] * g["s"]}" '
        f'pos="{b["pos"][0] * g["s"]} {b["pos"][1] * g["s"]} {b["pos"][2] * g["s"]}" mass="0" rgba=".7 .75 .8 .3"/>'
        for k, b in enumerate(g["belly"]))
    doc = f'''<mujoco model="{machine}">
  {SOLVER.format(dt=dt)}
  {dflt}
  <worldbody>
    <geom name="ground" type="plane" size="{20 * L} {20 * L} 1" rgba=".55 .55 .55 1"/>
    <body name="airframe" pos="0 0 0">
      <freejoint name="root"/>
      <inertial pos="{g['com'][0]} {g['com'][1]} {g['com'][2]}" mass="{ms}" diaginertia="{I[0]} {I[1]} {I[2]}"/>
      {belly}
      {''.join(gears)}
    </body>
  </worldbody>
</mujoco>'''
    return doc, g, dt


def run(machine, p, size, dt_scale=1.0, record=None):
    """F1 rest, F2/F3 drop, F0 contact; same procedure and thresholds as sim.run_fighter (v2 tests)."""
    res = {}
    doc, g, dt = xml(machine, p, size, dt_scale)
    L, tau = g["L"], g["tau"]
    n = len(g["gear"])
    vs = sink_speed(machine, size)
    thr = 0.02 * math.sqrt(GRAV * L)
    model = mujoco.MjModel.from_xml_string(doc)
    data = mujoco.MjData(model)
    adr = [model.joint(f"strut{i}").qposadr[0] for i in range(n)]
    mujoco.mj_forward(model, data)
    while data.time < 4 * tau:
        mujoco.mj_step(model, data)
    q = np.array([data.qpos[a] for a in adr])
    trav = np.array([gg["droop"] + gg["bump"] for gg in g["gear"]])
    lo = np.array([-gg["droop"] for gg in g["gear"]]); hi = np.array([gg["bump"] for gg in g["gear"]])
    frac = (q - lo) / trav
    res["F1_rest"] = {"pass": bool(np.all(q < hi - 0.05 * trav) and np.all(q > lo + 0.05 * trav)),
                      "q_over_travel": frac.round(3).tolist(),
                      # metric: smallest distance (fraction of travel) to the edge of the 5%..95% band; threshold 0
                      # would give a zero tolerance, so the tolerance is taken on the band width: 2% of 0.05
                      "metric": float(np.min(np.minimum(frac - 0.05, 0.95 - frac))), "tol": 0.02 * 0.05}
    data = mujoco.MjData(model)
    for i, a in enumerate(adr):
        data.qpos[a] = lo[i]
    data.qpos[2] = max(gg["droop"] for gg in g["gear"]) + 0.002 * L
    data.qvel[2] = -vs
    mujoco.mj_forward(model, data)
    tyres = [model.geom(f"gtyre{i}").id for i in range(n)]
    body = model.body("airframe").id
    W = model.body_subtreemass[body] * GRAV
    t_lift_end = 3.0 * tau
    first = [None] * n
    lost = [0.0] * n
    run_lost = [0.0] * n
    qmax = lo.copy()
    t_zero = t_lift_end
    late_bad = None
    belly = [model.geom(f"belly{k}").id for k in range(len(g["belly"]))]
    belly_hit = False
    z_first, rise = None, 0.0
    while data.time < t_lift_end + 6 * tau:
        t = data.time
        lift = W if t < 1.5 * tau else W * max(0.0, 1 - (t - 1.5 * tau) / (1.5 * tau))
        data.xfrc_applied[body, :] = 0
        data.xfrc_applied[body, 2] = lift
        mujoco.mj_step(model, data)
        q = np.array([data.qpos[a] for a in adr])
        qmax = np.maximum(qmax, q)
        on = contacts_of(model, data, tyres)
        if belly and contacts_of(model, data, belly).any():
            belly_hit = True
        for i in range(n):
            if on[i] and first[i] is None:
                first[i] = data.time
            if first[i] is not None:
                run_lost[i] = 0.0 if on[i] else run_lost[i] + model.opt.timestep
                lost[i] = max(lost[i], run_lost[i])
        if z_first is None and any(f is not None for f in first):
            z_first = data.xipos[body][2]
        if z_first is not None:
            rise = max(rise, data.xipos[body][2] - z_first)
        if record is not None and int(round(data.time / model.opt.timestep)) % record["every"] == 0:
            record["frames"].append((data.time, data.qpos.copy()))
        if data.time >= t_zero:
            vz = data.qvel[2]
            wx = data.qvel[3]
            if abs(vz) >= thr or abs(wx) * L / 2 >= thr:
                late_bad = data.time
    strike = bool(np.any(qmax > hi - 0.02 * trav))
    peak = (qmax - lo) / trav
    res["v2_F2_drop"] = {"pass": bool((not strike) and all(f is not None for f in first)),
                         "max_q_over_bump": (qmax / hi).round(3).tolist(), "all_tyres_touch": all(f is not None for f in first),
                         "com_rise_over_L": float(rise / L), "longest_contact_loss_over_tau": float(max(lost) / tau),
                         "belly_contact": belly_hit if belly else None,
                         # metric: deepest strut position as a fraction of travel; threshold 0.98
                         "metric": float(peak.max()), "tol": 0.02 * 0.98}
    settle = 0.0 if late_bad is None else (late_bad - t_zero)
    res["F3_settle"] = {"pass": bool(settle <= 3 * tau), "settle_over_tau": float(settle / tau),
                        "metric": float(settle / tau), "tol": 0.02 * 3.0}
    st = np.array([gg["stroke"] for gg in g["gear"]])
    res["v2_F0_contact"] = {"pass": bool(np.all(hi <= st + 1e-12)), "bump_over_stroke": (hi / st).round(3).tolist(),
                            "metric": float(np.max(hi / st)), "tol": 0.02 * 1.0}
    res["functional_v2"] = bool(all(res[k]["pass"] for k in TESTS))
    return res


TESTS = ("v2_F0_contact", "F1_rest", "v2_F2_drop", "F3_settle")


def judge(a, b):
    """prereg.json half-step rule: per test pass / fail / inconclusive from the dt and dt/2 runs."""
    out = {}
    for k in TESTS:
        pa, pb = a[k]["pass"], b[k]["pass"]
        moved = abs(a[k]["metric"] - b[k]["metric"]) > a[k]["tol"]
        out[k] = "inconclusive" if (pa != pb or moved) else ("pass" if pa else "fail")
    v = list(out.values())
    out["verdict"] = "fail" if "fail" in v else ("inconclusive" if "inconclusive" in v else "pass")
    return out


def run_both(machine, p, size):
    a = run(machine, p, size, 1.0)
    b = run(machine, p, size, 0.5)
    return {"dt": a, "dt_half": b, "tests": judge(a, b)}
