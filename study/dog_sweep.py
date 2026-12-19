"""Contact sweep on the hero mesh for all four legs; derived limits; writes results/dog_contact.npz and dog_limits.json."""
import json, time, sys
import numpy as np
from dog import build_parts, solids_for, contact_grid, largest_box, LEGS
t0 = time.time()
P, lab, parts, samples = build_parts(nsample=int(sys.argv[1]) if len(sys.argv) > 1 else 6000)
S = solids_for(parts); print("solids", round(time.time() - t0, 1), "s", flush=True)
hips = np.arange(-120, 121, 1.0); knees = np.arange(-90, 181, 1.0)
i0, j0 = int(np.where(hips == 0)[0][0]), int(np.where(knees == 0)[0][0])
out, arrays = {}, {}
for k in LEGS:
    t = time.time()
    grid, depth, kf, kd = contact_grid(k, S, samples, hips, knees)
    box = largest_box(grid, i0, j0)
    if box is None:
        out[k] = {"error": "rest pose not free", "rest_depth": float(depth[i0, j0])}
        print(k, out[k]); continue
    i1, i2, j1, j2 = box
    out[k] = {"free_box_hip": [hips[i1], hips[i2]], "free_box_knee": [knees[j1], knees[j2]],
              "knee_free_range": [float(knees[kf][0]), float(knees[kf][-1])] if kf.any() else None,
              "rest_depth": float(depth[i0, j0]), "secs": round(time.time() - t, 1)}
    arrays[k + "_grid"], arrays[k + "_depth"], arrays[k + "_kneedepth"] = grid, depth, kd
    print(k, json.dumps(out[k]), flush=True)
hip_lo = max(v["free_box_hip"][0] for v in out.values()) + 2; hip_hi = min(v["free_box_hip"][1] for v in out.values()) - 2
kn_lo = max(v["free_box_knee"][0] for v in out.values()) + 2; kn_hi = min(v["free_box_knee"][1] for v in out.values()) - 2
out["derived_limits"] = {"hip_range_deg": [hip_lo, hip_hi], "knee_range_deg": [kn_lo, kn_hi],
                         "rule": "per leg largest-area free box containing (0,0) on the 1 degree grid; common box = intersection; shrunk 2 degrees"}
np.savez_compressed("results/dog_contact.npz", hips=hips, knees=knees, **arrays)
json.dump(out, open("results/dog_limits.json", "w"), indent=1)
print(json.dumps(out["derived_limits"]))
