"""Record MuJoCo trajectories for the clips and turn them into per-frame rigid transforms of the hero-mesh parts.
M_B(t) = T_B(t) T_B(0)^-1 T_root(0): maps a mesh vertex (scaled to metres, pictured pose) riding on body B to the world.
usage: python clips/traj.py MACHINE ARM_LABEL [SIZE]   (ARM_LABEL = derived or a predict/raw label; SIZE tabletop|full)
Full size (lab clips) plays in real time. The fighter gets a pre-roll: before t = 0 the frozen test's own initial state
(struts at full droop, sink 3.05 m/s, lift = weight, so no net force) is extended backwards at constant velocity."""
import json, math, os, sys
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
from score import parse, normalise
from sim import run_rover, rover_xml, run_fighter, fighter_geom
from proxy_geom import geometry

FPS = 24
SLOW = {"rover_truck": 2, "stealth_fighter": 4}
PREROLL_S = 0.5   # fighter, full size only

def params(machine, label, size="tabletop"):
    if label == "derived":
        return json.load(open(os.path.join(HERE, "results", "derived_all_v2.json")))[f"{machine}__{size}"]
    d = parse(open(os.path.join(HERE, "predict", "raw", label + ".txt")).read())
    p, why = normalise(machine, d, withheld=("withheld" in label))
    assert p is not None, why
    return p

def T(data, b):
    M = np.eye(4); M[:3, :3] = data.xmat[b].reshape(3, 3); M[:3, 3] = data.xpos[b]; return M

def transforms(model, frames, names):
    data = mujoco.MjData(model)
    mujoco.mj_resetData(model, data); mujoco.mj_kinematics(model, data)
    ids = [model.body(n).id for n in names]
    T0 = [T(data, b) for b in ids]
    R0 = T0[0]
    mats = np.zeros((len(frames), len(ids), 4, 4), np.float32)
    for f, (t, q) in enumerate(frames):
        data.qpos[:] = q; mujoco.mj_kinematics(model, data)
        for j, b in enumerate(ids):
            mats[f, j] = T(data, b) @ np.linalg.inv(T0[j]) @ R0
    return mats

if __name__ == "__main__":
    machine, label = sys.argv[1], sys.argv[2]
    size = sys.argv[3] if len(sys.argv) > 3 else "tabletop"
    assert label == "derived" or f"__{size}__" in label, (label, size)
    slow = SLOW[machine] if size == "tabletop" else 1
    names = json.load(open(os.path.join(HERE, "clips", machine, "bodies.json")))
    p = params(machine, label, size)
    g = geometry(machine, size)
    rec = {"frames": []}
    extra = {}
    if machine == "rover_truck":
        _, c = rover_xml(p, size)
        dt = c["dt"]
        rec["every"] = max(1, int(round(1.0 / (FPS * slow) / dt)))
        res, model, data = run_rover(p, size, record=rec)
        adr = [model.joint(f"susp{i}").qposadr[0] for i in range(6)]
        Q = np.array([[q[a] for a in adr] for _, q in rec["frames"]])
        b, d = np.asarray(c["b"]), np.asarray(c["d"])
        extra = {"q": Q, "strike": Q > b - 0.02 * (b + d), "bump": b, "droop": d,
                 "course": json.dumps({k: (v.tolist() if hasattr(v, "tolist") else v) for k, v in c.items()})}
    else:
        gg = fighter_geom(p, size)
        dt = 2e-4 * math.sqrt(g["L"])
        rec["every"] = max(1, int(round(1.0 / (FPS * slow) / dt)))
        res, model, data = run_fighter(p, size, record=rec)
        if size == "full":
            # rebuild run_fighter's own starting state (qpos0, struts at full droop, root lifted so the lowest tyre clears
            # by 0.002 L) and extend it backwards at the sink speed: t = -(N-1)/FPS ... 0; the recording starts one step later
            vs = 3.05 * math.sqrt(g["L"] / 18.0)
            q_init = model.qpos0.copy()
            for i, x in enumerate(gg["gear"]):
                q_init[model.joint(f"strut{i}").qposadr[0]] = -x["droop"]
            q_init[2] = max(x["droop"] for x in gg["gear"]) + 0.002 * g["L"]
            pre = []
            for k in range(int(round(PREROLL_S * FPS)) - 1, -1, -1):
                q = q_init.copy(); q[2] += vs * k / FPS
                pre.append((-k / FPS, q))
            assert rec["frames"][0][0] > 0
            rec["frames"] = pre + rec["frames"]
        adr = [model.joint(f"strut{i}").qposadr[0] for i in range(3)]
        Q = np.array([[q[a] for a in adr] for _, q in rec["frames"]])
        hi = np.array([x["bump"] for x in gg["gear"]]); lo = np.array([-x["droop"] for x in gg["gear"]])
        tau = g["tau"]
        tt = np.array([t for t, _ in rec["frames"]])
        lift = np.where(tt < 1.5 * tau, 1.0, np.clip(1 - (tt - 1.5 * tau) / (1.5 * tau), 0.0, 1.0))   # fraction of weight, as in run_fighter
        extra = {"q": Q, "strike": Q > hi - 0.02 * (hi - lo), "bump": hi, "droop": -lo, "lift": lift,
                 "course": json.dumps({"L": g["L"], "tau": g["tau"], "com": g["com"]})}
    times = np.array([t for t, _ in rec["frames"]])
    mats = transforms(model, rec["frames"], names)
    tag = label + ("_full" if (label == "derived" and size == "full") else "")
    out = os.path.join(HERE, "clips", machine, f"traj_{tag}.npz")
    np.savez_compressed(out, names=np.array(names), mats=mats, times=times, slow=slow, fps=FPS, size=size,
                        scale=g["s"], result=json.dumps(res), **extra)
    print(label, "frames", len(times), "sim seconds", round(times[-1] - times[0], 3), "strike frames", int(extra["strike"].any(1).sum()),
          "functional_v2", res.get("functional_v2"))
