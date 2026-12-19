"""Deviation D-6: filled part solids for the dog contact test (D1 and the derived limits).

The first solids (dog.Solid) were voxelised from the mesh vertices only. At 1 mm the vertex shell has gaps, so
fill_holes never filled anything: every part was a 1-2 voxel shell (deepest reading 0.0014-0.0024), and the test
measured surface proximity, not penetration. Here:
  1. sample every triangle of the hero mesh at <= H/2 spacing and mark the shell voxels;
  2. close and fill the whole dog (the fused hero is one shell);
  3. label each filled voxel by its nearest labelled vertex (dog.segment), inside the two leg slabs;
  4. per leg: static solid = body + other legs of that side, at rest; inside depth by EDT (distance to the nearest
     voxel outside that solid). Thigh and shin solids (outside the knee housing) for the knee test.
A moved surface sample penetrates if its depth reading exceeds PEN_READ = 0.002 L + H (D-6: a surface sample reads
up to one voxel).
"""
import os
import time

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from dog import G, H, LEGS, segment

HERE = os.path.dirname(os.path.abspath(__file__))
GLB = os.environ.get("HERO_DOG_GLB", "")   # the hero dog GLB is not shipped: set HERO_DOG_GLB to its path
SLAB = (0.150, 0.265)     # |x| range of the leg slabs (legs live at |x| > 0.165), padded 15 mm inward


def mesh_blender():
    if not GLB:
        raise SystemExit("set HERO_DOG_GLB to the hero dog GLB (not shipped with this repository)")
    import trimesh
    m = trimesh.load(GLB, force="mesh", process=False)
    V = np.asarray(m.vertices, np.float64)
    return np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1), np.asarray(m.faces)


def shell_grid(V, F, lo, shape, spacing):
    g = np.zeros(shape, bool)
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    emax = np.max(np.stack([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - A, axis=1),
                            np.linalg.norm(C - B, axis=1)]), axis=0)
    n_all = np.maximum(1, np.ceil(emax / spacing).astype(int))
    for n in np.unique(n_all):
        idx = np.where(n_all == n)[0]
        ij = np.array([(i, j) for i in range(n + 1) for j in range(n + 1 - i)], np.float64) / n
        for c0 in range(0, len(idx), 200000):
            s = idx[c0:c0 + 200000]
            a, b, c = A[s], B[s], C[s]
            P = a[:, None, :] + ij[None, :, 0:1] * (b - a)[:, None, :] + ij[None, :, 1:2] * (c - a)[:, None, :]
            q = np.floor((P.reshape(-1, 3) - lo) / H).astype(np.int32)
            g[q[:, 0], q[:, 1], q[:, 2]] = True
    return g


class Field:
    """Inside-depth field of a boolean solid on a sub-grid."""

    def __init__(self, mask, lo):
        self.lo = lo
        self.shape = np.array(mask.shape)
        self.depth = ndimage.distance_transform_edt(mask).astype(np.float32) * H

    def inside_depth(self, Q):
        ij = np.floor((Q - self.lo) / H).astype(int)
        ok = np.all((ij >= 0) & (ij < self.shape), axis=1)
        d = np.zeros(len(Q), np.float32)
        d[ok] = self.depth[ij[ok, 0], ij[ok, 1], ij[ok, 2]]
        return d


def build(verbose=True):
    t0 = time.time()
    V, F = mesh_blender()
    lo = V.min(0) - 4 * H
    shape = (np.floor((V.max(0) - lo) / H).astype(int) + 5)
    g = shell_grid(V, F, lo, tuple(shape), 0.5 * H)
    nshell = int(g.sum())
    g = ndimage.binary_closing(g, structure=ndimage.generate_binary_structure(3, 1), iterations=2)
    g = ndimage.binary_fill_holes(g)
    if verbose:
        print(f"shell {nshell} voxels, filled {int(g.sum())} ({time.time() - t0:.0f} s)", flush=True)
    # labels of the vertices (dog.segment rules), nearest-vertex labels for filled voxels in the leg slabs
    P = np.load(os.path.join(HERE, "measure", "robot_dog_pts.npy")).astype(np.float64)
    _, lab = segment(P)
    tree = cKDTree(P)
    fields, info = {}, {"nshell": nshell, "nfilled": int(g.sum())}
    for side, sgn in (("L", -1), ("R", 1)):
        x0, x1 = (sgn * SLAB[1], sgn * SLAB[0]) if sgn < 0 else (SLAB[0], SLAB[1])
        i0, i1 = max(0, int(np.floor((x0 - lo[0]) / H))), min(g.shape[0], int(np.ceil((x1 - lo[0]) / H)))
        sub = g[i0:i1]
        sub_lo = lo + np.array([i0 * H, 0, 0])
        ijk = np.argwhere(sub)
        centres = sub_lo + (ijk + 0.5) * H
        _, nn = tree.query(centres, workers=-1)
        vlab = lab[nn]
        lab_grid = np.full(sub.shape, -1, np.int8)
        lab_grid[ijk[:, 0], ijk[:, 1], ijk[:, 2]] = vlab
        for i, k in enumerate(LEGS):
            if (G["legs"][k]["hip"][0] < 0) != (sgn < 0):
                continue
            mine = (lab_grid == 1 + 2 * i) | (lab_grid == 2 + 2 * i)
            static = sub & ~mine
            fields[k + "_static"] = Field(static, sub_lo)
            # knee test solids: thigh and shin outside the knee housing, on a box around the knee
            L = G["legs"][k]
            kn = np.array(L["knee"])
            bi = np.floor((kn - 0.20 - sub_lo) / H).astype(int).clip(0)
            bj = np.minimum(np.ceil((kn + 0.20 - sub_lo) / H).astype(int), np.array(sub.shape))
            box = (slice(bi[0], bj[0]), slice(bi[1], bj[1]), slice(bi[2], bj[2]))
            blo = sub_lo + bi * H
            cc = blo + (np.argwhere(np.ones(tuple(bj - bi), bool)) + 0.5) * H
            far = (np.hypot(cc[:, 1] - kn[1], cc[:, 2] - kn[2]) > G["knee_housing_r"]).reshape(tuple(bj - bi))
            fields[k + "_thigh_far"] = Field((lab_grid[box] == 1 + 2 * i) & far, blo)
            fields[k + "_shin_far"] = Field((lab_grid[box] == 2 + 2 * i) & far, blo)
            info[k] = {"static_voxels": int(static.sum()), "leg_voxels": int(mine.sum()),
                       "static_max_depth": float(fields[k + "_static"].depth.max())}
            if verbose:
                print(k, info[k], f"({time.time() - t0:.0f} s)", flush=True)
        del lab_grid, sub
    return fields, info


def contact_grid(k, fields, samples, hips, knees, pen_read):
    """Same test as dog.contact_grid, on the filled solids: knee test (shin vs thigh outside the knee housing), then
    hip x knee: the leg outside the hip housing against the body and the other same-side legs at rest."""
    from dog import rot
    L = G["legs"][k]
    rh, rk = G["hip_housing_r"], G["knee_housing_r"]
    th0, sh0 = samples[k + "_thigh"], samples[k + "_shin"]
    far = lambda P: P[np.hypot(P[:, 1] - L["knee"][1], P[:, 2] - L["knee"][2]) > rk]
    sh_far, th_far = far(sh0), far(th0)
    knee_depth = np.zeros(len(knees))
    for j, kn in enumerate(knees):
        d1 = fields[k + "_thigh_far"].inside_depth(rot(sh_far, L["knee"], -kn)).max(initial=0)
        d2 = fields[k + "_shin_far"].inside_depth(rot(th_far, L["knee"], kn)).max(initial=0)
        knee_depth[j] = max(d1, d2)
    knee_free = knee_depth <= pen_read
    out = lambda P: P[np.hypot(P[:, 1] - L["hip"][1], P[:, 2] - L["hip"][2]) > rh]
    th_out, sh_out = out(th0), out(sh0)
    st = fields[k + "_static"]
    grid = np.zeros((len(hips), len(knees)), bool)
    depth = np.zeros((len(hips), len(knees)), np.float32)
    for a, hp in enumerate(hips):
        dth = st.inside_depth(rot(th_out, L["hip"], hp)).max(initial=0)
        for j, kn in enumerate(knees):
            if not knee_free[j]:
                depth[a, j] = knee_depth[j]
                continue
            d = max(dth, st.inside_depth(rot(rot(sh_out, L["knee"], -kn), L["hip"], hp)).max(initial=0))
            depth[a, j] = d
            grid[a, j] = d <= pen_read
    return grid, depth, knee_free, knee_depth
