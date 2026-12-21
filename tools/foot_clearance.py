"""Check pairs of moving foot spheres using the archived dog model.

The two-link calculation is independent of MuJoCo. Verify the worst sampled
pose in MuJoCo, then bound the error between samples using the link lengths.
This is a post-hoc check, separate from the frozen single-leg mesh test.
"""
import argparse
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from xml.etree import ElementTree

import mujoco
import numpy as np
from scipy.spatial import cKDTree

STUDY = Path(__file__).resolve().parents[1] / "study"
sys.path.insert(0, str(STUDY))
from dog import dog_geometric, dog_xml  # noqa: E402

CANDIDATE = [-28, 27]  # from the exploratory paired-leg mesh sweep
STEP_DEG = 0.5


@dataclass(frozen=True)
class Clearance:
    legs: tuple[str, str]
    angles: tuple[float, float, float, float]
    gap: float           # metres, negative for overlap
    lower_bound: float   # metres, covering all angles between samples


def axis(limits):
    low, high = limits
    return np.linspace(low, high, math.ceil((high - low) / STEP_DEG) + 1)


def foot_positions(leg, angles):
    """Hip rotates about +X, knee about local -X. Work in the YZ plane."""
    hip, knee, foot = (np.asarray(leg[k]) for k in ("hip", "knee", "foot"))
    h, k = np.radians(angles.T)
    a, b = knee - hip, foot - knee
    yz = (complex(*hip[1:]) + np.exp(1j * h) * complex(*a[1:])
          + np.exp(1j * (h - k)) * complex(*b[1:]))
    return np.column_stack((np.full(len(h), foot[0]), yz.real, yz.imag))


def sweep(g, p, side):
    """Nearest neighbours replace a four-dimensional Cartesian product."""
    names = ("F" + side, "R" + side)
    legs = [g["legs"][name] for name in names]
    h, k = axis(p["hip_range_deg"]), axis(p["knee_range_deg"])
    angles = np.stack(np.meshgrid(h, k, indexing="ij"), axis=-1).reshape(-1, 2)
    front, rear = (foot_positions(leg, angles) for leg in legs)
    distances, indices = cKDTree(rear).query(front)
    i = int(np.argmin(distances))
    pose = tuple(map(float, (*angles[i], *angles[indices[i]])))
    gap = float(distances[i] - 2 * g["foot_r"])
    # Rounding each angle to its nearest sample changes that angle by at
    # most half a step. Bound each centre's displacement by the sum of
    # arc lengths, then apply the triangle inequality to the two centres.
    error = sum(leg["thigh"] + 2 * leg["shin"] for leg in legs) * math.radians(STEP_DEG / 2)
    return Clearance(names, pose, gap, gap - error)


def verify(model, result):
    """Cross-check the analytic witness against MuJoCo's named sphere geoms."""
    data = mujoco.MjData(model)
    for name, hip, knee in zip(result.legs, result.angles[::2], result.angles[1::2]):
        data.joint(name + "_hip").qpos[0] = math.radians(hip)
        data.joint(name + "_knee").qpos[0] = math.radians(knee)
    mujoco.mj_forward(model, data)
    a, b = (name + "_foot" for name in result.legs)
    distance = np.linalg.norm(data.geom(a).xpos - data.geom(b).xpos)
    gap = distance - model.geom(a).size[0] - model.geom(b).size[0]
    if not math.isclose(gap, result.gap, abs_tol=1e-10):
        raise ValueError(f"Foot clearance disagrees with MuJoCo: {gap} vs {result.gap}")
    return data.qpos.copy()


def parameters(size):
    return json.loads((STUDY / "results/derived_all_v2.json").read_text())["robot_dog__" + size]


def analyse(size, p):
    xml, g = dog_xml(p, size)
    model = mujoco.MjModel.from_xml_string(xml)
    results = [sweep(g, p, side) for side in ("L", "R")]
    poses = [verify(model, r) for r in results]
    worst = min(range(len(results)), key=lambda i: results[i].gap)
    return results[worst], poses[worst], xml


def export_pose(path, xml, pose):
    """Add the sampled pose as a named MJCF keyframe without changing the model."""
    root = ElementTree.fromstring(xml)
    keyframe = ElementTree.SubElement(root, "keyframe")
    ElementTree.SubElement(keyframe, "key", name="closest_sample", qpos=" ".join(map(str, pose)))
    doc = ElementTree.tostring(root, encoding="unicode")
    mujoco.MjModel.from_xml_string(doc)
    with path.open("x") as stream:
        stream.write(doc)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", choices=("full", "tabletop"), default="full")
    parser.add_argument("--mjcf", type=Path, help="write the original with the closest_sample keyframe")
    args = parser.parse_args()
    original = parameters(args.size)
    for label, p in (("Archived", original), ("Candidate", dict(original, hip_range_deg=CANDIDATE))):
        d1, d2 = dog_geometric(p)
        result, pose, xml = analyse(args.size, p)
        print(f"{label} hips {p['hip_range_deg']} deg, knees {p['knee_range_deg']} deg")
        print(f"  Single-leg grid passes: {d1['pass']}. Required poses fit: {d2['pass']}.")
        print(f"  Closest sampled pair {result.legs}, hip/knee in degrees {result.angles}")
        print(f"  Signed gap {1000*result.gap:+.2f} mm (verified in MuJoCo).")
        if result.gap < 0:
            print("  Overlap inside the declared joint limits.")
        elif result.lower_bound > 0:
            safe_mm = math.floor(100_000 * result.lower_bound) / 100
            print(f"  Continuous clearance at least {safe_mm:.2f} mm.")
        else:
            print("  Inconclusive between samples.")
        if label == "Archived" and args.mjcf:
            export_pose(args.mjcf, xml, pose)
    print("Scope: same-side foot spheres only. No claim about other links or mesh clearance.")


if __name__ == "__main__":
    main()
