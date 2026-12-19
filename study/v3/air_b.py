"""v3b drop test (V3-F1 fix): the same proxy and tests as air.py, with one change in the lift model.

v2/v3: lift = weight at the centre of mass for 1.5 tau after the start, then ramped to 0 over 1.5 tau. After any
rebound the airframe is weightless and floats up, then falls back from height when the lift runs out.
v3b: lift = weight from the start until the airframe first stops descending after the first tyre contact (the
centre of mass's vertical speed reaches 0, the end of the impact stroke); from then on lift = 0. This is the
effect of the certification reduced-mass drop: the struts absorb the sink-speed energy with lift cancelling weight,
and the aircraft then carries its own weight. F3 counts from the lift removal; the run lasts until removal + 6 tau.
F0, F1 and the F2/F3 thresholds, the half-step rule and the sink speed are unchanged.
"""
import math

import mujoco
import numpy as np

from air import GRAV, TESTS, contacts_of, sink_speed, xml


def run_b(machine, p, size, dt_scale=1.0, record=None):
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
    first = [None] * n
    lost = [0.0] * n
    run_lost = [0.0] * n
    qmax = lo.copy()
    t_zero = None
    late_bad = None
    t_cap = 20 * tau                       # lift must come off well before this; otherwise the drop never stopped
    while True:
        t = data.time
        if t_zero is not None and t >= t_zero + 6 * tau:
            break
        if t_zero is None and t >= t_cap:
            break
        data.xfrc_applied[body, :] = 0
        if t_zero is None:
            data.xfrc_applied[body, 2] = W
        mujoco.mj_step(model, data)
        q = np.array([data.qpos[a] for a in adr])
        qmax = np.maximum(qmax, q)
        on = contacts_of(model, data, tyres)
        for i in range(n):
            if on[i] and first[i] is None:
                first[i] = data.time
            if first[i] is not None:
                run_lost[i] = 0.0 if on[i] else run_lost[i] + model.opt.timestep
                lost[i] = max(lost[i], run_lost[i])
        if t_zero is None and any(f is not None for f in first) and data.qvel[2] >= 0.0:
            t_zero = data.time
        if record is not None and int(round(data.time / model.opt.timestep)) % record["every"] == 0:
            record["frames"].append((data.time, data.qpos.copy(), 0.0 if t_zero is not None else 1.0))
        if t_zero is not None and data.time > t_zero:
            if abs(data.qvel[2]) >= thr or abs(data.qvel[3]) * L / 2 >= thr:
                late_bad = data.time
    strike = bool(np.any(qmax > hi - 0.02 * trav))
    peak = (qmax - lo) / trav
    res["v2_F2_drop"] = {"pass": bool((not strike) and all(f is not None for f in first)),
                         "max_q_over_bump": (qmax / hi).round(3).tolist(), "all_tyres_touch": all(f is not None for f in first),
                         "lift_off_at_over_tau": None if t_zero is None else float(t_zero / tau),
                         "longest_contact_loss_over_tau": float(max(lost) / tau),
                         "metric": float(peak.max()), "tol": 0.02 * 0.98}
    settle = 99.0 if t_zero is None else (0.0 if late_bad is None else (late_bad - t_zero) / tau)
    res["F3_settle"] = {"pass": bool(settle <= 3.0), "settle_over_tau": float(settle), "metric": float(settle),
                        "tol": 0.02 * 3.0}
    st = np.array([gg["stroke"] for gg in g["gear"]])
    res["v2_F0_contact"] = {"pass": bool(np.all(hi <= st + 1e-12)), "bump_over_stroke": (hi / st).round(3).tolist(),
                            "metric": float(np.max(hi / st)), "tol": 0.02 * 1.0}
    res["functional_v2"] = bool(all(res[k]["pass"] for k in TESTS))
    return res


def judge(a, b):
    out = {}
    for k in TESTS:
        pa, pb = a[k]["pass"], b[k]["pass"]
        moved = abs(a[k]["metric"] - b[k]["metric"]) > a[k]["tol"]
        out[k] = "inconclusive" if (pa != pb or moved) else ("pass" if pa else "fail")
    v = list(out.values())
    out["verdict"] = "fail" if "fail" in v else ("inconclusive" if "inconclusive" in v else "pass")
    return out


def run_both_b(machine, p, size):
    a = run_b(machine, p, size, 1.0)
    b = run_b(machine, p, size, 0.5)
    return {"dt": a, "dt_half": b, "tests": judge(a, b)}
