"""Side-by-side clips: derived (left) against the typical failing withheld answer (right), labelled, with a red ring
on any part that strikes its stop (rover, fighter) or enters the body or another leg (dog); encoded to MP4.
usage: python clips/compose.py MACHINE [--lab]   (--lab: full-size runs in the factory test hall, frames_lab/ -> out_lab/)"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/System/Library/Fonts/Helvetica.ttc"
f_big, f_mid, f_small = (ImageFont.truetype(FONT, s) for s in (30, 22, 18))
W, H, TOP, BOT = 960, 720, 84, 70
HOLD = 8   # frames a strike ring stays up
DOG_LEGS = ("FL", "FR", "RL", "RR")   # order of leg_depth columns (dog.LEGS)
DOG_L = 0.981                         # dog length in mesh units (contact depths are in mesh units)

CLIPS = {
    "rover_truck": {
        "fail": "gpt__rover_truck__tabletop__withheld__s3",
        "title": "Rover, 30 cm tabletop: ledge drop, then five half-buried logs",
        "speed": "2x slow motion",
        "left": ("DERIVED from the hero mesh", "k = load / sag, travel = tyre-to-body clearance"),
        "right": ("GPT, from a text description only", "travel, springs and damping guessed (condition W)"),
        "verdict_l": "passes: no stop strikes, settles in 2.6 tau",
        "verdict_r": "fails R3: suspension bottoms out on the logs",
        # a strike on either wheel of an axle rings that axle's near-side wheel (odd index, +x, facing the camera)
        "ring": lambda names: {i: names.index(f"wheel{2 * (i // 2) + 1}") for i in range(6)},
        "ring_text": "bump stop",
    },
    "stealth_fighter": {
        "fail": "gem__stealth_fighter__tabletop__withheld__s1",
        "title": "Fighter, 30 cm tabletop: certification drop, lift = weight, then ramped off",
        "speed": "4x slow motion",
        "left": ("DERIVED from the hero mesh", "stroke = visible piston, k = load / sag, damping ratio 1"),
        "right": ("Gemini, from four pictures", "stroke, springs and damping guessed (condition W)"),
        "verdict_l": "passes: no stop strike, settles in 0.5 tau",
        "verdict_r": "fails F2 and F3: nose strut bottoms, bounces for 3.2 tau",
        "ring": lambda names: {i: names.index(f"gwheel{i}") for i in range(3)},
        "ring_text": "strut bottoms",
    },
    "robot_dog": {
        "fail": "gpt__robot_dog__tabletop__withheld__s3",
        "title": "Robot dog, 30 cm tabletop: bench test of the declared hip and knee limits",
        "speed": "real time",
        "left": ("DERIVED from a contact sweep of the hero mesh", "hip -48..37 deg, knee -10..77 deg"),
        "right": ("GPT, from a text description only", "hip -55..65 deg, knee -45..80 deg (condition W)"),
        "verdict_l": "passes D1: no leg enters the body or another leg",
        "verdict_r": "fails D1: at its limits the legs enter the body (up to 0.04 L deep)",
        "ring": None,
        "ring_text": "collision",
    },
}


# full-size runs in the factory test hall (render_lab.sh); same tests, same proxy, real time. Failing answers picked by
# the tabletop rules applied to the full-size answers alone: rover and fighter, the most common failure set nearest the
# median key measure, counting only failures that hold at dt and dt/2 (fighter: set {F2, F3}, median nose strut 1.603 of
# bump, nearest GPT s2 at 1.645; rover: tie 1.037/1.052 kept GPT s3); dog, the median deepest
# seam-robust contact of the seven full-size withheld failures (0.056 L over the box; 0.044 L on the swept border).
LAB = {
    "rover_truck": {
        "fail": "gpt__rover_truck__full__withheld__s3",
        "title": "Rover, full size (7 m), test hall: ledge drop, then five half-round bump bars",
        "speed": "real time",
        "verdict_l": "passes: no stop strikes, settles in 2.6 tau",
        "verdict_r": "fails R3: front suspension bottoms out on the bars",
    },
    "stealth_fighter": {
        "fail": "gpt__stealth_fighter__full__withheld__s2",
        "right": ("GPT, from a text description only", "stroke, springs and damping guessed (condition W)"),
        "title": "Fighter, full size (18 m), drop-test bay: 3.05 m/s sink, lift = weight, then lift taken off",
        "speed": "real time",
        "verdict_l": "passes: no stop strike, still 0.6 s after the lift is off",
        "verdict_r": "fails F2 and F3: all three struts bottom out as the lift comes off, still bouncing 4.6 s later",
    },
    "robot_dog": {
        "fail": "gem__robot_dog__full__withheld__s2",
        "title": "Robot dog, full size (0.9 m), test stand: sweep of the declared hip and knee limits",
        "speed": "real time",
        "right": ("Gemini, from four pictures", "hip -100..70 deg, knee -35..105 deg (condition W)"),
        "verdict_r": "fails D1: at its limits the legs enter the body (up to 0.044 L deep)",
    },
}
FRAMES, OUT, DERIVED = "frames", "out", "derived"


def panel(machine, arm):
    d = os.path.join(HERE, FRAMES, f"{machine}__{arm}")
    files = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
    mk = json.load(open(os.path.join(d, "markers.json")))
    Z = np.load(os.path.join(HERE, machine, f"traj_{arm}.npz"))
    return d, files, mk, Z


def rings_for(machine, Z, names, f, mk=None):
    """Indices of bodies to ring at frame f (1-based), with the strike held for HOLD frames."""
    s = Z["strike"]
    lo = max(0, f - 1 - HOLD)
    hit = s[lo:f].any(0)
    cfg = CLIPS[machine]
    if machine == "robot_dog":
        # ring only the camera-side shin of a flagged left/right pair: the far one is hidden behind the body
        pts = mk["proj"].get(str(f)) if mk else None
        out = []
        for a, b in (("FL", "FR"), ("RL", "RR")):
            ja, jb = names.index(f"{a}_shin"), names.index(f"{b}_shin")
            if not (hit[ja] or hit[jb]):
                continue
            near = ja if pts is None or pts[ja][2] <= pts[jb][2] else jb
            li = DOG_LEGS.index(names[near][:2])
            dep = float(Z["leg_depth"][max(0, f - 1 - HOLD):f, li].max()) / DOG_L
            out.append((near, f"collision {dep:.3f} L"))
        return out
    m = cfg["ring"](names)
    return [(j, cfg["ring_text"]) for j in sorted({m[i] for i in range(len(hit)) if hit[i]})]


def draw_panel(img, mk, names, ring_idx, f, label, verdict, ok, ring_text, angles=None, lift=None):
    dr = ImageDraw.Draw(img, "RGBA")
    dr.rectangle([0, 0, W, 56], fill=(0, 0, 0, 140))
    dr.text((16, 6), label[0], font=f_mid, fill=(255, 255, 255))
    dr.text((16, 32), label[1], font=f_small, fill=(220, 220, 220))
    pts = mk["proj"].get(str(f))
    for j, ring_text in ring_idx:
        if pts is None:
            break
        x, y, _ = pts[j]
        dr.ellipse([x - 34, y - 34, x + 34, y + 34], outline=(235, 40, 40, 255), width=5)
        tw = dr.textlength(ring_text, font=f_small)
        dr.rounded_rectangle([x + 36, y - 14, x + 46 + tw, y + 12], radius=5, fill=(0, 0, 0, 170))
        dr.text((x + 41, y - 12), ring_text, font=f_small, fill=(255, 90, 90))
    if angles is not None:
        dr.text((16, H - 34), f"hip {angles[0]:+6.1f} deg   knee {angles[1]:+6.1f} deg", font=f_small, fill=(255, 255, 255))
    if lift is not None:
        t = f"lift cable: {100 * lift:3.0f} % of weight"
        tw = dr.textlength(t, font=f_small)
        dr.rounded_rectangle([10, H - 40, 26 + tw, H - 10], radius=5, fill=(0, 0, 0, 150))
        dr.text((18, H - 36), t, font=f_small, fill=(255, 255, 255))
    return img


def main(machine):
    cfg = CLIPS[machine]
    dl, fl, mkl, Zl = panel(machine, DERIVED)
    dr_, fr, mkr, Zr = panel(machine, cfg["fail"])
    names = [str(n) for n in Zl["names"]]
    n = max(len(fl), len(fr))
    out_dir = os.path.join(HERE, OUT, machine)
    os.makedirs(out_dir, exist_ok=True)
    slow = int(Zl["slow"])
    for k in range(n):
        f_l, f_r = min(k, len(fl) - 1) + 1, min(k, len(fr) - 1) + 1
        A = Image.open(os.path.join(dl, fl[f_l - 1])).convert("RGB")
        B = Image.open(os.path.join(dr_, fr[f_r - 1])).convert("RGB")
        angL = Zl["angles"][f_l - 1] if "angles" in Zl.files else None
        angR = Zr["angles"][f_r - 1] if "angles" in Zr.files else None
        liftL = float(Zl["lift"][f_l - 1]) if ("lift" in Zl.files and FRAMES == "frames_lab") else None
        liftR = float(Zr["lift"][f_r - 1]) if ("lift" in Zr.files and FRAMES == "frames_lab") else None
        draw_panel(A, mkl, names, rings_for(machine, Zl, names, f_l, mkl), f_l, cfg["left"], cfg["verdict_l"], True, cfg["ring_text"], angL, liftL)
        draw_panel(B, mkr, names, rings_for(machine, Zr, names, f_r, mkr), f_r, cfg["right"], cfg["verdict_r"], False, cfg["ring_text"], angR, liftR)
        canvas = Image.new("RGB", (2 * W, TOP + H + BOT), (18, 18, 20))
        canvas.paste(A, (0, TOP)); canvas.paste(B, (W, TOP))
        d = ImageDraw.Draw(canvas)
        d.text((20, 12), cfg["title"], font=f_big, fill=(255, 255, 255))
        if FRAMES == "frames_lab":
            t = float(Zl["times"][f_l - 1])     # fighter: negative during the pre-roll (lowered at the test's sink rate)
            pre = "   (lowered at 3.05 m/s, lift = weight)" if t < 0 else ""
            d.text((20, 50), f"{cfg['speed']}    sim time {t:+5.2f} s{pre}    MuJoCo proxy, motion baked onto the hero model",
                   font=f_small, fill=(190, 190, 190))
        else:
            t = float(Zl["times"][f_l - 1] - Zl["times"][0])
            d.text((20, 50), f"{cfg['speed']}    sim time {t:5.2f} s    MuJoCo proxy, motion baked onto the hero model", font=f_small, fill=(190, 190, 190))
        d.line([(W, TOP), (W, TOP + H)], fill=(18, 18, 20), width=4)
        d.text((20, TOP + H + 12), cfg["verdict_l"], font=f_mid, fill=(120, 220, 120))
        d.text((W + 20, TOP + H + 12), cfg["verdict_r"], font=f_mid, fill=(255, 110, 110))
        d.text((20, TOP + H + 42), "derived, not guessed - same proxy, same tests, only the numbers differ", font=f_small, fill=(160, 160, 160))
        canvas.save(os.path.join(out_dir, f"c_{k:04d}.png"))
    mp4 = os.path.join(HERE, OUT, f"{machine}.mp4")
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "24", "-i", os.path.join(out_dir, "c_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", mp4], check=True)
    print("wrote", mp4, n, "frames")


if __name__ == "__main__":
    if "--lab" in sys.argv:
        FRAMES, OUT, DERIVED = "frames_lab", "out_lab", "derived_full"
        for k, v in LAB.items():
            CLIPS[k] = {**CLIPS[k], **v}
    main(sys.argv[1])
