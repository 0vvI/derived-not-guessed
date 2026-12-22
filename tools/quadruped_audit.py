"""Do legs that each pass a collision check alone still collide as a pair?

Protocol: docs/QUADRUPED_PROTOCOL.md. Robots: MuJoCo Menagerie (not redistributed here).

    git clone https://github.com/google-deepmind/mujoco_menagerie scratch/menagerie
    git -C scratch/menagerie checkout c78175e250ba36b0c131b8886bdce64eb77bb22a
    python tools/quadruped_audit.py --menagerie scratch/menagerie
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import heapq
import itertools
import json
import math
from pathlib import Path

import mujoco
import numpy as np
from scipy.optimize import nnls
from scipy.spatial import ConvexHull, QhullError

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "docs" / "quadrupeds.json"
TOL = 1e-4       # metres; slack for the distance routine, far above its own tolerance
OVERLAP = 1e-3   # metres; a sampled pair counts as a collision beyond this depth
BUDGET = 300_000
FAR = 10.0       # metres; distance cap passed to MuJoCo


@dataclass(frozen=True)
class Robot:
    name: str
    model: str
    joints: str              # leg and joint name pattern
    legs: dict               # side -> (front, rear)
    names: tuple[str, str]   # hip pitch, knee
    stand: tuple[float, ...]  # numeric standing pose of the 12 leg joints, copied from the keyframe
    key: str | None = None   # file holding the standing keyframe, if not the model itself

    def pair(self, side):
        return [tuple(self.joints.format(leg=leg, joint=j) for j in self.names) for leg in self.legs[side]]


UNITREE = dict(joints="{leg}_{joint}_joint", names=("thigh", "calf"),
               legs={"left": ("FL", "RL"), "right": ("FR", "RR")}, stand=(0, 0.9, -1.8) * 4)
BARKOUR = dict(joints="{joint}_{leg}", names=("hip", "knee"),
               legs={"left": ("front_left", "hind_left"), "right": ("front_right", "hind_right")}, stand=(0, 0.5, 1.0) * 4)
ROBOTS = (
    Robot("Unitree A1", "unitree_a1/a1.xml", **UNITREE),
    Robot("Unitree Go1", "unitree_go1/go1.xml", **UNITREE),
    Robot("Unitree Go2", "unitree_go2/go2.xml", **UNITREE),
    Robot("Boston Dynamics Spot", "boston_dynamics_spot/spot.xml", joints="{leg}_{joint}", names=("hy", "kn"),
          legs={"left": ("fl", "hl"), "right": ("fr", "hr")}, stand=(0, 1.04, -1.8) * 4),
    Robot("Google Barkour v0", "google_barkour_v0/barkour_v0.xml", **BARKOUR),
    Robot("Google Barkour vB", "google_barkour_vb/barkour_vb.xml", **BARKOUR, key="google_barkour_vb/scene.xml"),
)


def points(model, g):
    """Points and a radius whose swept hull contains the geom, in the geom frame."""
    T = mujoco.mjtGeom
    kind, size = T(int(model.geom_type[g])), model.geom_size[g]
    if kind == T.mjGEOM_MESH:
        k = model.geom_dataid[g]
        a = model.mesh_vertadr[k]
        return model.mesh_vert[a:a + model.mesh_vertnum[k]].astype(float), 0.0
    if kind == T.mjGEOM_SPHERE:
        return np.zeros((1, 3)), size[0]
    if kind == T.mjGEOM_CAPSULE:
        return np.array([[0, 0, -size[1]], [0, 0, size[1]]]), size[0]
    if kind == T.mjGEOM_CYLINDER:
        size = np.array([size[0], size[0], size[1]])
    elif kind not in (T.mjGEOM_BOX, T.mjGEOM_ELLIPSOID):
        raise ValueError(f"Unsupported geom type {kind}")
    return np.array(list(itertools.product((-1, 1), repeat=3))) * size, 0.0


class Pair:
    """Two legs on one side: four joints, everything else held at the standing pose."""

    def __init__(self, model, stand, front, rear):
        self.model, self.data = model, mujoco.MjData(model)
        self.data.qpos[:] = stand
        self.joints = [model.joint(j).id for j in (*front, *rear)]
        self.adr = model.jnt_qposadr[self.joints]
        self.stand = np.asarray(stand, dtype=float)[self.adr]
        self.range = model.jnt_range[self.joints].copy()
        mujoco.mj_kinematics(model, self.data)
        self.solid = [g for g in range(model.ngeom) if model.geom_contype[g] or model.geom_conaffinity[g]]
        hips, knees = self.joints[::2], self.joints[1::2]
        self.moving = [[g for g in range(model.ngeom) if self._below(g, model.jnt_bodyid[h])] for h in hips]
        self.legs = [[g for g in leg if g in self.solid] for leg in self.moving]
        moving = set(self.legs[0]) | set(self.legs[1])
        fixed = [g for g in self.solid if g not in moving]
        excluded = {tuple(sorted((s >> 16, s & 0xFFFF))) for s in map(int, model.exclude_signature)}
        self.touching = []
        self.cross = self._pairs(self.legs[0], self.legs[1], excluded, keep_touching=True)
        # "Alone": one leg against the fixed shapes and the other leg at its standing pose.
        self.alone = [self._pairs(leg, fixed, excluded) + self.cross for leg in self.legs]
        self.joint_of = {g: (h, k) for leg, h, k in zip(self.moving, hips, knees) for g in leg}
        self.reach = {g: self._reach(g, *self.joint_of[g]) for leg in self.legs for g in leg}

    def _below(self, geom, body):
        b = self.model.geom_bodyid[geom]
        while b:
            if b == body:
                return True
            b = self.model.body_parentid[b]
        return False

    def _pairs(self, first, second, excluded, keep_touching=False):
        m, out = self.model, []
        for a, b in itertools.product(first, second):
            i, j = m.geom_bodyid[a], m.geom_bodyid[b]
            if i == j or m.body_parentid[i] == j or m.body_parentid[j] == i or tuple(sorted((i, j))) in excluded:
                continue
            if not (m.geom_contype[a] & m.geom_conaffinity[b] or m.geom_contype[b] & m.geom_conaffinity[a]):
                continue
            if not keep_touching and (gap := self.gap(a, b)) <= 0:
                self.touching.append((self.label(a), self.label(b), round(1000 * gap, 2)))
                continue
            out.append((a, b))
        return out

    def _reach(self, g, hip, knee):
        """Largest movement of any point of the geom per radian of hip and of knee."""
        d, m = self.data, self.model
        local, radius = points(m, g)
        world = d.geom_xpos[g] + local @ d.geom_xmat[g].reshape(3, 3).T

        def to_axis(p, joint):
            r = p - d.xanchor[joint]
            return np.linalg.norm(np.cross(r, d.xaxis[joint]), axis=-1)

        if not self._below(g, m.jnt_bodyid[knee]):
            return float(to_axis(world, hip).max() + radius), 0.0
        # The knee anchor is rigid with the thigh. Its distance to the hip axis plus the farthest
        # distance from that anchor bounds the hip lever arm at every knee angle.
        lever = to_axis(d.xanchor[knee], hip) + np.linalg.norm(world - d.xanchor[knee], axis=1).max() + radius
        return float(lever), float(to_axis(world, knee).max() + radius)

    def label(self, g):
        m = self.model
        return f"{m.body(m.geom_bodyid[g]).name}/{m.geom(g).name or g}"

    def gap(self, a, b):
        return mujoco.mj_geomDistance(self.model, self.data, a, b, FAR, None)

    def pose(self, q):
        self.data.qpos[self.adr] = q
        mujoco.mj_kinematics(self.model, self.data)

    def clearance(self, q, pairs=None):
        self.pose(q)
        return min(self.gap(a, b) for a, b in (self.cross if pairs is None else pairs))

    def box(self, s, hips_only=False):
        scale = np.array([s, 1.0 if hips_only else s] * 2)[:, None]
        return self.stand[:, None] + scale * (self.range - self.stand[:, None])

    def certify(self, box, pairs=None, margin=0.0, budget=BUDGET):
        """Verify that every pose in the box clears the margin, or find one that does not.

        Returns (verdict, pose, cells used). The verdict is verified, counterexample or undecided.
        """
        pairs = self.cross if pairs is None else pairs
        box = np.asarray(box, dtype=float)
        if not (np.all(np.isfinite(box)) and np.isfinite(margin)):
            raise ValueError("Box and margin must be finite")
        for g in {g for p in pairs for g in p if g in self.joint_of and g not in self.reach}:
            self.reach[g] = self._reach(g, *self.joint_of[g])      # caller named a shape the contact filter leaves out
        if any(sum(g in leg for g in p) > 1 for p in pairs for leg in self.moving):
            raise ValueError("Pairs within one leg are not supported")
        still = (0.0, 0.0)
        # Upper bound on relative movement of each shape pair, per radian of each joint. Both legs count.
        rate = np.array([[r for leg in self.moving for r in
                          (self.reach[a] if a in leg else self.reach[b] if b in leg else still)] for a, b in pairs])
        serial = itertools.count()

        def look(centre, half):
            self.pose(centre)
            gaps = np.array([self.gap(a, b) for a, b in pairs]) - margin
            if not np.all(np.isfinite(gaps)):
                raise ValueError("The distance routine returned a non-finite value")
            return gaps.min(), (gaps - rate @ half - TOL).min()

        centre, half = box.mean(1), np.ptp(box, axis=1) / 2
        gap, bound = look(centre, half)
        if gap <= 0:
            return "counterexample", centre, 1
        heap, used = [(bound, next(serial), centre, half)], 1
        while heap and heap[0][0] <= 0:
            if used + 2 > budget:
                return "undecided", None, used
            _, _, centre, half = heapq.heappop(heap)
            axis = int(np.argmax(rate.max(0) * half))
            half = half.copy()
            half[axis] /= 2
            for sign in (-1, 1):
                c = centre.copy()
                c[axis] += sign * half[axis]
                gap, bound = look(c, half)
                used += 1
                if gap <= 0:
                    return "counterexample", c, used
                if bound <= 0:
                    heapq.heappush(heap, (bound, next(serial), c, half))
        return "verified", None, used

    def verify_scale(self, s, coupled, hips_only=False):
        """Three-valued answer for a shrunken box, with legs checked alone or also together."""
        box, answers = self.box(s, hips_only), []
        for leg in (0, 1):
            solo = np.repeat(self.stand[:, None], 2, axis=1)
            solo[2 * leg:2 * leg + 2] = box[2 * leg:2 * leg + 2]
            answers.append(self.certify(solo, self.alone[leg]))
            if answers[-1][0] == "counterexample":
                return answers[-1]
        if coupled:
            answers.append(self.certify(box))
        order = ("counterexample", "undecided", "verified")
        return min(answers, key=lambda a: order.index(a[0]))

    def largest_scale(self, coupled, hips_only=False, width=0.01):
        """Bracket the largest verified s. An undecided box moves neither end; it stops the search."""
        verdict, _, _ = self.verify_scale(1.0, coupled, hips_only)
        if verdict == "verified":
            return [1.0, 1.0]
        low, high = None, 1.0 if verdict == "counterexample" else None
        for s in np.round(np.arange(0.9, -0.01, -0.1), 1):      # coarse scan down to the first verified box
            verdict, _, _ = self.verify_scale(max(s, 0.0), coupled, hips_only)
            if verdict == "verified":
                low = max(float(s), 0.0)
                break
            if verdict == "counterexample":
                high = float(s)
        if low is None or high is None:
            return [low, high]
        while high - low > width + 1e-9:
            mid = (low + high) / 2
            verdict, _, _ = self.verify_scale(mid, coupled, hips_only)
            if verdict == "undecided":
                break
            low, high = (mid, high) if verdict == "verified" else (low, mid)
        return [float(low), float(high)]

    def safe_alone(self, rng, count, s=1.0):
        """Uniform front and rear poses that each pass with the rest of the robot standing."""
        kept, share = [], []
        for leg in (0, 1):
            part, good, tried = slice(2 * leg, 2 * leg + 2), [], 0
            low, high = self.box(s)[part].T
            while len(good) < count:
                q = self.stand.copy()
                q[part] = rng.uniform(low, high)
                tried += 1
                if self.clearance(q, self.alone[leg]) > 0:
                    good.append(q[part])
                if tried > 200 * count:
                    raise RuntimeError("Too few poses pass alone")
            kept.append(np.array(good))
            share.append(count / tried)
        return kept, share


def wilson(k, n, z=1.959964):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [max(0.0, mid - half), min(1.0, mid + half)]


def convex_overlap(pair, a, b, sides=64):
    """Overlap depth without MuJoCo's collision code. Positive means the shapes intersect.

    Shapes are hull(points) + ball(radius). If the hulls are d apart, the overlap is radius_a + radius_b - d.
    If the hulls cross, the depth is the distance from the origin to the surface of their Minkowski difference.
    """
    m, d, sets, radii = pair.model, pair.data, [], []
    for g in (a, b):
        p, r = points(m, g)
        if m.geom_type[g] == mujoco.mjtGeom.mjGEOM_CYLINDER:   # inscribed prism, so an overlap found is real
            t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
            ring = m.geom_size[g][0] * np.column_stack((np.cos(t), np.sin(t)))
            p = np.vstack([np.column_stack((ring, np.full(sides, z))) for z in (-m.geom_size[g][1], m.geom_size[g][1])])
        elif m.geom_type[g] == mujoco.mjtGeom.mjGEOM_ELLIPSOID:
            raise ValueError("Ellipsoids are not supported by the independent check")
        sets.append(d.geom_xpos[g] + p @ d.geom_xmat[g].reshape(3, 3).T)
        radii.append(r)
    A, B = sets
    # Nearest points of two hulls: nonnegative least squares with heavily weighted sum-to-one rows.
    shift, weight = A.mean(0), 1e3
    M = np.vstack([np.hstack([(A - shift).T, -(B - shift).T]),
                   weight * np.r_[np.ones(len(A)), np.zeros(len(B))], weight * np.r_[np.zeros(len(A)), np.ones(len(B))]])
    x, _ = nnls(M, np.r_[0, 0, 0, weight, weight])
    u, v = x[:len(A)] / x[:len(A)].sum(), x[len(A):] / x[len(A):].sum()   # exact convex weights: a true upper bound on d
    apart = np.linalg.norm(u @ A - v @ B)
    if apart > 1e-6:
        return float(sum(radii) - apart)
    outside = float(sum(radii) - apart)      # still valid if the cores only nearly touch
    try:
        A, B = (p[ConvexHull(p).vertices] if len(p) > 8 else p for p in (A, B))
        difference = ConvexHull((A[:, None] - B[None]).reshape(-1, 3))
    except QhullError:       # flat difference, such as two crossing capsule axes
        return outside
    inside = -difference.equations[:, 3].max()
    return float(sum(radii) + inside) if inside > 0 else outside


def load(root, robot):
    model = mujoco.MjModel.from_xml_path(str(Path(root) / robot.model))
    source = mujoco.MjModel.from_xml_path(str(Path(root) / robot.key)) if robot.key else model
    stand = source.key_qpos[0].copy()
    if model.neq or not np.allclose(stand[7:19], robot.stand):
        raise ValueError(f"{robot.name}: constraints or standing pose differ from the protocol")
    for side in robot.legs:
        for j in sum(robot.pair(side), ()):
            joint = model.joint(j)
            low, high = joint.range
            if not (joint.limited[0] and high - low < 2 * math.pi and low < stand[joint.qposadr[0]] < high):
                raise ValueError(f"{robot.name}: {j} has no usable range")
    return model, stand


def sample(pair, seed, count, s=1.0):
    """Pairs of poses that pass alone, then checked together."""
    (front, rear), share = pair.safe_alone(np.random.default_rng(seed), count, s)
    q = np.hstack([front, rear])
    gaps = np.array([pair.clearance(x) for x in q])
    hits = int((gaps < -OVERLAP).sum())
    return {"pairs": count, "collide": hits, "share": hits / count, "wilson95": wilson(hits, count),
            "touch_or_overlap": int((gaps <= 0).sum()), "deepest_mm": round(-1000 * float(gaps.min()), 2),
            "pass_alone_share": [round(x, 4) for x in share]}, q[int(np.argmin(gaps))]


def audit(job):
    root, robot, side, count = job
    model, stand = load(root, robot)
    pair = Pair(model, stand, *robot.pair(side))
    full, worst = sample(pair, 0, count)
    half, _ = sample(pair, 0, count, 0.5)
    pair.pose(worst)
    a, b = min(pair.cross, key=lambda p: pair.gap(*p))
    row = {"robot": robot.name, "model": robot.model, "side": side, "joints": sum(robot.pair(side), ()),
           "stand_deg": np.degrees(pair.stand).round(2).tolist(), "range_deg": np.degrees(pair.range).round(2).tolist(),
           "cross_pairs": [[pair.label(a), pair.label(b)] for a, b in pair.cross],
           "skipped_touching_at_stand": pair.touching, "full_range": full, "half_range": half,
           "worst": {"pose_rad": worst.tolist(), "shapes": [pair.label(a), pair.label(b)],
                     "each_alone_mm": [round(1000 * pair.clearance(np.r_[worst[:2], pair.stand[2:]], pair.alone[0]), 2),
                                       round(1000 * pair.clearance(np.r_[pair.stand[:2], worst[2:]], pair.alone[1]), 2)]}}
    pair.pose(worst)
    row["worst"]["independent_overlap_mm"] = round(1000 * convex_overlap(pair, a, b), 2)
    swing = math.radians(20)
    for name, hips_only in (("shrink_all", False), ("shrink_hips", True)):
        out = {}
        for key, coupled in (("alone", False), ("paired", True)):
            low, high = pair.largest_scale(coupled, hips_only)
            out[key] = {"s": [low, high]}
            if low is not None:
                box = pair.box(low, hips_only)
                out[key].update(
                    hip_span_deg=[round(float(np.degrees(np.ptp(box[i]))), 1) for i in (0, 2)],
                    volume_share=round(low ** (2 if hips_only else 4), 6),
                    fits_20deg_swing=bool(all(box[i, 0] <= pair.stand[i] - swing and pair.stand[i] + swing <= box[i, 1]
                                              for i in (0, 2))))
                if coupled:
                    q = np.random.default_rng(1).uniform(*box.T, size=(count, 4))
                    every = [*pair.alone[0], *pair.alone[1]]      # fixed parts and the other leg
                    hits = int(sum(pair.clearance(x, every) <= 0 for x in q))
                    if hits:
                        raise AssertionError(f"{robot.name}: a verified box contains an overlap")
                    out[key]["overlaps_in_random_poses"] = hits
        row[name] = out
    return row


def report(rows):
    print(f"{'model':22s} side   collide together   deepest   largest verified range (alone -> paired)")
    for r in rows:
        f = r["full_range"]
        s = [r["shrink_all"][k]["s"][0] for k in ("alone", "paired")]
        print(f"{r['robot']:22s} {r['side']:5s}  {100 * f['share']:5.1f}% of pairs   {f['deepest_mm']:6.1f} mm   {math.floor(1000 * s[0]) / 1000:.3f} -> {math.floor(1000 * s[1]) / 1000:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--menagerie", type=Path, help="rerun on this checkout; default: print the stored results")
    parser.add_argument("--pairs", type=int, default=20_000)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--write", action="store_true", help="replace docs/quadrupeds.json")
    args = parser.parse_args()
    if not args.menagerie:
        return report(json.loads(RESULTS.read_text()))
    jobs = [(args.menagerie, r, side, args.pairs) for side in ("left", "right") for r in ROBOTS]
    with ProcessPoolExecutor(args.workers) as pool:
        rows = json.loads(json.dumps(list(pool.map(audit, jobs))))
    report(rows)
    if args.write:
        RESULTS.write_text(json.dumps(rows, indent=1) + "\n")
    elif args.pairs == 20_000 and rows != json.loads(RESULTS.read_text()):
        raise SystemExit("Results differ from docs/quadrupeds.json")


if __name__ == "__main__":
    main()
