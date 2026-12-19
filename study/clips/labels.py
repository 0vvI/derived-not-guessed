"""Phase B: label every hero vertex with the MuJoCo body it rides on (rigid skinning). Mesh units.
Rover: tyre cylinders -> wheel{i}. Fighter: tyre -> gwheel{i}; piston, fork and fender below the cylinder collar ->
strut{i} (collar heights read from measure/fx_gear_crops.png and fx_main_side.png: nose 0.066, main 0.072).
Dog: dog.segment rules -> {leg}_thigh / {leg}_shin. Everything else -> the root body.
usage: python clips/labels.py MACHINE"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
m = sys.argv[1]
V = np.load(os.path.join(HERE, "clips", m, "verts.npy")).astype(np.float64)
G = json.load(open(os.path.join(HERE, "measure", "geom.json")))
lab = np.zeros(len(V), np.int16)
if m == "rover_truck":
    names = ["chassis"]
    for i, w in enumerate(G[m]["wheels"]):
        inside = (np.abs(V[:, 0] - w["x"]) <= w["width"] / 2 + 0.002) & (np.hypot(V[:, 1] - w["y"], V[:, 2] - w["z"]) <= w["r"] + 0.002)
        lab[inside] = len(names); names.append(f"wheel{i}")
elif m == "stealth_fighter":
    names = ["airframe"]
    for i, g in enumerate(G[m]["gear"]):
        zc = 0.066 if g["name"] == "nose" else 0.072
        tyre = (np.abs(V[:, 0] - g["x"]) <= g["width"] / 2 + 0.002) & (np.hypot(V[:, 1] - g["y"], V[:, 2] - g["z"]) <= g["r"] + 0.002)
        strut = (np.abs(V[:, 0] - g["x"]) <= g["width"] / 2 + 0.008) & (np.abs(V[:, 1] - g["y"]) <= g["r"] + 0.006) & (V[:, 2] <= zc) & ~tyre
        lab[strut] = len(names); names.append(f"strut{i}")
        lab[tyre] = len(names); names.append(f"gwheel{i}")
else:
    from dog import segment, LEGS
    _, code = segment(V)
    names = ["torso"] + [f"{k}_{p}" for k in LEGS for p in ("thigh", "shin")]
    lab = code.astype(np.int16)
np.save(os.path.join(HERE, "clips", m, "labels.npy"), lab)
json.dump(names, open(os.path.join(HERE, "clips", m, "bodies.json"), "w"))
print(m, {n: int((lab == i).sum()) for i, n in enumerate(names)})
