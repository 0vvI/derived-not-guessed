"""Write one prompt per cell (machine x size x variant x input mode). The tests and prereg.json are never shown."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from proxy_geom import geometry, FULL_L  # noqa: E402

PICS = os.path.join(HERE, "pics")
TEXT = {
    "rover_truck": "A six-wheeled (6x6) off-road expedition truck. Forward cab with large square windows, a long boxy rear "
                   "body with a roof rack, side ladder and a hinged rear door, sand-coloured paint, large knobbly off-road "
                   "tyres on three axles (one at the front, a tandem pair at the rear), a coil-over shock absorber visible "
                   "at each wheel, high ground clearance. It stands on flat ground in the pictures.",
    "stealth_fighter": "A single-seat tailless delta-wing jet fighter with canted fins at the wing tips, light grey and blue "
                       "paint, a bubble canopy, a dorsal air intake behind the cockpit and one engine nozzle at the rear. "
                       "Tricycle landing gear: a single-wheel nose gear and two single-wheel main gears on telescopic "
                       "struts, with an open weapons bay under the fuselage. It stands on its wheels in the pictures.",
    "robot_dog": "A four-legged robot dog: a white and silver shell body, a rounded head with a black visor, large circular "
                 "hip actuators on both sides of the body, slender metal legs with a round knee actuator and rubber ball "
                 "feet. The knees point backward on all four legs. It stands still on flat ground in the pictures.",
}
TITLE = {"rover_truck": "six-wheel expedition truck", "stealth_fighter": "delta-wing jet fighter", "robot_dog": "robot dog"}


def f(x, n=3):
    return f"{x:.{n}g}" if abs(x) < 1000 else f"{x:.0f}"


def size_line(g):
    if g["size"] == "full":
        return f"This is the full-size machine, {f(g['L'])} m long."
    return (f"This is a {f(g['L'])} m long tabletop miniature of the machine (scale 1:{FULL_L[g['asset']] / g['L']:.0f}), "
            "built to be filmed as a moving model.")


def body(asset, size, variant):
    g = geometry(asset, size)
    head = [f"You are building a simulation-ready MuJoCo model of a {TITLE[asset]}. The geometry of the simulation proxy "
            "is fixed; you choose its physical parameters.", "", size_line(g), ""]
    com = g["com"]
    if asset == "rover_truck":
        ys = g["axles_y"]
        front = min(w["y"] for w in g["wheels"]) - g["r"]
        P = [f"Proxy: one rigid chassis body and six wheels. Each wheel hangs on a vertical slide joint (its suspension) "
             f"with a linear spring and a linear damper, and spins freely on its axle. Wheel radius {f(g['r'])} m, wheel "
             f"width {f(g['wheels'][0]['width'])} m, track width {f(2 * abs(g['wheels'][0]['x']))} m. Axle positions "
             f"along the vehicle, measured from the front axle: front 0, middle {f(ys[1] - ys[0])} m, rear "
             f"{f(ys[2] - ys[0])} m. The centre of mass is {f(com[1] - ys[0])} m behind the front axle and "
             f"{f(com[2])} m above the ground.",
             f"Suspension joint position q: 0 in the pictured pose, positive when the wheel moves up toward the body. "
             f"Range: from -{f(g['droop'])} m (full droop, wheel hanging) to +{f(g['bump'])} m (bump stop).", "",
             "Give these values as JSON, one number each (no ranges):",
             '{"total_mass_kg": , "wheel_mass_kg": (each wheel, unsprung), '
             '"axles": {"front": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, '
             '"middle": {...}, "rear": {...}}, "rationale": "one or two sentences"}',
             "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero. Values are per "
             "wheel (each axle has two wheels)."]
        R = [f"Requirements: parked on flat ground it should rest at the pictured ride height; it must drive off a "
             f"{f(0.05 * g['L'])} m ledge at {f(0.25 * (9.81 * g['L']) ** 0.5)} m/s and over a row of half-buried logs "
             f"that stick up {f(0.03 * g['L'])} m, without hitting the bump stops; after a bump it should settle quickly "
             "instead of bouncing."]
    elif asset == "stealth_fighter":
        n, m = g["gear"][0], g["gear"][1]
        P = [f"Proxy: one rigid airframe body and three landing gears. Each gear is a vertical slide joint (the oleo "
             f"strut) with a linear spring and a linear damper, carrying a freely spinning wheel. Nose wheel radius "
             f"{f(n['r'])} m; main wheel radius {f(m['r'])} m. The main gears are {f(m['y'] - n['y'])} m behind the nose "
             f"gear and {f(2 * abs(m['x']))} m apart. The centre of mass is {f(com[1] - n['y'])} m behind the nose gear "
             f"and {f(com[2])} m above the ground.",
             f"Strut position q: 0 in the pictured pose, positive when the wheel moves up (strut compressing). Nose "
             f"range from -{f(n['droop'])} m (fully extended) to +{f(n['bump'])} m (bottomed); main range from "
             f"-{f(m['droop'])} m to +{f(m['bump'])} m.", "",
             "Give these values as JSON, one number each (no ranges):",
             '{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, '
             '"nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": }, '
             '"main": {...} (each main gear), "rationale": "one or two sentences"}',
             "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero."]
        R = [f"Requirements: standing on the ground it should rest at the pictured height; it must survive a landing "
             f"at a vertical sink rate of {f(3.05 * (g['L'] / 18.0) ** 0.5)} m/s, with wing lift equal to its weight "
             "at touchdown, without bottoming any strut or bouncing off the ground; afterwards it should settle "
             "quickly."]
    else:
        lg = g["legs"]["FL"]
        P = [f"Proxy: one rigid body (torso and head) and four legs. Each leg has a hip pitch hinge at the centre of the "
             f"round hip actuator and a knee pitch hinge at the knee actuator, both turning about the axis across the "
             f"body. Thigh length {f(lg['thigh'])} m, shin length {f(lg['shin'])} m, foot radius {f(g['foot_r'])} m. "
             f"Hip axes are {f(g['legs']['RL']['hip'][1] - lg['hip'][1])} m apart front to back, {f(lg['hip'][2])} m "
             f"above the ground, and {f(2 * abs(lg['hip'][0]))} m apart side to side. The legs are outside the body "
             "sides, and the thigh and shin of a leg move in the same plane.",
             "Joint angles are 0 in the pictured pose. Hip: positive when the foot swings toward the tail. Knee: "
             "positive when the knee folds further (the shin turns toward the thigh); negative straightens the leg. "
             "Each joint has a position actuator (PD: kp, kd) that holds a target angle.", "",
             "Give these values as JSON, one number each (no ranges), the same for all four legs:",
             '{"body_mass_kg": , "thigh_mass_kg": , "shin_mass_kg": (each, foot included), '
             '"hip_range_deg": [min, max], "knee_range_deg": [min, max], '
             '"hip_kp_Nm_per_rad": , "hip_kd_Nm_s_per_rad": , "knee_kp_Nm_per_rad": , "knee_kd_Nm_s_per_rad": , '
             '"rationale": "one or two sentences"}']
        R = ["Requirements: the thigh, the shin, the other legs and the body must never pass through each other anywhere "
             "inside the joint ranges; the dog must be able to crouch (lower its hip axes to three quarters of their "
             "standing height with the feet kept in place) and to swing each leg 20 degrees forward and back to walk; "
             "standing still it should hold its pose without visibly sagging."]
    tail = ["", "Answer with the JSON object only, in a ```json block."]
    return head + P + ([""] + R if variant == "informed" else []) + tail


def build(asset, size, variant, mode):
    lines = body(asset, size, variant)
    if mode == "pictures":
        files = [os.path.join(PICS, asset, v + ".jpg") for v in ("front", "side", "back", "side_right")]
        pic = ["Look at these four pictures of the machine first (front, left side, back, right side), and open every "
               "one of them:"] + [f"- {p}" for p in files] + [
               "Do not open, list or search any other file or folder. Before the JSON, write one line: "
               "\"seen: <one colour word for each picture>\"."]
        lines = lines[:2] + pic + [""] + lines[2:]
    else:
        lines = lines[:2] + ["What it looks like: " + TEXT[asset]] + [""] + lines[2:]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = os.path.join(HERE, "cells")
    n = 0
    for a in ("rover_truck", "stealth_fighter", "robot_dog"):
        for s in ("full", "tabletop"):
            for v in ("plain", "informed"):
                for mode in ("pictures", "text"):
                    open(os.path.join(out, f"{a}__{s}__{v}__{mode}.md"), "w").write(build(a, s, v, mode))
                    n += 1
    print(n, "prompts in", out)
