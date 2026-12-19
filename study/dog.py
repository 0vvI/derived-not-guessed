"""Robot dog: hero-mesh parts, contact sweep (D1, derived limits), crouch pose (D2), standing test (D3).

Mesh units (normalised, length 0.981); angles in degrees. Hip +: foot toward the tail (rotation about +X).
Knee +: folding (rotation about -X at the knee). Joint housings are excluded from the contact test.
"""
import json
import math
import os

import numpy as np
from scipy import ndimage

from proxy_geom import GRAV, geometry

HERE = os.path.dirname(os.path.abspath(__file__))
G = json.load(open(os.path.join(HERE, "measure", "geom.json")))["robot_dog"]
H = 0.0010            # voxel size, mesh units
PEN = 0.002 * 0.981   # penetration threshold, 0.002 L in mesh units
PEN_READ = PEN + H    # deviation D-6: a sample on a solid's surface reads one voxel of depth (the rest pose reads
                      # exactly H), so a penetration deeper than PEN reads deeper than PEN + H
LEGS = ("FL", "FR", "RL", "RR")


def rot(P, centre, deg):
    """Rotate points about the +X axis through centre (y, z) by deg."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    y, z = P[:, 1] - centre[1], P[:, 2] - centre[2]
    Q = P.copy()
    Q[:, 1] = centre[1] + c * y - s * z
    Q[:, 2] = centre[2] + s * y + c * z
    return Q


def seg_dist(P, a, b):
    a, b = np.asarray(a)[1:], np.asarray(b)[1:]
    d = b - a
    t = np.clip(((P[:, 1:] - a) @ d) / (d @ d), 0, 1)
    return np.linalg.norm(P[:, 1:] - (a + t[:, None] * d), axis=1)


def segment(P=None):
    """Label every vertex (or the given points): 0 body, then (leg, part) codes 1..8 = FL thigh, FL shin, FR thigh, ..."""
    if P is None:
        P = np.load(os.path.join(HERE, "measure", "robot_dog_pts.npy")).astype(np.float64)
    lab = np.zeros(len(P), np.int8)
    rh, rk = G["hip_housing_r"], G["knee_housing_r"]
    for i, k in enumerate(LEGS):
        L = G["legs"][k]
        side = np.sign(L["hip"][0])
        band = (side * P[:, 0] > 0.165) & (np.abs(P[:, 1] - L["knee"][1]) < 0.22)
        dh = np.hypot(P[:, 1] - L["hip"][1], P[:, 2] - L["hip"][2])
        dt = seg_dist(P, L["hip"], L["knee"])
        ds = seg_dist(P, L["knee"], L["foot"])
        leg = band & (dh > rh) & (np.minimum(dt, ds) < 0.06) & (P[:, 2] < L["hip"][2])
        # D-6: in the leg band, below the body's underside, everything near the leg is leg (the body does not reach
        # down there); this keeps the outer rim of the knee cap on the thigh instead of in the static body
        leg = leg | (band & (dh > rh) & (P[:, 2] < G["body_underside_z"]) & (np.minimum(dt, ds) < 0.09))
        lab[leg & (dt <= ds)] = 1 + 2 * i
        lab[leg & (ds < dt)] = 2 + 2 * i
        # the knee cap behind the knee housing rides on the thigh
        dk = np.hypot(P[:, 1] - L["knee"][1], P[:, 2] - L["knee"][2])
        cap = band & (lab == 0) & (dk < 0.075) & (P[:, 2] > L["knee"][2])
        lab[cap] = 1 + 2 * i
    return P, lab


class Solid:
    """Filled voxel solid of a point set with an inside-distance field."""

    def __init__(self, P):
        self.lo = P.min(0) - 3 * H
        ij = np.floor((P - self.lo) / H).astype(int)
        shape = ij.max(0) + 4
        g = np.zeros(shape, bool)
        g[ij[:, 0], ij[:, 1], ij[:, 2]] = True
        g = ndimage.binary_closing(g, iterations=1)
        g = ndimage.binary_fill_holes(g)
        self.depth = ndimage.distance_transform_edt(g).astype(np.float32) * H
        self.shape = np.array(shape)

    def inside_depth(self, Q):
        ij = np.floor((Q - self.lo) / H).astype(int)
        ok = np.all((ij >= 0) & (ij < self.shape), axis=1)
        d = np.zeros(len(Q), np.float32)
        d[ok] = self.depth[ij[ok, 0], ij[ok, 1], ij[ok, 2]]
        return d


def build_parts(nsample=25000, seed=0):
    P, lab = segment()
    rng = np.random.default_rng(seed)
    parts = {"body": P[lab == 0]}
    for i, k in enumerate(LEGS):
        parts[k + "_thigh"] = P[lab == 1 + 2 * i]
        parts[k + "_shin"] = P[lab == 2 + 2 * i]
    samples = {n: (v[rng.choice(len(v), min(nsample, len(v)), replace=False)] if len(v) else v) for n, v in parts.items()}
    return P, lab, parts, samples


def leg_pose_points(samples, k, hip, knee):
    L = G["legs"][k]
    th = rot(samples[k + "_thigh"], L["hip"], hip)
    sh = rot(rot(samples[k + "_shin"], L["knee"], -knee), L["hip"], hip)
    knee_c = rot(np.array([L["knee"]]), L["hip"], hip)[0]
    return th, sh, knee_c


def contact_grid(k, solids, samples, hips, knees):
    """Free/blocked grid for one leg: shin-thigh (outside the knee housing), leg-body (outside the hip housing),
    leg - other legs at rest."""
    L = G["legs"][k]
    rh, rk = G["hip_housing_r"], G["knee_housing_r"]
    side = np.sign(L["hip"][0])
    others = [o for o in LEGS if o != k and np.sign(G["legs"][o]["hip"][0]) == side]
    # knee test is independent of the hip: shin in the thigh frame
    th0 = samples[k + "_thigh"]
    body = solids["body_L" if side < 0 else "body_R"]
    knee_free = np.ones(len(knees), bool)
    knee_depth = np.zeros(len(knees))
    sh_far = samples[k + "_shin"][np.hypot(samples[k + "_shin"][:, 1] - L["knee"][1], samples[k + "_shin"][:, 2] - L["knee"][2]) > rk]
    th_far_solid = solids[k + "_thigh_far"]
    sh_far_solid = solids[k + "_shin_far"]
    th_far = th0[np.hypot(th0[:, 1] - L["knee"][1], th0[:, 2] - L["knee"][2]) > rk]
    for j, kn in enumerate(knees):
        q = rot(sh_far, L["knee"], -kn)
        d1 = th_far_solid.inside_depth(q).max(initial=0)
        # and the thigh into the rotated shin: rotate the thigh the other way into the shin frame
        q2 = rot(th_far, L["knee"], kn)
        d2 = sh_far_solid.inside_depth(q2).max(initial=0)
        knee_depth[j] = max(d1, d2)
        knee_free[j] = knee_depth[j] <= PEN_READ
    # hip x knee test against the body and the same-side legs
    grid = np.zeros((len(hips), len(knees)), bool)
    depth = np.zeros((len(hips), len(knees)), np.float32)
    th_out = th0[np.hypot(th0[:, 1] - L["hip"][1], th0[:, 2] - L["hip"][2]) > rh]
    for a, hp in enumerate(hips):
        th = rot(th_out, L["hip"], hp)
        dth = body.inside_depth(th).max(initial=0)
        for o in others:
            dth = max(dth, solids[o + "_thigh"].inside_depth(th).max(initial=0), solids[o + "_shin"].inside_depth(th).max(initial=0))
        for j, kn in enumerate(knees):
            if not knee_free[j]:
                depth[a, j] = knee_depth[j]
                continue
            sh = rot(rot(samples[k + "_shin"], L["knee"], -kn), L["hip"], hp)
            d = max(dth, body.inside_depth(sh).max(initial=0))
            for o in others:
                d = max(d, solids[o + "_thigh"].inside_depth(sh).max(initial=0), solids[o + "_shin"].inside_depth(sh).max(initial=0))
            depth[a, j] = d
            grid[a, j] = d <= PEN_READ
    return grid, depth, knee_free, knee_depth


def largest_box(free, i0, j0):
    """Largest-area axis-aligned box of free cells containing (i0, j0). Returns (i1, i2, j1, j2) inclusive."""
    n, m = free.shape
    best, arg = -1, None
    for j1 in range(j0, -1, -1):
        if not free[i0, j1]:
            break
        for j2 in range(j0, m):
            if not free[i0, j2]:
                break
            col = free[:, j1:j2 + 1].all(1)
            i1 = i0
            while i1 - 1 >= 0 and col[i1 - 1]:
                i1 -= 1
            i2 = i0
            while i2 + 1 < n and col[i2 + 1]:
                i2 += 1
            area = (i2 - i1 + 1) * (j2 - j1 + 1)
            if area > best:
                best, arg = area, (i1, i2, j1, j2)
    return arg


def crouch_pose(k, frac=0.75):
    """Hip and knee angles (deg) that lower the hip axis to frac of its height with the foot pivot fixed."""
    L = G["legs"][k]
    hip, knee, foot = (np.array(L[j])[1:] for j in ("hip", "knee", "foot"))
    a, b = np.linalg.norm(knee - hip), np.linalg.norm(foot - knee)
    hip2 = np.array([hip[0], hip[1] * frac])
    dvec = foot - hip2
    dd = np.linalg.norm(dvec)
    # knee on the same side of the hip-foot line as in the rest pose
    ang = math.acos(np.clip((a * a + dd * dd - b * b) / (2 * a * dd), -1, 1))
    base = math.atan2(dvec[1], dvec[0])
    cross = lambda u, v: u[0] * v[1] - u[1] * v[0]
    rest_side = np.sign(cross(foot - hip, knee - hip))
    cands = [hip2 + a * np.array([math.cos(base + s * ang), math.sin(base + s * ang)]) for s in (1, -1)]
    knee2 = [c for c in cands if np.sign(cross(foot - hip2, c - hip2)) == rest_side][0]
    th0 = math.atan2(*(knee - hip)[::-1]); th1 = math.atan2(*(knee2 - hip2)[::-1])
    hip_deg = math.degrees(th1 - th0)
    inter = lambda h, kk, f: math.degrees(math.acos(np.clip(np.dot(h - kk, f - kk) / (np.linalg.norm(h - kk) * np.linalg.norm(f - kk)), -1, 1)))
    knee_deg = inter(hip, knee, foot) - inter(hip2, knee2, foot)      # folding = interior angle shrinks
    return hip_deg, knee_deg


def solids_for(parts):
    B = parts["body"]
    S = {"body_L": Solid(B[B[:, 0] < -0.10]), "body_R": Solid(B[B[:, 0] > 0.10])}
    for k in LEGS:
        L = G["legs"][k]
        for part in ("thigh", "shin"):
            S[f"{k}_{part}"] = Solid(parts[f"{k}_{part}"])
            far = parts[f"{k}_{part}"]
            far = far[np.hypot(far[:, 1] - L["knee"][1], far[:, 2] - L["knee"][2]) > G["knee_housing_r"]]
            S[f"{k}_{part}_far"] = Solid(far)
    return S


# ------------------------------------------------------------------------------------------ MuJoCo D3
def dog_xml(p, size, dt_scale=1.0):
    g = geometry("robot_dog", size)
    L, s = g["L"], g["s"]
    dt = 2e-4 * math.sqrt(L) * dt_scale
    tc = 0.008 * math.sqrt(L)
    mb, mt, msh = p["body_mass_kg"], p["thigh_mass_kg"], p["shin_mass_kg"]
    hx, hy, hz = g["body_half"]
    cx, cy, cz = g["body_centre"]
    I = [mb * ((2 * hy) ** 2 + (2 * hz) ** 2) / 12, mb * ((2 * hx) ** 2 + (2 * hz) ** 2) / 12, mb * ((2 * hx) ** 2 + (2 * hy) ** 2) / 12]
    hr, kr = [math.radians(v) for v in p["hip_range_deg"]], [math.radians(v) for v in p["knee_range_deg"]]
    legs, acts = [], []
    for k in LEGS:
        lg = g["legs"][k]
        hip, knee, foot = (np.array(lg[j]) for j in ("hip", "knee", "foot"))
        kr_rel, fr_rel = knee - hip, foot - knee
        legs.append(f'''
      <body name="{k}_thigh" pos="{hip[0]} {hip[1]} {hip[2]}">
        <joint name="{k}_hip" type="hinge" axis="1 0 0" limited="true" range="{hr[0]} {hr[1]}"/>
        <geom type="capsule" fromto="0 0 0 {kr_rel[0]} {kr_rel[1]} {kr_rel[2]}" size="{0.018 * s}" mass="{mt}" contype="0" conaffinity="0" rgba=".8 .8 .8 1"/>
        <body name="{k}_shin" pos="{kr_rel[0]} {kr_rel[1]} {kr_rel[2]}">
          <joint name="{k}_knee" type="hinge" axis="-1 0 0" limited="true" range="{kr[0]} {kr[1]}"/>
          <geom type="capsule" fromto="0 0 0 {fr_rel[0]} {fr_rel[1]} {fr_rel[2]}" size="{0.014 * s}" mass="{0.7 * msh}" contype="0" conaffinity="0" rgba=".7 .7 .7 1"/>
          <geom name="{k}_foot" type="sphere" pos="{fr_rel[0]} {fr_rel[1]} {fr_rel[2]}" size="{g['foot_r']}" mass="{0.3 * msh}" rgba=".1 .1 .1 1"/>
        </body>
      </body>''')
        for j, kp, kd in (("hip", p["hip_kp_Nm_per_rad"], p["hip_kd_Nm_s_per_rad"]), ("knee", p["knee_kp_Nm_per_rad"], p["knee_kd_Nm_s_per_rad"])):
            acts.append(f'<general joint="{k}_{j}" gaintype="fixed" biastype="affine" gainprm="{kp}" biasprm="0 {-kp} {-kd}"/>')
    xml = f'''<mujoco model="dog">
  <compiler angle="radian"/>
  <option timestep="{dt}" integrator="implicitfast" cone="elliptic" impratio="10"/>
  <default><geom solref="{tc} 1" solimp="0.95 0.99 0.001" friction="1.0 0.005 0.0001"/><joint solreflimit="{tc} 1" solimplimit="0.95 0.99 0.001" armature="0"/></default>
  <worldbody>
    <geom name="ground" type="plane" size="{20 * L} {20 * L} 1" rgba=".6 .6 .55 1"/>
    <body name="torso" pos="0 0 0">
      <freejoint name="root"/>
      <geom name="torso" type="box" size="{hx} {hy} {hz}" pos="{cx} {cy} {cz}" mass="{mb}" rgba=".9 .9 .9 1"/>
      {''.join(legs)}
    </body>
  </worldbody>
  <actuator>{''.join(acts)}</actuator>
</mujoco>'''
    return xml, g


def run_dog(p, size, dt_scale=1.0, record=None):
    """D3 standing test (D1 and D2 are geometric and dt-independent; they are scored in dog_geometric)."""
    import mujoco
    xml, g = dog_xml(p, size, dt_scale)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    tau = g["tau"]
    jadr = [model.joint(f"{k}_{j}").qposadr[0] for k in LEGS for j in ("hip", "knee")]
    torso_g = model.geom("torso").id
    worst, touched = 0.0, False
    while data.time < 4 * tau:
        data.ctrl[:] = 0.0
        mujoco.mj_step(model, data)
        if record is not None and int(round(data.time / model.opt.timestep)) % record["every"] == 0:
            record["frames"].append((data.time, data.qpos.copy()))
        for c in data.contact[:data.ncon]:
            if torso_g in (c.geom1, c.geom2):
                touched = True
        if data.time > tau:
            worst = max(worst, max(abs(math.degrees(data.qpos[a])) for a in jadr))
    d1, d2 = dog_geometric(p)
    res = {"D1_limits": d1, "D2_function": d2,
           "D3_stand": {"pass": bool(worst <= 3.0 and not touched), "max_joint_dev_deg": worst, "torso_touched_ground": touched}}
    res["functional"] = bool(d1["pass"] and d2["pass"] and res["D3_stand"]["pass"])
    return res


def derived_gains(size, masses):
    """kp = static joint torque at stand / 1 degree; kd = 2 * 0.7 * sqrt(kp * I_eff)."""
    import mujoco
    stiff = dict(masses, hip_range_deg=[-179, 179], knee_range_deg=[-179, 179],
                 hip_kp_Nm_per_rad=1e6, hip_kd_Nm_s_per_rad=1e3, knee_kp_Nm_per_rad=1e6, knee_kd_Nm_s_per_rad=1e3)
    xml, g = dog_xml(stiff, size)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    while data.time < 3 * g["tau"]:
        mujoco.mj_step(model, data)
    tq = np.abs(data.actuator_force.copy()).reshape(4, 2)
    M = np.zeros((model.nv, model.nv))
    mujoco.mj_fullM(model, data, M)
    out = {}
    for col, j in ((0, "hip"), (1, "knee")):
        kp = float(tq[:, col].max() / math.radians(1.0))
        Ieff = []
        for li, k in enumerate(LEGS):
            lg = g["legs"][k]
            pivot = np.array(lg["hip"] if j == "hip" else lg["knee"])
            dofadr = model.joint(f"{k}_{j}").dofadr[0]
            r = np.linalg.norm(np.array(lg["foot"]) - pivot)
            Ieff.append(M[dofadr, dofadr] + masses["body_mass_kg"] / 4 * r * r)
        out[f"{j}_kp_Nm_per_rad"] = kp
        out[f"{j}_kd_Nm_s_per_rad"] = float(2 * 0.7 * math.sqrt(kp * max(Ieff)))
        out[f"_{j}_static_torque_Nm"] = float(tq[:, col].max())
    return out


_GRID = None


def dog_geometric(p):
    """D1 and D2 from the contact grid of the hero mesh (results/dog_contact.npz), independent of the time step."""
    global _GRID
    if _GRID is None:
        _GRID = dict(np.load(os.path.join(HERE, "results", "dog_contact.npz")))
    hips, knees = _GRID["hips"], _GRID["knees"]
    h0, h1 = p["hip_range_deg"]
    k0, k1 = p["knee_range_deg"]
    hm = (hips >= math.floor(h0)) & (hips <= math.ceil(h1))
    km = (knees >= math.floor(k0)) & (knees <= math.ceil(k1))
    outside = bool(h0 < hips[0] or h1 > hips[-1] or k0 < knees[0] or k1 > knees[-1])
    bad = {}
    worst = 0.0
    for k in LEGS:
        sub = _GRID[k + "_grid"][np.ix_(hm, km)]
        dep = _GRID[k + "_depth"][np.ix_(hm, km)]
        bad[k] = int((~sub).sum())
        worst = max(worst, float(dep.max()))
    d1 = {"pass": bool(sum(bad.values()) == 0 and not outside), "blocked_cells": bad,
          "max_depth_over_L": worst / 0.981, "outside_swept_grid": outside}
    need = [crouch_pose(k) for k in ("FL", "RL")]
    has_swing = h0 <= -20 and h1 >= 20 and k0 <= 0 <= k1
    has_crouch = all(h0 <= hc <= h1 and k0 <= kc <= k1 for hc, kc in need)
    d2 = {"pass": bool(has_swing and has_crouch), "swing": bool(has_swing), "crouch": bool(has_crouch),
          "crouch_needed_deg": [[round(a, 1), round(b, 1)] for a, b in need]}
    return d1, d2
