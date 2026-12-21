"""Full-size Enforcer proxy. Recompute its nominal joint-limit checks from measured dimensions."""

import numpy as np


class SagittalLeg:
    """Sagittal (y,z) reduction of one ai_biped_enforcer leg against its 6 collider checks.

    The two sides mirror each other. Each leg plane intersects the trunk and
    its own foot box laterally. For the foot vs trunk sample test we retain
    the best lateral depth among the three columns of points.
    Angles: hip + swings the thigh toward +y; knee + folds. Module angle = relative + stance.
    """
    S = 2.1 / 0.981                                   # mesh -> metres
    L, TOL = 2.1, 0.002                               # full size; pass tolerance = 0.002 L
    SH, SK = 7.8, 20.4                                # stance (module deg)
    PHI_S = SH - SK
    CROUCH, SWING = (25.0, 50.0), 20.0                # module deg (relative 17.2, 29.6)
    # exact ai_biped_enforcer.json "full" dimensions (metres)
    LT, LS = 0.39538226299694196, 0.5308868501529053
    RT, RS = 0.11773700305810399, 0.08134556574923547
    FOOT = (0.3981651376146789, 0.17553516819571868, 0.13914373088685017)
    PAIRS = ("thigh-trunk", "shin-trunk", "foot-trunk", "shin-thigh", "thigh-shin", "foot-thigh")

    def __init__(self):
        s = self.S
        # Raw lateral leg plane is mean(.09,.10,.12). Foot spans .082 to .164.
        self.foot_depth = (.15 - .082) * s
        self.H = np.array([.005, .505]) * s                      # hip (y,z)
        self.TC = np.array([0.0, 0.7]) * s                       # trunk box centre
        self.HT = np.array([0.09, 0.2]) * s                      # trunk half sizes
        self.HF = np.array([self.FOOT[0], self.FOOT[2]]) / 2     # foot half sizes (length y, height z)
        delta = np.array([.007, .0325]) * s - np.array([-.024, .08]) * s
        self.PL = self.rot(-self.PHI_S, delta)                   # ankle->foot centre in the shin frame
        self.CORN = np.array([[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]) * self.HF

    # ---- 2-D helpers
    @staticmethod
    def rot(a, v):
        a = np.radians(a); c, s = np.cos(a), np.sin(a)
        return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], -1)

    @staticmethod
    def down(a):
        a = np.radians(a)
        return np.stack([np.sin(a), -np.cos(a)], -1)

    @staticmethod
    def pt_seg(p, a, b):
        ab = b - a
        t = np.clip(((p - a) * ab).sum(-1) / np.maximum((ab * ab).sum(-1), 1e-30), 0, 1)
        return np.linalg.norm(p - a - t[..., None] * ab, axis=-1)

    @staticmethod
    def pt_box(p, h):
        return np.linalg.norm(p - np.clip(p, -h, h), axis=-1)

    @classmethod
    def seg_seg(cls, p1, q1, p2, q2):
        p1, q1, p2, q2 = np.broadcast_arrays(p1, q1, p2, q2)
        cr = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
        d1, d2 = q1 - p1, q2 - p2
        cross = (cr(d1, p2 - p1) * cr(d1, q2 - p1) < 0) & (cr(d2, p1 - p2) * cr(d2, q1 - p2) < 0)
        d = np.minimum.reduce([cls.pt_seg(p1, p2, q2), cls.pt_seg(q1, p2, q2),
                               cls.pt_seg(p2, p1, q1), cls.pt_seg(q2, p1, q1)])
        return np.where(cross, 0.0, d)

    @classmethod
    def seg_box(cls, P, Q, h):
        P, Q = np.broadcast_arrays(P, Q)
        # Closest features of a segment and a rectangle are either an
        # endpoint and the box, or the segment and a corner. Check crossing
        # the box first by clipping the parameter interval on both axes.
        delta = Q - P
        parallel = delta == 0
        safe = np.where(parallel, 1., delta)
        a, b = (-h - P) / safe, (h - P) / safe
        lo = np.where(parallel, 0., np.minimum(a, b)).max(axis=-1)
        hi = np.where(parallel, 1., np.maximum(a, b)).min(axis=-1)
        intersects = ((np.maximum(0., lo) <= np.minimum(1., hi)) &
                      ~np.any(parallel & (np.abs(P) > h), axis=-1))
        dist = np.minimum(cls.pt_box(P, h), cls.pt_box(Q, h))
        for signs in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            dist = np.minimum(dist, cls.pt_seg(h * signs, P, Q))
        return np.where(intersects, 0., dist)

    # ---- the 6 collider checks (penetration in metres, + = overlap); h (n,1), k (1,m) module deg
    def terms(self, h, k):
        h, k = np.asarray(h, float), np.asarray(k, float)
        phi = h - k
        dt, ds = self.down(h), self.down(phi)
        K = self.H + self.LT * dt
        A = K + self.LS * ds
        C = A + self.rot(phi, self.PL)
        tilt = phi - self.PHI_S
        rt, hs, TC, HT = self.RT, self.RT + self.RS, self.TC, self.HT
        t3 = None                                                # foot box (9 points) vs trunk box
        for c in self.CORN:
            d = C + self.rot(tilt, c) - TC
            v = np.where(np.all(np.abs(d) <= HT, -1), np.minimum(self.foot_depth, np.min(HT - np.abs(d), -1)), -self.pt_box(d, HT))
            t3 = v if t3 is None else np.maximum(t3, v)
        t = [rt - self.seg_box(self.H + 2 * rt * dt - TC, K - TC, HT),          # thigh beyond hip housing / trunk
             self.RS - self.seg_box(K - TC, A - TC, HT),                         # shin / trunk
             t3,                                                                  # foot / trunk
             hs - self.seg_seg(K + hs * ds, A, self.H, K),                       # shin beyond knee housing / thigh
             hs - self.seg_seg(self.H, K - hs * dt, K, A),                       # thigh beyond knee housing / shin
             rt - self.seg_box(self.rot(-tilt, self.H - C), self.rot(-tilt, K - C), self.HF)]  # foot / thigh
        return np.stack(np.broadcast_arrays(*t))                                 # (6, n, m)

    @staticmethod
    def grid5(lo, hi):
        g = np.arange(lo, hi + 1e-9, 5.0)
        return np.round(np.append(g, hi) if g[-1] < hi - 1e-9 else g, 6)

    def _mod_pose(self, h, k):                                   # module-angle pose -> (peak m, pair)
        T = self.terms(np.array([[h]], float), np.array([[k]], float))[:, 0, 0]
        return float(T.max()), self.PAIRS[int(T.argmax())]

    # ---- public API
    def pose(self, hip, knee):
        """Single pose RELATIVE to stance (deg) -> (max penetration mm, pair)."""
        p, pair = self._mod_pose(hip + self.SH, knee + self.SK)
        return p * 1000.0, pair

    def evaluate(self, hip, knee):
        """hip=(min,max), knee=(min,max) in degrees RELATIVE to stance; 5-deg grid incl. endpoints."""
        (h0, h1), (k0, k1) = hip, knee
        if not np.isfinite([h0, h1, k0, k1]).all() or h0 >= h1 or k0 >= k1:
            raise ValueError("Expected two increasing finite angle ranges")
        HG, KG = self.grid5(h0 + self.SH, h1 + self.SH), self.grid5(k0 + self.SK, k1 + self.SK)
        T = self.terms(HG[:, None], KG[None, :])
        p, i, j = np.unravel_index(T.argmax(), T.shape)
        peak = float(T.max())
        tol = self.TOL * self.L
        poses = {"crouch": self.CROUCH, "swing_plus": (self.SH + self.SWING, self.SK),
                 "swing_minus": (self.SH - self.SWING, self.SK)}
        pp = {n: self._mod_pose(*v)[0] for n, v in poses.items()}
        worst = max([peak] + list(pp.values()))
        has_crouch = HG[0] <= self.CROUCH[0] <= HG[-1] and KG[0] <= self.CROUCH[1] <= KG[-1]
        has_swing = HG[0] <= self.SH - self.SWING and HG[-1] >= self.SH + self.SWING and KG[0] <= self.SK <= KG[-1]
        reasons = [m for ok, m in ((has_crouch, "crouch not in box"), (has_swing, "swing not in box"),
                                   (pp["crouch"] <= tol, "crouch pose collides"),
                                   (max(pp["swing_plus"], pp["swing_minus"]) <= tol, "swing pose collides")) if not ok]
        return {"peak_mm": peak * 1000.0,
                "pose_deg": (float(HG[i] - self.SH), float(KG[j] - self.SK)),   # relative to stance
                "pair": self.PAIRS[p],
                "L1": {"verdict": "pass" if worst <= tol else "fail", "metric_x_L": worst / self.L},
                "L3": {"verdict": "pass" if not reasons else "fail", "reasons": reasons or ["none"]}}

    def derive(self):
        """Replay the pilot's hip search, knee extension and 2 degree trim.

        Model angles here include the pictured stance. Cache the union of
        all candidate sample grids and test subsets of that array.
        """
        fixed = (self.SK - 2., self.CROUCH[1] + 2.)
        hips = self.SH + np.arange(-85., 86., 5.)
        hips = hips[np.abs(hips) <= 90]
        lows = np.arange(fixed[0], -90.01, -1)
        highs = np.arange(fixed[1], 180.01, 1)
        knees = np.unique(np.concatenate(
            [self.grid5(k, fixed[1]) for k in lows] +
            [self.grid5(fixed[0], k) for k in highs]))
        free = self.terms(hips[:, None], knees[None, :]).max(axis=0) <= self.TOL * self.L

        def fits(left, right, a, b):
            sample = np.searchsorted(knees, self.grid5(a, b))
            return free[(hips >= left) & (hips <= right)][:, sample].all()

        candidates = [(l-r, abs((l+r)/2 - self.CROUCH[0]), l, r)
                      for l in hips if l <= self.SH-self.SWING
                      for r in hips if r >= max(self.SH+self.SWING, self.CROUCH[0])
                      if fits(l, r, *fixed)]
        if not candidates:
            raise ValueError("No feasible initial hip range")
        _, _, left, right = min(candidates)
        low, high = fixed
        for k in lows[1:]:
            if not fits(left, right, k, fixed[1]):
                break
            low = k
        for k in highs[1:]:
            if not fits(left, right, fixed[0], k):
                break
            high = k
        low += 2 if low < fixed[0] else 0
        high -= 2 if high > fixed[1] else 0
        hip = [round(float(x-self.SH), 6) for x in (left, right)]
        knee = [round(float(x-self.SK), 6) for x in (low, high)]
        check = self.evaluate(hip, knee)
        if any(check[test]["verdict"] != "pass" for test in ("L1", "L3")):
            raise ValueError("Combined limits failed the final grid check")
        return hip, knee


if __name__ == "__main__":
    leg = SagittalLeg()
    h, k = leg.derive()
    print("Hip and knee ranges relative to rest (degrees)", h, k)
    print(leg.evaluate(h, k))
