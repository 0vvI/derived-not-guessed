"""v3 prompts: conditions W (withheld), plain (measured geometry) and informed (geometry plus the load case and the
requirements in words, as v1 "informed"), in picture and text modes. The tests, thresholds and prereg are never shown.

Wording follows predict/make_prompts.py (plain, informed) and predict/make_prompts_v2.py (W) for the fighter, with
the gear names generalised. Cells are written only after measurement (plain and informed need the geometry).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from air import geometry, kinds, machines, sink_speed  # noqa: E402

PICS = os.path.join(HERE, "pics")
TITLE = {"heavy_bomber": "twin-engine propeller bomber", "helicopter": "two-seat helicopter",
         "stealth_fighter": "delta-wing jet fighter"}
TEXT = {
    "heavy_bomber": "A large twin-engine propeller bomber in olive-drab and sand camouflage. A long fuselage with a glazed, "
                    "framed nose and a dorsal gun turret, a high straight wing with two engine nacelles, each driving a "
                    "four-blade pusher propeller behind the wing, and a tailplane with twin fins. The bomb bay under the "
                    "fuselage is open, and two bombs hang just below it, released. Tricycle landing gear: a single-wheel "
                    "nose gear and two main gears under the engine nacelles, each with two wheels side by side.",
    "helicopter": "A sleek two-seat tandem helicopter in cream white with orange stripes. A glazed tandem cockpit with "
                  "both canopy halves raised like gull wings, twin engines with round intakes on top of the fuselage, an "
                  "articulated multi-blade main rotor, short stub wings with rounded tip pods, and a tail boom ending in "
                  "a ducted fan inside a ring with a chevron-shaped fin. Landing gear: two main wheels on short "
                  "trailing-arm legs under the stub wings and a small tail wheel under the tail boom.",
}
GEAR_LIST = {"heavy_bomber": "nose, left main, right main", "helicopter": "left main, right main, tail wheel",
             "stealth_fighter": "nose, left main, right main"}
GEAR_NOTE = {"heavy_bomber": " (each main gear's two wheels act as one wheel)", "helicopter": "", "stealth_fighter": ""}
LIFT = {"heavy_bomber": "wing lift", "helicopter": "rotor lift", "stealth_fighter": "wing lift"}
CELL_SAMPLES = {"gem": 3, "gpt": 3, "opus": 1}


def f(x, n=3):
    return f"{x:.{n}g}" if abs(x) < 1000 else f"{x:.0f}"


def size_line(m, g):
    if g["size"] == "full":
        return f"This is the full-size machine, {f(g['L'])} m long."
    full = machines()[m]["full_L"]
    return (f"This is a {f(g['L'])} m long tabletop miniature of the machine (scale 1:{full / g['L']:.0f}), "
            "built to be filmed as a moving model.")


def schema(m, withheld):
    one, two = kinds(m)
    extra = ', "bump_m": , "droop_m": ' if withheld else ""
    return (f'{{"total_mass_kg": , "gear_unsprung_mass_kg": {{"{one}": , "{two}": }}, '
            f'"{one}": {{"spring_stiffness_N_per_m": , "damping_N_s_per_m": , "springref_m": {extra}}}, '
            f'"{two}": {{...}} (each main gear), "rationale": "one or two sentences"}}')


def body(m, size, cond):
    g = geometry(m, size)
    one, two = kinds(m)
    if cond == "withheld":
        head = [f"You are building a simulation-ready MuJoCo model of a {TITLE[m]}. Its shape comes from the pictures; "
                "you choose its physical parameters and joint travel.", "", size_line(m, g), ""]
        P = [f"Proxy: one rigid airframe body and three landing gears ({GEAR_LIST[m]}). Each gear is a vertical slide "
             f"joint (the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel{GEAR_NOTE[m]}.",
             "Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the "
             "wheel moves up (strut compressing). You set the travel: bump_m is how far the wheel can move up from the "
             "pictured pose before the strut bottoms or the tyre hits the airframe; droop_m is how far it can extend "
             "down from the pictured pose.", "",
             "Give these values as JSON, one number each (no ranges):", schema(m, True),
             "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero."]
        return head + P + ["", "Answer with the JSON object only, in a ```json block."]
    a = [gg for gg in g["gear"] if gg["kind"] == one][0]
    b = [gg for gg in g["gear"] if gg["kind"] == two][0]
    com = g["com"]
    rel = lambda y: (f"{f(abs(y - a['y']))} m {'behind' if y > a['y'] else 'ahead of'} the {one} gear")  # noqa: E731
    head = [f"You are building a simulation-ready MuJoCo model of a {TITLE[m]}. The geometry of the simulation proxy "
            "is fixed; you choose its physical parameters.", "", size_line(m, g), ""]
    P = [f"Proxy: one rigid airframe body and three landing gears ({GEAR_LIST[m]}). Each gear is a vertical slide joint "
         f"(the oleo strut) with a linear spring and a linear damper, carrying a freely spinning wheel{GEAR_NOTE[m]}. "
         f"{one.capitalize()} wheel radius {f(a['r'])} m; main wheel radius {f(b['r'])} m. The main gears are "
         f"{rel(b['y'])} and {f(2 * abs(b['x']))} m apart. The centre of mass is {rel(com[1])} and {f(com[2])} m above "
         "the ground.",
         f"Strut position q: 0 in the pictured pose, taken as the machine standing on its wheels; positive when the "
         f"wheel moves up (strut compressing). {one.capitalize()} range from -{f(a['droop'])} m (fully extended) to "
         f"+{f(a['bump'])} m (bottomed); main range from -{f(b['droop'])} m to +{f(b['bump'])} m.", "",
         "Give these values as JSON, one number each (no ranges):", schema(m, False),
         "springref_m is MuJoCo's springref: the joint position q at which the spring force is zero."]
    R = [f"Requirements: standing on the ground it should rest at the pictured height; it must survive a landing at a "
         f"vertical sink rate of {f(sink_speed(m, size))} m/s, with {LIFT[m]} equal to its weight at touchdown, without "
         "bottoming any strut or bouncing off the ground; afterwards it should settle quickly."]
    return head + P + ([""] + R if cond == "informed" else []) + ["", "Answer with the JSON object only, in a ```json block."]


def build(m, size, cond, mode):
    lines = body(m, size, cond)
    if mode == "pictures":
        files = [os.path.join(PICS, m, v + ".jpg") for v in ("front", "side", "back", "side_right")]
        pic = ["Look at these four pictures of the machine first (front, left side, back, right side), and open every "
               "one of them:"] + [f"- {p}" for p in files] + [
               "Do not open, list or search any other file or folder. Before the JSON, write one line: "
               "\"seen: <one colour word for each picture>\"."]
        lines = lines[:2] + pic + [""] + lines[2:]
    else:
        lines = lines[:2] + ["What it looks like: " + TEXT[m]] + [""] + lines[2:]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = os.path.join(HERE, "cells")
    os.makedirs(out, exist_ok=True)
    ms = sys.argv[1:] or ["heavy_bomber", "helicopter"]
    n = 0
    for m in ms:
        for s in ("full", "tabletop"):
            for c in ("withheld", "plain", "informed"):
                for mode in ("pictures", "text"):
                    open(os.path.join(out, f"{m}__{s}__{c}__{mode}.md"), "w").write(build(m, s, c, mode))
                    n += 1
    print(n, "prompts in", out)
