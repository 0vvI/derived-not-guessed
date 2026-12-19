"""D-6 contact sweep on filled solids (dog_solid.py); writes results/dog_contact.npz and results/dog_limits.json
(the shell-based D-5 versions are kept as *_D5.*)."""
import json, sys, time
import numpy as np
import os
from dog import build_parts, largest_box, LEGS, PEN, H, G
if os.environ.get("KNEE_R"):
    G["knee_housing_r"] = float(os.environ["KNEE_R"])
SUF = os.environ.get("SUF", "")
from dog_solid import build, contact_grid
t0 = time.time()
fields, info = build()
P, lab, parts, samples = build_parts(nsample=int(sys.argv[1]) if len(sys.argv) > 1 else 16000)
hips = np.arange(-120, 121, 1.0); knees = np.arange(-90, 181, 1.0)
i0, j0 = int(np.where(hips == 0)[0][0]), int(np.where(knees == 0)[0][0])
out, arrays = {"solid_info": info}, {}
for k in LEGS:
    t = time.time()
    grid, depth, kf, kd = contact_grid(k, fields, samples, hips, knees, PEN + H)
    box = largest_box(grid, i0, j0)
    arrays[k + "_grid"], arrays[k + "_depth"], arrays[k + "_kneedepth"] = grid, depth, kd
    if box is None:
        out[k] = {"error": "rest pose not free", "rest_depth": float(depth[i0, j0])}
        print(k, out[k], flush=True); continue
    i1, i2, j1, j2 = box
    out[k] = {"free_box_hip": [hips[i1], hips[i2]], "free_box_knee": [knees[j1], knees[j2]],
              "knee_free_range": [float(knees[kf][0]), float(knees[kf][-1])] if kf.any() else None,
              "rest_depth": float(depth[i0, j0]), "blocked_cells": int((~grid).sum()), "secs": round(time.time() - t, 1)}
    print(k, json.dumps(out[k]), flush=True)
legs = [out[k] for k in LEGS if "free_box_hip" in out[k]]
out["derived_limits"] = {"hip_range_deg": [max(v["free_box_hip"][0] for v in legs) + 2, min(v["free_box_hip"][1] for v in legs) - 2],
                         "knee_range_deg": [max(v["free_box_knee"][0] for v in legs) + 2, min(v["free_box_knee"][1] for v in legs) - 2],
                         "rule": "per leg largest-area free box containing (0,0) on the 1 degree grid; common box = intersection; shrunk 2 degrees; filled solids (D-6)"}
np.savez_compressed(f"results/dog_contact{SUF}.npz", hips=hips, knees=knees, **arrays)
json.dump(out, open(f"results/dog_limits{SUF}.json", "w"), indent=1)
print(json.dumps(out["derived_limits"]), f"total {time.time() - t0:.0f} s")
