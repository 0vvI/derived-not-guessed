"""Condition W (withheld): pictures or text, the overall length and the proxy's joints; no measured geometry."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from proxy_geom import FULL_L, geometry  # noqa: E402
from make_prompts import PICS, TEXT, TITLE, f  # noqa: E402


def body(asset, size):
    g = geometry(asset, size)
    L = g["L"]
    if size == "full":
        sz = f"This is the full-size machine, {f(L)} m long."
    else:
        sz = (f"This is a {f(L)} m long tabletop miniature of the machine (scale 1:{FULL_L[asset] / L:.0f}), built to be "
              "filmed as a moving model.")
    head = [f"You are building a simulation-ready MuJoCo model of a {TITLE[asset]}. Its shape comes from the pictures; you "
            "choose its physical parameters and joint travel.", "", sz, ""]
    if asset == "rover_truck":
        P = ["Proxy: one rigid chassis body and six wheels on three axles. Each wheel hangs on a vertical slide joint (its "
             "suspension) with a linear spring and a linear damper, and spins freely on its axle.",
             "Suspension joint position q: 0 in the pictured pose (parked on flat ground), positive when the wheel moves up "
             "toward the body. You set the travel: bump_m is how far a wheel can move up from the pictured pose before the "
             "tyre or axle hits the body; droop_m is how far it can hang down from the pictured pose.", "",
             "Give these values as JSON, one number each (no ranges):",
             '{"total_mass_kg": , "wheel_mass_kg": (each wheel, unsprung), '
             '"axles": {"front": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , '
             '"droop_m": }, "middle": {...}, "rear": {...}}, "rationale": "one or two sentences"}',
             "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero. Values are per "
             "wheel (each axle has two wheels)."]
    elif asset == "stealth_fighter":
        P = ["Proxy: one rigid airframe body and three landing gears (nose, left main, right main). Each gear is a vertical "
             "slide joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel.",
             "Strut position q: 0 in the pictured pose (standing on its wheels), positive when the wheel moves up (strut "
             "compressing). You set the travel: bump_m is how far the wheel can move up from the pictured pose before the "
             "strut bottoms or the tyre hits the airframe; droop_m is how far it can extend down from the pictured pose.", "",
             "Give these values as JSON, one number each (no ranges):",
             '{"total_mass_kg": , "gear_unsprung_mass_kg": {"nose": , "main": }, '
             '"nose": {"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": , "bump_m": , "droop_m": }, '
             '"main": {...} (each main gear), "rationale": "one or two sentences"}',
             "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero."]
    else:
        P = ["Proxy: one rigid body (torso and head) and four legs. Each leg has a hip pitch hinge at the centre of the "
             "round hip actuator and a knee pitch hinge at the knee actuator, both turning about the axis across the body.",
             "Joint angles are 0 in the pictured pose. Hip: positive when the foot swings toward the tail. Knee: positive "
             "when the knee folds further (the shin turns toward the thigh); negative straightens the leg. Each joint has a "
             "position actuator (PD: kp, kd) that holds a target angle.", "",
             "Give these values as JSON, one number each (no ranges), the same for all four legs:",
             '{"body_mass_kg": , "thigh_mass_kg": , "shin_mass_kg": (each, foot included), '
             '"hip_range_deg": [min, max], "knee_range_deg": [min, max], '
             '"hip_kp_Nm_per_rad": , "hip_kd_Nm_s_per_rad": , "knee_kp_Nm_per_rad": , "knee_kd_Nm_s_per_rad": , '
             '"rationale": "one or two sentences"}']
    return head + P + ["", "Answer with the JSON object only, in a ```json block."]


def build(asset, size, mode):
    lines = body(asset, size)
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
    out = os.path.join(HERE, "cells_w")
    os.makedirs(out, exist_ok=True)
    for a in ("rover_truck", "stealth_fighter", "robot_dog"):
        for s in ("full", "tabletop"):
            for mode in ("pictures", "text"):
                open(os.path.join(out, f"{a}__{s}__withheld__{mode}.md"), "w").write(build(a, s, mode))
    print("written to", out)
