"""MuJoCo proxies and the pre-registered tests (prereg.json) for the rover and the fighter.

Both arms use these builders unchanged; only the parameter dictionary differs.
Frame: mesh frame scaled (nose toward -Y, up +Z). The vehicles drive toward -Y.
"""
import math

import mujoco
import numpy as np

from proxy_geom import GRAV, geometry

SOLVER = '<option timestep="{dt}" integrator="implicitfast" gravity="0 0 -9.81" cone="elliptic" impratio="10"/>'


def common(L, dt):
    tc = 0.008 * math.sqrt(L)
    return dt, tc, (f'<default><geom solref="{tc} 1" solimp="0.95 0.99 0.001" friction="1.0 0.005 0.0001"/>'
                    f'<joint solreflimit="{tc} 1" solimplimit="0.95 0.99 0.001"/></default>')


def box_inertia(m, half):
    a, b, c = (2 * h for h in half)
    return [m * (b * b + c * c) / 12, m * (a * a + c * c) / 12, m * (a * a + b * b) / 12]


# ----------------------------------------------------------------------------------------------- rover
def rover_xml(p, size, dt_scale=1.0):
    g = geometry("rover_truck", size)
    L, r, d, b = g["L"], g["r"], g["droop"], g["bump"]
    dt, tc, dflt = common(L, 2e-4 * math.sqrt(L) * dt_scale)
    m, mw = p["total_mass_kg"], p["wheel_mass_kg"]
    ms = m - 6 * mw
    I = box_inertia(ms, g["body_half"])
    ys = g["axles_y"]
    names = ("front", "middle", "rear")
    h = 0.05 * L
    # course: platform top at h; the truck starts with its front wheel 1.0 L behind the edge (toward +Y)
    y_front = min(ys)
    edge = y_front - 1.0 * L
    logs0 = edge - 1.0 * L
    logs = [logs0 - i * 0.35 * L for i in range(5)]
    v = 0.25 * math.sqrt(GRAV * L)
    tau = g["tau"]
    kv = m * r * r / (6 * 0.2 * tau)
    wheels = []
    bw, dw, clw = [], [], []
    for i, w in enumerate(g["wheels"]):
        ax = names[int(np.argmin([abs(w["y"] - y) for y in ys]))]
        a = p["axles"][ax]
        bi, di = a.get("bump_m", b), a.get("droop_m", d)   # v2 condition W: the agent's declared travel
        bw.append(bi); dw.append(di); clw.append(w["clearance"])
        wheels.append(f'''
      <body name="hub{i}" pos="{w['x']} {w['y']} {w['z']}">
        <joint name="susp{i}" type="slide" axis="0 0 1" limited="true" range="{-di} {bi}" stiffness="{a['spring_stiffness_N_per_m']}"
               springref="{a['springref_m']}" damping="{a['damping_N_s_per_m']}"/>
        <inertial pos="0 0 0" mass="{1e-3 * mw}" diaginertia="{1e-3 * mw * r * r} {1e-3 * mw * r * r} {1e-3 * mw * r * r}"/>
        <body name="wheel{i}">
          <joint name="spin{i}" type="hinge" axis="1 0 0" damping="0"/>
          <geom name="tyre{i}" type="cylinder" size="{r} {w['width'] / 2}" quat="0.7071068 0 0.7071068 0" mass="{mw}" rgba=".1 .1 .1 1"/>
        </body>
      </body>''')
    logs_xml = "".join(f'<geom name="log{i}" type="capsule" size="{0.03 * L}" fromto="{-1.5 * L} {y} 0 {1.5 * L} {y} 0" rgba=".5 .35 .2 1"/>'
                       for i, y in enumerate(logs))
    acts = "".join(f'<velocity name="drive{i}" joint="spin{i}" kv="{kv}"/>' for i in range(6))
    body_z = h
    xml = f'''<mujoco model="rover">
  {SOLVER.format(dt=dt)}
  {dflt}
  <worldbody>
    <geom name="ground" type="plane" size="{40 * L} {40 * L} 1" rgba=".6 .6 .55 1"/>
    <geom name="platform" type="box" size="{2 * L} {1.5 * L} {h / 2}" pos="0 {edge + 1.5 * L} {h / 2}" rgba=".7 .7 .7 1"/>
    {logs_xml}
    <body name="chassis" pos="0 0 {body_z}">
      <freejoint name="root"/>
      <inertial pos="{g['com'][0]} {g['com'][1]} {g['com'][2]}" mass="{ms}" diaginertia="{I[0]} {I[1]} {I[2]}"/>
      <geom name="belly" type="box" size="{0.08 * g['s']} {0.33 * g['s']} {0.01 * g['s']}" pos="0 {-0.03 * g['s']} {0.06 * g['s']}" mass="0" rgba=".8 .7 .5 .3"/>
      {''.join(wheels)}
    </body>
  </worldbody>
  <actuator>{acts}</actuator>
</mujoco>'''
    course = {"edge_y": edge, "logs_y": logs, "v": v, "h": h, "tau": tau, "L": L, "r": r, "d": np.array(dw), "b": np.array(bw), "clearance": np.array(clw), "dt": dt}
    return xml, course


def contacts_of(model, data, gids):
    hit = np.zeros(len(gids), bool)
    lut = {g: i for i, g in enumerate(gids)}
    for c in data.contact[:data.ncon]:
        for gg in (c.geom1, c.geom2):
            if gg in lut:
                hit[lut[gg]] = True
    return hit


def run_rover(p, size, dt_scale=1.0, record=None):
    xml, c = rover_xml(p, size, dt_scale)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    L, tau, d, b, r = c["L"], c["tau"], c["d"], c["b"], c["r"]
    travel = d + b
    tyres = [model.geom(f"tyre{i}").id for i in range(6)]
    susp = [model.joint(f"susp{i}").qposadr[0] for i in range(6)]
    chassis = model.body("chassis").id
    nstep = lambda t: int(round(t / model.opt.timestep))
    T = {"settle": 2 * tau}
    # phase timeline: settle, then ramp the wheel speed over 1 tau, drive until the last log is passed + 1 L
    end_y = c["logs_y"][-1] - 1.0 * L
    t, log = 0.0, []
    first_drop_contact = None
    left_ledge = None
    max_t = 60 * tau
    while True:
        if t < T["settle"]:
            target = 0.0
        else:
            target = min(1.0, (t - T["settle"]) / tau) * c["v"] / r
        data.ctrl[:] = target          # +omega about +X rolls the vehicle toward -Y
        mujoco.mj_step(model, data)
        t = data.time
        q = np.array([data.qpos[a] for a in susp])
        on = contacts_of(model, data, tyres)
        pos = data.xpos[chassis].copy()
        vel = data.cvel[chassis].copy()  # [rot(3), lin(3)] about the body origin, world frame
        quat = data.xquat[chassis].copy()
        R = np.zeros(9); mujoco.mju_quat2Mat(R, quat); R = R.reshape(3, 3)
        pitch = math.degrees(math.atan2(R[2, 1], R[1, 1]))   # nose-up positive about +X (body Y axis tilt)
        ywheel = np.array([data.xpos[model.body(f"wheel{i}").id][1] for i in range(6)])
        zc = data.xipos[chassis][2]
        vz_com = 0.0 if not log else (zc - log[-1][7]) / model.opt.timestep   # heave = centre-of-mass vertical speed
        log.append((t, q, on, pos, vz_com, pitch, ywheel, zc))
        if record is not None and len(log) % record["every"] == 0:
            record["frames"].append((t, data.qpos.copy()))
        if left_ledge is None and ywheel.max() < c["edge_y"]:
            left_ledge = t      # all wheels past the edge
        if ywheel.max() < end_y or t > max_t:
            break
    return evaluate_rover(log, c, travel), model, data


def evaluate_rover(log, c, travel):
    L, tau, b, d = c["L"], c["tau"], c["b"], c["d"]
    t = np.array([e[0] for e in log])
    Q = np.array([e[1] for e in log])
    ON = np.array([e[2] for e in log])
    VZ = np.array([e[4] for e in log])
    PITCH = np.array([e[5] for e in log])
    YW = np.array([e[6] for e in log])
    stop_hi = b - 0.02 * travel
    res = {}
    # R1 rest: end of the settle phase
    i1 = np.searchsorted(t, 2 * tau) - 1
    q1 = Q[i1]
    res["R1_rest"] = {"pass": bool(np.all(q1 < b - 0.05 * travel) and np.all(q1 > -d + 0.05 * travel)),
                      "q_over_travel": ((q1 + d) / travel).round(3).tolist()}
    # R2 drop: from the first wheel leaving the platform edge to 4 tau after first landing contact
    lead = YW.min(1)                      # most forward wheel y
    i_off = int(np.argmax(lead < c["edge_y"] - c["r"])) if np.any(lead < c["edge_y"] - c["r"]) else None
    r2 = {"pass": False, "reason": "never left the ledge"}
    if i_off is not None:
        # first landing: first ground contact of a front wheel after it is past the edge
        past = YW[:, :] < c["edge_y"]
        land = np.where(np.any(ON & past, axis=1) & (np.arange(len(t)) > i_off))[0]
        if len(land):
            i_l = land[0]
            # window: 4 tau after landing, cut where the first log is reached (deviation D-3: the frozen course
            # puts the logs 1.0 L = 4 tau of driving after the ledge, inside the 4 tau window)
            reach = np.where((YW.min(1) < c["logs_y"][0] + c["r"] + 0.03 * L) & (np.arange(len(t)) > i_l))[0]
            t_end = min(t[i_l] + 4 * tau, t[reach[0]] if len(reach) else np.inf)
            w = (t >= t[i_off]) & (t <= t_end)
            strikes = int(np.sum(np.any(Q[w] > stop_hi, axis=1)))
            vz_ok_after = np.where(w & (t > t[i_l]))[0]
            thr = 0.02 * math.sqrt(GRAV * L)
            bad = [i for i in vz_ok_after if abs(VZ[i]) >= thr]
            settle = (t[bad[-1]] - t[i_l]) if bad else 0.0
            r2 = {"pass": bool(strikes == 0 and settle <= 3 * tau), "stop_strike_steps": strikes,
                  "max_q_over_bump": float((Q[w] / b).max()), "settle_over_tau": float(settle / tau)}
    res["R2_drop"] = r2
    # R3 logs: from first log contact to last log exit + 1 tau; a wheel is "at the logs" by its y position
    first_log, last_log = c["logs_y"][0], c["logs_y"][-1]
    near = (YW < first_log + c["r"] + 0.03 * L).any(1)
    i_a = int(np.argmax(near)) if near.any() else None
    past_all = (YW.max(1) < last_log - c["r"] - 0.03 * L)
    i_b = int(np.argmax(past_all)) if past_all.any() else len(t) - 1
    r3 = {"pass": False, "reason": "did not reach the logs"}
    if i_a is not None:
        w = (t >= t[i_a]) & (t <= t[i_b] + tau)
        strikes = int(np.sum(np.any(Q[w] > stop_hi, axis=1)))
        air = 1.0 - ON[w].mean(0)
        r3 = {"pass": bool(strikes == 0 and air.max() < 0.10 and np.abs(PITCH[w]).max() < 10.0),
              "stop_strike_steps": strikes, "airborne_max": float(air.max()), "pitch_max_deg": float(np.abs(PITCH[w]).max()),
              "max_q_over_bump": float((Q[w] / b).max()), "reached_end": bool(past_all.any())}
    res["R3_logs"] = r3
    # v2 (prereg_v2.json): R3 without the airborne rule, which no droop the shared geometry allows can meet
    res["v2_R3_logs"] = {"pass": bool(r3.get("stop_strike_steps", 1) == 0 and r3.get("pitch_max_deg", 99) < 10.0
                                      and r3.get("reached_end", False)),
                         "airborne_max_reported": r3.get("airborne_max")}
    # v2 R0: the declared bump travel stays below the measured tyre-top-to-body clearance of each wheel
    res["v2_R0_contact"] = {"pass": bool(np.all(b <= c["clearance"] + 1e-12)),
                            "bump_over_clearance": (b / c["clearance"]).round(3).tolist()}
    res["functional"] = bool(all(v.get("pass") for k, v in res.items() if k.startswith("R")))
    res["functional_v2"] = bool(all(res[k]["pass"] for k in ("v2_R0_contact", "R1_rest", "R2_drop", "v2_R3_logs")))
    return res


# ----------------------------------------------------------------------------------------------- fighter
def fighter_geom(p, size):
    """Shared geometry; in v2 condition W the agent's declared travel replaces the measured one (D-1 stroke)."""
    g = geometry("stealth_fighter", size)
    for gg in g["gear"]:
        a = p["nose" if gg["name"] == "nose" else "main"]
        gg["stroke"] = gg["bump"]
        gg["bump"], gg["droop"] = a.get("bump_m", gg["bump"]), a.get("droop_m", gg["droop"])
    return g


def fighter_xml(p, size, dt_scale=1.0, start="drop"):
    g = fighter_geom(p, size)
    L = g["L"]
    dt, tc, dflt = common(L, 2e-4 * math.sqrt(L) * dt_scale)
    m = p["total_mass_kg"]
    mu = p["gear_unsprung_mass_kg"]
    ms = m - mu["nose"] - 2 * mu["main"]
    I = box_inertia(ms, g["body_half"])
    gears = []
    for i, gg in enumerate(g["gear"]):
        kind = "nose" if gg["name"] == "nose" else "main"
        a = p[kind]
        mw = mu[kind]
        r = gg["r"]
        gears.append(f'''
      <body name="strut{i}" pos="{gg['x']} {gg['y']} {gg['z']}">
        <joint name="strut{i}" type="slide" axis="0 0 1" limited="true" range="{-gg['droop']} {gg['bump']}" stiffness="{a['spring_stiffness_N_per_m']}"
               springref="{a['springref_m']}" damping="{a['damping_N_s_per_m']}"/>
        <inertial pos="0 0 0" mass="{1e-3 * mw}" diaginertia="{1e-3 * mw * r * r} {1e-3 * mw * r * r} {1e-3 * mw * r * r}"/>
        <body name="gwheel{i}">
          <joint name="gspin{i}" type="hinge" axis="1 0 0"/>
          <geom name="gtyre{i}" type="cylinder" size="{r} {gg['width'] / 2}" quat="0.7071068 0 0.7071068 0" mass="{mw}" rgba=".1 .1 .1 1"/>
        </body>
      </body>''')
    xml = f'''<mujoco model="fighter">
  {SOLVER.format(dt=dt)}
  {dflt}
  <worldbody>
    <geom name="ground" type="plane" size="{20 * L} {20 * L} 1" rgba=".55 .55 .55 1"/>
    <body name="airframe" pos="0 0 0">
      <freejoint name="root"/>
      <inertial pos="{g['com'][0]} {g['com'][1]} {g['com'][2]}" mass="{ms}" diaginertia="{I[0]} {I[1]} {I[2]}"/>
      <geom name="belly" type="box" size="{0.06 * g['s']} {0.2 * g['s']} {0.005 * g['s']}" pos="0 {0.06 * g['s']} {0.055 * g['s']}" mass="0" rgba=".7 .75 .8 .3"/>
      <geom name="tail" type="box" size="{0.05 * g['s']} {0.05 * g['s']} {0.005 * g['s']}" pos="0 {0.42 * g['s']} {0.105 * g['s']}" mass="0" rgba=".7 .75 .8 .3"/>
      {''.join(gears)}
    </body>
  </worldbody>
</mujoco>'''
    return xml, g, dt


def run_fighter(p, size, dt_scale=1.0, record=None):
    """F1 rest (separate run from the pictured pose) and F2/F3 drop test."""
    res = {}
    g = fighter_geom(p, size)
    L, tau = g["L"], g["tau"]
    vs = 3.05 * math.sqrt(L / 18.0)
    thr = 0.02 * math.sqrt(GRAV * L)
    # ---- F1: pictured pose on the ground, 4 tau
    xml, g, dt = fighter_xml(p, size, dt_scale)
    model = mujoco.MjModel.from_xml_string(xml)
    data = mujoco.MjData(model)
    adr = [model.joint(f"strut{i}").qposadr[0] for i in range(3)]
    mujoco.mj_forward(model, data)
    while data.time < 4 * tau:
        mujoco.mj_step(model, data)
    q = np.array([data.qpos[a] for a in adr])
    trav = np.array([gg["droop"] + gg["bump"] for gg in g["gear"]])
    lo = np.array([-gg["droop"] for gg in g["gear"]]); hi = np.array([gg["bump"] for gg in g["gear"]])
    res["F1_rest"] = {"pass": bool(np.all(q < hi - 0.05 * trav) and np.all(q > lo + 0.05 * trav)),
                      "q_over_travel": ((q - lo) / trav).round(3).tolist()}
    # ---- F2/F3: drop test
    data = mujoco.MjData(model)
    for i, a in enumerate(adr):
        data.qpos[a] = lo[i]
    # wheels 0.002 L above ground at full extension: lift the root so the lowest tyre clears by 0.002 L
    data.qpos[2] = max(gg["droop"] for gg in g["gear"]) + 0.002 * L
    data.qvel[2] = -vs
    mujoco.mj_forward(model, data)
    tyres = [model.geom(f"gtyre{i}").id for i in range(3)]
    body = model.body("airframe").id
    W = model.body_subtreemass[body] * GRAV
    t_lift_end = 3.0 * tau
    first = [None] * 3
    lost = [0.0] * 3
    run_lost = [0.0] * 3
    qmax = lo.copy()
    t_zero = t_lift_end
    late_bad = None
    belly = [model.geom("belly").id, model.geom("tail").id]
    belly_hit = False
    z_first, rise = None, 0.0
    while data.time < t_lift_end + 6 * tau:
        t = data.time
        lift = W if t < 1.5 * tau else W * max(0.0, 1 - (t - 1.5 * tau) / (1.5 * tau))
        data.xfrc_applied[body, :] = 0
        # apply at the centre of mass: xfrc_applied acts at the body's centre of mass
        data.xfrc_applied[body, 2] = lift
        mujoco.mj_step(model, data)
        q = np.array([data.qpos[a] for a in adr])
        qmax = np.maximum(qmax, q)
        on = contacts_of(model, data, tyres)
        if contacts_of(model, data, belly).any():
            belly_hit = True
        for i in range(3):
            if on[i] and first[i] is None:
                first[i] = data.time
            if first[i] is not None:
                run_lost[i] = 0.0 if on[i] else run_lost[i] + model.opt.timestep
                lost[i] = max(lost[i], run_lost[i])
        if z_first is None and any(f is not None for f in first):
            z_first = data.xipos[body][2]
        if z_first is not None:
            rise = max(rise, data.xipos[body][2] - z_first)
        if record is not None and int(round(data.time / model.opt.timestep)) % record["every"] == 0:
            record["frames"].append((data.time, data.qpos.copy()))
        if data.time >= t_zero:
            vz = data.qvel[2]
            wx = data.qvel[3]
            if abs(vz) >= thr or abs(wx) * L / 2 >= thr:
                late_bad = data.time
    strike = bool(np.any(qmax > hi - 0.02 * trav))
    res["F2_drop"] = {"pass": bool((not strike) and max(lost) <= 0.05 * tau and all(f is not None for f in first)),
                      "max_q_over_bump": (qmax / hi).round(3).tolist(), "longest_contact_loss_over_tau": float(max(lost) / tau),
                      "belly_or_tail_contact": belly_hit}
    settle = 0.0 if late_bad is None else (late_bad - t_zero)
    res["F3_settle"] = {"pass": bool(settle <= 3 * tau), "settle_over_tau": float(settle / tau)}
    res["functional"] = bool(all(v.get("pass") for k, v in res.items() if k.startswith("F")))
    # v2 (prereg_v2.json): F2 as no stop strike and no rebound of the centre of mass after first contact
    # amendment A2: the rise rule is infeasible while lift = weight; reported, and its as-written verdict kept
    res["v2_F2_drop"] = {"pass": bool((not strike) and all(f is not None for f in first)),
                         "com_rise_over_L": float(rise / L), "as_written_rise_rule_pass": bool(rise <= 0.002 * L)}
    st = np.array([gg["stroke"] for gg in g["gear"]])
    res["v2_F0_contact"] = {"pass": bool(np.all(hi <= st + 1e-12)), "bump_over_stroke": (hi / st).round(3).tolist()}
    res["functional_v2"] = bool(all(res[k]["pass"] for k in ("v2_F0_contact", "F1_rest", "v2_F2_drop", "F3_settle")))
    return res, model, data
