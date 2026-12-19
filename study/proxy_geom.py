"""Shared proxy geometry for both arms: measured mesh numbers (measure/geom.json) scaled to a size.

Mesh frame: Blender axes of the hero GLB, nose toward -Y, up +Z, ground at z = 0, mesh length MESH_L.
Sizes follow each pack's asset.json size_m (deviation D-2 in RESULTS.md) and the 0.30 m tabletop length.
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "measure", "geom.json")))
MESH_L = G["mesh_length"]
FULL_L = {"rover_truck": 7.0, "stealth_fighter": 18.0, "robot_dog": 0.9}   # asset.json size_m
TABLE_L = 0.30
GRAV = 9.81
# centre of mass and body box from the filled voxel model of each hero mesh (measure step), mesh units
COM = {"rover_truck": [0.0, -0.057, 0.215], "stealth_fighter": [-0.002, 0.097, 0.14], "robot_dog": [0.008, 0.031, 0.444]}
BODY_BOX = {  # half sizes and centre of the rigid body's inertia box, mesh units
    "rover_truck": {"half": [0.17, 0.49, 0.13], "centre": [0.0, 0.0, 0.25]},
    "stealth_fighter": {"half": [0.25, 0.49, 0.05], "centre": [0.0, 0.0, 0.14]},
    "robot_dog": {"half": [0.15, 0.30, 0.10], "centre": [0.0, 0.03, 0.50]},
}
FILLED_VOL = {"rover_truck": 0.0381, "stealth_fighter": 0.0166, "robot_dog": 0.015}  # mesh units^3


def length(asset, size):
    return FULL_L[asset] if size == "full" else TABLE_L


def scale(asset, size):
    return length(asset, size) / MESH_L


def geometry(asset, size):
    """Everything both arms share, in metres, mesh frame scaled."""
    s = scale(asset, size)
    L = length(asset, size)
    out = {"asset": asset, "size": size, "L": L, "s": s, "tau": (L / GRAV) ** 0.5,
           "com": [c * s for c in COM[asset]],
           "body_half": [h * s for h in BODY_BOX[asset]["half"]],
           "body_centre": [c * s for c in BODY_BOX[asset]["centre"]],
           "filled_volume": FILLED_VOL[asset] * s ** 3}
    if asset == "rover_truck":
        g = G["rover_truck"]
        b = g["bump"] * s
        out.update(r=g["r"] * s, bump=b, droop=0.5 * b,
                   wheels=[{"x": w["x"] * s, "y": w["y"] * s, "z": w["z"] * s, "width": w["width"] * s,
                           "clearance": w["clearance"] * s} for w in g["wheels"]])
        ys = sorted(w["y"] for w in g["wheels"])
        out["axles_y"] = [0.5 * (ys[i] + ys[i + 1]) * s for i in (0, 2, 4)]   # left/right pairs
    elif asset == "stealth_fighter":
        gear = []
        for w in G["stealth_fighter"]["gear"]:
            b = w["bump"] * s
            gear.append({"name": w["name"], "x": w["x"] * s, "y": w["y"] * s, "z": w["z"] * s, "r": w["r"] * s,
                         "width": w["width"] * s, "bump": b, "droop": 0.5 * b})
        out["gear"] = gear
    else:
        d = G["robot_dog"]
        legs = {}
        for k, v in d["legs"].items():
            hip, knee, foot = (np.array(v[j]) * s for j in ("hip", "knee", "foot"))
            legs[k] = {"hip": hip.tolist(), "knee": knee.tolist(), "foot": foot.tolist(),
                       "thigh": float(np.linalg.norm(knee - hip)), "shin": float(np.linalg.norm(foot - knee))}
        out.update(legs=legs, foot_r=d["foot_r"] * s, hip_housing_r=d["hip_housing_r"] * s,
                   knee_housing_r=d["knee_housing_r"] * s, body_underside=d["body_underside_z"] * s)
    return out


if __name__ == "__main__":
    for a in FULL_L:
        for sz in ("full", "tabletop"):
            g = geometry(a, sz)
            print(a, sz, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in g.items()
                                     if k in ("L", "s", "tau", "r", "bump", "droop")}))
