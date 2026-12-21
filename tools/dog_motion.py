"""Dog-only display track: zero pose to each closest sampled same-side foot pair.

Smoothstep interpolation of joint angles only. Positions come from MuJoCo
mj_forward on the archived model, so they include the resting geometry offsets.
No gait, dynamics or contact claim is made for the intermediate frames.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foot_clearance as fc  # noqa: E402

LEGS = ("FL", "FR", "RL", "RR")
TOL_M = 1e-10


def smoothstep(t):
    t = min(max(float(t), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def _xyz(v):
    return [float(x) for x in v]


def _pose(model, data, legs, angles):
    data.qpos[:] = model.qpos0
    data.qvel[:] = 0.0
    for name, hip, knee in zip(legs, angles[::2], angles[1::2]):
        data.joint(name + "_hip").qpos[0] = math.radians(hip)
        data.joint(name + "_knee").qpos[0] = math.radians(knee)
    mujoco.mj_forward(model, data)


def _gap(model, data, legs):
    a, b = (name + "_foot" for name in legs)
    d = np.linalg.norm(data.geom(a).xpos - data.geom(b).xpos)
    return float(d - model.geom(a).size[0] - model.geom(b).size[0])


def _analytic_gap(g, legs, angles):
    feet = [fc.foot_positions(g["legs"][name], np.array([[hip, knee]], float))[0]
            for name, hip, knee in zip(legs, angles[::2], angles[1::2])]
    return float(np.linalg.norm(feet[0] - feet[1]) - 2 * g["foot_r"])


def _track(model, legs, target, frames):
    data = mujoco.MjData(model)
    out = []
    for i in range(frames):
        if i == 0:
            angles = [0.0] * 4
        elif i == frames - 1:
            angles = [float(a) for a in target]
        else:
            s = smoothstep(i / (frames - 1))
            angles = [float(s * a) for a in target]
        _pose(model, data, legs, angles)
        positions = {k: [_xyz(data.body(k + "_thigh").xpos),
                         _xyz(data.body(k + "_shin").xpos),
                         _xyz(data.geom(k + "_foot").xpos)] for k in LEGS}
        out.append({"angles_deg": angles,
                    "gap_mm": 1000.0 * _gap(model, data, legs),
                    "positions": positions})
    return out


def _variant(size, p, frames):
    xml, g = fc.dog_xml(p, size)
    model = mujoco.MjModel.from_xml_string(xml)
    results = [fc.sweep(g, p, side) for side in ("L", "R")]
    for r in results:
        fc.verify(model, r)
    result = min(results, key=lambda r: r.gap)
    legs, target = tuple(result.legs), tuple(float(a) for a in result.angles)
    track = _track(model, legs, target, frames)

    final = track[-1]
    if final["angles_deg"] != list(target) or any(a != 0.0 for a in track[0]["angles_deg"]):
        raise ValueError("Track endpoints are not exact")
    analytic = _analytic_gap(g, legs, target)
    for label, value in (("sweep", result.gap), ("analytic", analytic)):
        if not math.isclose(final["gap_mm"] / 1000.0, value, rel_tol=0.0, abs_tol=TOL_M):
            raise ValueError(f"Final MuJoCo gap {final['gap_mm']} mm disagrees with {label} {1000 * value} mm")

    return {"limits_deg": {"hip": [float(v) for v in p["hip_range_deg"]],
                           "knee": [float(v) for v in p["knee_range_deg"]]},
            "legs": list(legs),
            "angles_deg": list(target),
            "gap_mm": 1000.0 * float(result.gap),
            "lower_bound_mm": 1000.0 * float(result.lower_bound),
            "track": track}


def build(size="full", frames=121):
    if size not in ("full", "tabletop"):
        raise ValueError(f"unknown size {size!r}")
    if isinstance(frames, bool) or not isinstance(frames, int) or frames < 2:
        raise ValueError("frames must be an integer >= 2")
    original = fc.parameters(size)
    return {"archived": _variant(size, original, frames),
            "candidate": _variant(size, dict(original, hip_range_deg=list(fc.CANDIDATE)), frames)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", choices=("full", "tabletop"), default="full")
    parser.add_argument("--frames", type=int, default=121)
    args = parser.parse_args()
    json.dump(build(args.size, args.frames), sys.stdout, separators=(",", ":"))
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
