"""Dog bench clip: the torso stands on a pedestal (lifted LIFT m), all four legs trace the border of the declared
hip x knee box (0,0) -> (h0,0) -> (h0,k1) -> (h1,k1) -> (h1,k0) -> (0,k0) -> (0,0), 1.1 s per leg of the path, eased.
A leg is flagged in a frame when its (hip, knee) cell is blocked on the hero-mesh contact grid (D1, D-6) at both knee
seam rings, 0.050 and 0.060: only contacts that do not depend on the seam choice are shown.
usage: python clips/traj_dog.py ARM_LABEL [SIZE]   (the lift scales with the dog: 0.04 m at 30 cm)"""
import json, math, os, sys
import numpy as np
import mujoco
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "clips"))
from traj import params, transforms
from dog import dog_xml, LEGS
from proxy_geom import geometry
FPS, SEG, LIFT = 24, 1.1, 0.04
label = sys.argv[1]
size = sys.argv[2] if len(sys.argv) > 2 else "tabletop"
assert label == "derived" or f"__{size}__" in label, (label, size)
p = params("robot_dog", label, size)
g = geometry("robot_dog", size)
LIFT = LIFT * g["L"] / 0.30
xml, _ = dog_xml(p, size)
model = mujoco.MjModel.from_xml_string(xml)
h0, h1 = p["hip_range_deg"]; k0, k1 = p["knee_range_deg"]
path = [(0, 0), (h0, 0), (h0, k1), (h1, k1), (h1, k0), (0, k0), (0, 0)]
n = int(round(SEG * FPS))
pts = [path[0]]
for a, b in zip(path[:-1], path[1:]):
    for i in range(1, n + 1):
        u = 0.5 - 0.5 * math.cos(math.pi * i / n)
        pts.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
pts = [path[0]] * 12 + pts + [path[-1]] * 12
Z = np.load(os.path.join(HERE, "results", "dog_contact.npz"))
Z6 = np.load(os.path.join(HERE, "results", "dog_contact_ring060.npz"))
assert (Z6["hips"] == Z["hips"]).all() and (Z6["knees"] == Z["knees"]).all()
hips, knees = Z["hips"], Z["knees"]
frames, flag, depth = [], [], []
for f, (hp, kn) in enumerate(pts):
    q = np.zeros(model.nq); q[2] = LIFT; q[3] = 1.0
    row, drow = [], []
    for k in LEGS:
        q[model.joint(f"{k}_hip").qposadr[0]] = math.radians(hp)
        q[model.joint(f"{k}_knee").qposadr[0]] = math.radians(kn)
        i = int(np.argmin(np.abs(hips - hp))); j = int(np.argmin(np.abs(knees - kn)))
        robust = not bool(Z[k + "_grid"][i, j]) and not bool(Z6[k + "_grid"][i, j])
        row.append(robust); drow.append(float(Z6[k + "_depth"][i, j]) if robust else 0.0)
    frames.append((f / FPS, q)); flag.append(row); depth.append(drow)
names = json.load(open(os.path.join(HERE, "clips", "robot_dog", "bodies.json")))
mats = transforms(model, frames, names)
flag = np.array(flag); depth = np.array(depth)
# map leg flags to the body list (thigh and shin of the flagged leg)
strike = np.zeros((len(frames), len(names)), bool)
for li, k in enumerate(LEGS):
    for part in ("thigh", "shin"):
        strike[:, names.index(f"{k}_{part}")] = flag[:, li]
tag = label + ("_full" if (label == "derived" and size == "full") else "")
out = os.path.join(HERE, "clips", "robot_dog", f"traj_{tag}.npz")
np.savez_compressed(out, names=np.array(names), mats=mats, times=np.array([t for t, _ in frames]), slow=1, fps=FPS, size=size,
                    scale=g["s"], strike=strike, leg_depth=depth, angles=np.array(pts),
                    course=json.dumps({"L": g["L"], "lift": LIFT, "underside": 0.40 * g["s"]}))
print(label, "frames", len(frames), "flagged frames", int(flag.any(1).sum()), "max depth/L", round(float(depth.max() / 0.981), 4))
