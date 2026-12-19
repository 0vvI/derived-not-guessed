"""C1 (GH demo): v3b trajectory of the full-size stealth fighter, GPT s2 withheld answer (condition W).

The full-size fighter branch of clips/traj.py, with the same pre-roll, keys and frame rule, but simulated with
v3/air_b.py run_b (the v3b drop test: lift = weight until the airframe first stops descending after the first tyre
contact, then no lift). lift = 1.0 for t < t_off and 0.0 after, with t_off = lift_off_at_over_tau x tau from that run.
Writes clips/stealth_fighter/traj_<label>_v3b.npz and prints the checks.
usage: python clips/traj_v3b.py
"""
import json
import os
import sys

import mujoco
import numpy as np

CLIPS = os.path.dirname(os.path.abspath(__file__))
FP = os.path.dirname(CLIPS)
for _p in (FP, CLIPS, os.path.join(FP, "v3")):      # inserted at 0 each time: v3 ends up first on the path
    sys.path.insert(0, _p)
import air                    # noqa: E402  v3/air.py: geometry, xml, sink speed
from air_b import run_b       # noqa: E402  v3/air_b.py: the v3b drop test
import traj                   # noqa: E402  clips/traj.py: params, transforms, FPS, PREROLL_S, geometry

MACHINE, SIZE = "stealth_fighter", "full"
LABEL = "gpt__stealth_fighter__full__withheld__s2"
OUT = os.path.join(CLIPS, MACHINE, f"traj_{LABEL}_v3b.npz")
V2_NPZ = os.path.join(CLIPS, MACHINE, f"traj_{LABEL}.npz")
SCORES_V2 = os.path.join(FP, "results", "scores_v2_rover_truck_stealth_fighter_robot_dog.json")
REGRESS_B = os.path.join(FP, "v3", "results", "regress_fighter_b.json")


def same_numbers(a, b):
    """Recursive equality of nested dicts/lists of numbers and strings (tolerance 1e-12 relative)."""
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same_numbers(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(same_numbers(x, y) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-12 * max(1.0, abs(a), abs(b))
    return a == b


def main():
    names = json.load(open(os.path.join(CLIPS, MACHINE, "bodies.json")))
    p = traj.params(MACHINE, LABEL, SIZE)
    doc, g, dt = air.xml(MACHINE, p, SIZE)
    model = mujoco.MjModel.from_xml_string(doc)
    n = len(g["gear"])

    # ---- (a) body names of the air_b model
    have = [model.body(i).name for i in range(model.nbody)]
    missing = [x for x in names if x not in have]
    print("(a) bodies.json names:", names)
    print("    air_b model bodies:", have)
    if missing:
        print("STOP: names not in the air_b model:", missing)
        sys.exit(2)
    print("    all", len(names), "names exist in the air_b model: ok")

    # geometry and speed must agree with the v2 geometry the v2 npz used
    gp = traj.geometry(MACHINE, SIZE)
    assert abs(g["s"] - gp["s"]) < 1e-12 and abs(g["L"] - gp["L"]) < 1e-12 and abs(g["tau"] - gp["tau"]) < 1e-12
    assert np.allclose(g["com"], gp["com"], rtol=0, atol=1e-12)
    assert abs(air.sink_speed(MACHINE, SIZE) - 3.05 * (gp["L"] / 18.0) ** 0.5) < 1e-12
    assert abs(model.opt.timestep - dt) < 1e-15
    L, tau, vs = g["L"], g["tau"], air.sink_speed(MACHINE, SIZE)
    print(f"    scale {g['s']:.6f} m/unit, L {L} m, tau {tau:.5f} s, sink {vs:.4f} m/s, dt {dt:.6e} s (same as v2 geometry)")

    # params must be the same answer as the v2 scores file (what regress_fighter_b.py used)
    S = json.load(open(SCORES_V2))
    same = same_numbers(S["params"][LABEL], p)
    print("    params equal the v2 scores file entry:", same)
    assert same

    # ---- pre-roll, as traj.py: the drop's own initial state (struts at full droop, root lifted), extended backwards
    data = mujoco.MjData(model)
    adr = [model.joint(f"strut{i}").qposadr[0] for i in range(n)]
    for i, gg in enumerate(g["gear"]):
        data.qpos[adr[i]] = -gg["droop"]
    data.qpos[2] = max(gg["droop"] for gg in g["gear"]) + 0.002 * L
    q_init = data.qpos.copy()
    print("    initial quaternion vs qpos0:", np.round(q_init[3:7], 6).tolist(), np.round(model.qpos0[3:7], 6).tolist())
    FPS = traj.FPS
    pre = []
    for k in range(int(round(traj.PREROLL_S * FPS)) - 1, -1, -1):
        q = q_init.copy(); q[2] += vs * k / FPS
        pre.append((-k / FPS, q))

    # ---- the v3b run (dt) with the same recording rule as traj.py (one frame per 1/FPS of sim time)
    every = max(1, int(round(1.0 / FPS / model.opt.timestep)))
    rec = {"every": every, "frames": []}
    res = run_b(MACHINE, p, SIZE, 1.0, record=rec)
    assert rec["frames"][0][0] > 0
    sim = [(t, q) for t, q, _ in rec["frames"]]
    flags = [f for _, _, f in rec["frames"]]
    frames = pre + sim
    t_off = res["v2_F2_drop"]["lift_off_at_over_tau"] * tau
    times = np.array([t for t, _ in frames])
    lift = np.where(times < t_off, 1.0, 0.0)
    lift_flag = np.array([1.0 if t < t_off else 0.0 for t, _ in sim])
    agree = int(np.sum(lift_flag == np.array(flags)))
    print(f"    recorded frames: pre-roll {len(pre)} + sim {len(sim)} = {len(frames)}; frame step {every} steps = {every * model.opt.timestep:.6f} s"
          f" (1/{FPS} = {1 / FPS:.6f})")

    # ---- (b) the verdicts
    print("(b) dt run functional_v2 (all of F0, F1, F2, F3):", res["functional_v2"],
          {k: bool(res[k]["pass"]) for k in ("v2_F0_contact", "F1_rest", "v2_F2_drop", "F3_settle")})
    reg = json.load(open(REGRESS_B))["answers"][LABEL]
    print("    regress_fighter_b.json: v2 functional", reg["v2_functional"], "| v3 tests", reg["v3_tests"])
    assert res["functional_v2"] and reg["v3_tests"]["verdict"] == "pass"
    print("    lift flag of run_b agrees with lift = 1 for t < t_off on", agree, "of", len(sim), "sim frames")

    # ---- (c) frames, t_off, peaks
    Q = np.array([[q[a] for a in adr] for _, q in frames])
    hi = np.array([gg["bump"] for gg in g["gear"]]); lo = np.array([-gg["droop"] for gg in g["gear"]])
    strike = Q > hi - 0.02 * (hi - lo)
    rec_peak = Q.max(0) / hi
    run_peak = np.array(res["v2_F2_drop"]["max_q_over_bump"])
    print(f"(c) frames {len(frames)}, sim {times[-1] - times[0]:.3f} s, t_off {t_off:.4f} s = {res['v2_F2_drop']['lift_off_at_over_tau']:.4f} tau")
    print("    peak q / bump per strut, whole run (run_b):", run_peak.round(4).tolist(), "< 0.98:", bool(np.all(run_peak < 0.98)))
    print("    peak q / bump per strut, recorded frames:", rec_peak.round(4).tolist())
    print("    recorded frames inside the strike band (traj.py rule):", int(strike.any(1).sum()),
          "| run_b F2 pass (no strut past the band, all tyres touch):", bool(res["v2_F2_drop"]["pass"]))
    print("    contact loss longest", round(res["v2_F2_drop"]["longest_contact_loss_over_tau"], 4), "tau")

    # ---- (d) continuity with the pre-roll and with the v2 trajectory (identical dynamics while lift = weight)
    t1, q1 = sim[0]
    dz = q1[2] - q_init[2]
    print(f"(d) pre-roll last frame t = {pre[-1][0]:.4f} s, state = initial state: {np.array_equal(pre[-1][1], q_init)}")
    print(f"    first sim frame t = {t1:.6f} s ({t1 * FPS:.4f} frames), root dz = {dz:.6e} m, -vs*t = {-vs * t1:.6e} m,"
          f" diff {dz + vs * t1:+.3e} m")
    assert abs(t1 - 1 / FPS) < 0.01 / FPS
    v2 = np.load(V2_NPZ)
    q2 = v2["q"]
    n_pre = len(pre)
    print(f"    v2 npz first sim frame strut positions {q2[n_pre].round(6).tolist()} vs v3b {Q[n_pre].round(6).tolist()}")
    print(f"    max |v3b - v2| over the pre-roll and first sim frame: {np.abs(Q[:n_pre + 1] - q2[:n_pre + 1]).max():.3e} m")

    # ---- write the npz (keys as traj.py)
    mats = traj.transforms(model, frames, names)
    np.savez_compressed(OUT, names=np.array(names), mats=mats, times=times, slow=1, fps=FPS, size=SIZE, scale=g["s"],
                        result=json.dumps(res), q=Q, strike=strike, bump=hi, droop=-lo, lift=lift,
                        course=json.dumps({"L": g["L"], "tau": g["tau"], "com": g["com"]}))
    print("wrote", OUT, "mats", mats.shape, "lift on frames", int(lift.sum()), "of", len(lift))


if __name__ == "__main__":
    main()
