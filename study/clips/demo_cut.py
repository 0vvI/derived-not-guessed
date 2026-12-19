"""C5 (GH demo): the demo cut, 1920 x 1080, 24 fps, H.264 CRF 23, 72 s. Written to REPO/media/demo.mp4.

Segments and all card and caption text are verbatim from GH_DEMO_PLAN.md, Task C, step 5. Frames are generated one by
one and streamed to the encoder (the clip is never held in memory). Cards: background #111111, text #f2f2f2, secondary
#a6a6a6, Helvetica, left-aligned, 0.5 s fades into and out of every segment. Clip segments: composed 1920 x 874 frames
(from clips/out_lab for rover and dog, from clips/compose_artefact for the fighter) with a caption strip below in
secondary text. Figures: REPO/docs/figures PNGs trimmed and set at full height on white, caption to their right.

Clip lengths: the dog lab clip has 181 frames (7.5 s) and the fighter artefact 305 frames (12.7 s); each is held on its
last frame to fill its 8 s and 14 s slots (see HOLD in the output).

usage: python clips/demo_cut.py                         full cut -> REPO/media/demo.mp4
       python clips/demo_cut.py --test OUT.mp4 1,3,7     selected segments (1-based) to OUT.mp4, no REPO writes
"""
import os
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.dirname(HERE)
ROOT = os.path.dirname(FP)                            # physics_workflow
sys.path.insert(0, HERE)
import compose_artefact as CA                         # noqa: E402  composed fighter frames (v2 vs v3b)

FONT = "/System/Library/Fonts/Helvetica.ttc"
W, H = 1920, 1080
FPS = 24
FADE = 12                                             # 0.5 s at 24 fps
BG = (17, 17, 17)                                     # #111111
TXT = (242, 242, 242)                                 # #f2f2f2
SEC = (166, 166, 166)                                 # #a6a6a6
GREY_ON_WHITE = (102, 102, 102)                       # #666666
WHITE = (255, 255, 255)
MARGIN = 150
MAXW = W - 2 * MARGIN
COMP_TOP = 40
CAP_SIZE = 36
OUT_LAB = os.path.join(FP, "clips", "out_lab")
FIG = os.path.join(ROOT, "derived-not-guessed", "docs", "figures")
REPO_MEDIA = os.path.join(ROOT, "derived-not-guessed", "media")


def font(size):
    return ImageFont.truetype(FONT, size)


def wrap(text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- the segments (text verbatim from the plan)
CARD_1 = dict(title="Derived, not guessed", body=[
    "Physical numbers for generated 3D machines: derive them from what each part must do, or let an AI agent guess them from pictures?"])
CARD_2 = dict(title="Same MuJoCo proxy, same tests, only the numbers differ.", body=[
    "Derived: a spring holds the weight inside the visible travel; a damper absorbs a stated landing; a joint stops where the hero mesh's parts touch.",
    "Guessed: Gemini, GPT and Claude Opus write the numbers from pictures or text."])
CARD_5 = dict(title="One of our failures was the test's fault.", body=[])
CARD_9 = dict(title="What it suggests", body=[
    "Guesses were least reliable where the requirement is geometric: how far a part can move before something hits. They broke it on the dog and the bomber, rarely on the rover, never on the fighter.",
    "Limits: one mesh per machine, small correlated samples, tests revised after results were seen, two readings of the bomber's stroke 2.7× apart."])
CARD_10 = dict(title="derived-not-guessed", body=["MuJoCo 4.2 · Blender 5.0 · code MIT, text CC BY 4.0"])

SEGMENTS = [
    dict(kind="card", secs=4, **CARD_1),
    dict(kind="card", secs=6, **CARD_2),
    dict(kind="clip", secs=12, src="rover", idx=list(range(131, 419)),           # 288 frames around the first strike (275)
         caption="Rover, 7 m. Repaired tests (v2, post-hoc): the guessed suspension bottoms out on the bars."),
    dict(kind="clip", secs=8, src="dog", idx=list(range(0, 181)) + [180] * 11,   # 181 frames + 11 held
         caption="Robot dog, 0.9 m. Guessed joint limits let the legs pass through the body; derived limits come from a contact sweep of the hero mesh."),
    dict(kind="card", secs=4, **CARD_5),
    dict(kind="clip", secs=14, src="fighter", idx=list(range(0, 305)) + [304] * 31,   # 305 frames + 31 held
         caption="Same answer, two drop tests. Under the corrected test all 44 fighter answers pass."),
    dict(kind="figure", secs=7, path=os.path.join(FIG, "bomber_envelope.png"),
         caption="Blind test, bomber: guessed travel overshoots the measured strut stroke (1 of 14 guessed answers pass, 13 of 14 with the geometry given, derived 2 of 2)."),
    dict(kind="figure", secs=7, path=os.path.join(FIG, "main_result.png"),
         caption="Pass share by condition across the three test versions."),
    dict(kind="card", secs=7, **CARD_9),
    dict(kind="card", secs=3, **CARD_10),
]


def card_image(title, body):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    tf, bf = font(84), font(44)
    tl = wrap(title, tf, MAXW)
    bl = []
    for i, para in enumerate(body):
        if i:
            bl.append(None)                              # paragraph gap
        bl += wrap(para, bf, MAXW)
    th, bh = int(84 * 1.22), int(44 * 1.3)
    total = len(tl) * th + (40 if bl else 0) + sum(bh if x is not None else 26 for x in bl)
    y = (H - total) // 2
    for line in tl:
        d.text((MARGIN, y), line, font=tf, fill=TXT)
        y += th
    if bl:
        y += 40
    for x in bl:
        if x is None:
            y += 26
            continue
        d.text((MARGIN, y), x, font=bf, fill=SEC)
        y += bh
    return img


def figure_image(path, caption):
    """White frame. The figure is trimmed to its content bounding box plus 20 px, scaled to the frame height minus a
    30 px margin top and bottom, and placed at the left with a 40 px margin. The caption sits to its right: Helvetica
    38 px, #191919, line height 1.3, wrapped to the remaining width minus a 60 px margin, vertically centred."""
    img = Image.new("RGB", (W, H), WHITE)
    fig = Image.open(path).convert("RGB")
    mask = ImageOps.invert(fig.convert("L")).point(lambda v: 255 if v > 10 else 0)
    x0, y0, x1, y1 = mask.getbbox()
    pad = 20
    fig = fig.crop((max(0, x0 - pad), max(0, y0 - pad), min(fig.width, x1 + pad), min(fig.height, y1 + pad)))
    box_h = H - 60
    fig = fig.resize((round(fig.width * box_h / fig.height), box_h), Image.LANCZOS)
    img.paste(fig, (40, 30))
    d = ImageDraw.Draw(img)
    cf = font(38)
    tx = 40 + fig.width + 60
    tw = W - tx - 60
    lines = wrap(caption, cf, tw)
    lh = 38 * 1.3
    y = (H - len(lines) * lh) / 2
    for line in lines:
        d.text((tx, round(y)), line, font=cf, fill=(25, 25, 25))
        y += lh
    return img


def clip_loader(src):
    """Returns frame(k) -> composed RGB image (1920 x 874) for composed index k of the source."""
    if src in ("rover", "dog"):
        d = os.path.join(OUT_LAB, "rover_truck" if src == "rover" else "robot_dog")
        return lambda k: Image.open(os.path.join(d, f"c_{k:04d}.png")).convert("RGB")
    L, R = CA.build()
    return lambda k: CA.compose_frame(k, L, R)


def clip_canvas(comp, caption, cap_font):
    img = Image.new("RGB", (W, H), BG)
    img.paste(comp, ((W - comp.width) // 2, COMP_TOP))
    d = ImageDraw.Draw(img)
    y = COMP_TOP + comp.height + 26
    for line in wrap(caption, cap_font, W - 48):
        d.text((24, y), line, font=cap_font, fill=SEC)
        y += int(CAP_SIZE * 1.25)
    return img


def segment_frames(seg):
    """Yields the 1920 x 1080 frames of one segment, before fades."""
    n = seg["secs"] * FPS
    if seg["kind"] == "card":
        img = card_image(seg["title"], seg["body"])
        for _ in range(n):
            yield img
    elif seg["kind"] == "figure":
        img = figure_image(seg["path"], seg["caption"])
        for _ in range(n):
            yield img
    else:
        assert len(seg["idx"]) == n, (seg["src"], len(seg["idx"]), n)
        load = clip_loader(seg["src"])
        cf = font(CAP_SIZE)
        for k in seg["idx"]:
            yield clip_canvas(load(k), seg["caption"], cf)


def faded(img, i, n):
    """0.5 s fade from and to #111111 at the segment's ends."""
    a = min(1.0, (i + 1) / FADE, (n - i) / FADE)
    if a >= 1.0:
        return img
    return Image.blend(Image.new("RGB", (W, H), BG), img, max(0.0, a))


def main(out, which):
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    total = 0
    for num, seg in enumerate(SEGMENTS, 1):
        if which and num not in which:
            continue
        n = seg["secs"] * FPS
        for i, img in enumerate(segment_frames(seg)):
            p.stdin.write(faded(img, i, n).tobytes())
            total += 1
        print(f"segment {num} {seg['kind']} {seg['secs']} s done, frames so far {total}", flush=True)
    p.stdin.close()
    assert p.wait() == 0, "ffmpeg failed"
    print("wrote", out, "frames", total, "duration", round(total / FPS, 3), "s")


if __name__ == "__main__":
    if "--test" in sys.argv:
        i = sys.argv.index("--test")
        out = sys.argv[i + 1]
        which = [int(x) for x in sys.argv[i + 2].split(",")]
        os.makedirs(os.path.dirname(out), exist_ok=True)
        main(out, which)
    else:
        os.makedirs(REPO_MEDIA, exist_ok=True)
        main(os.path.join(REPO_MEDIA, "demo.mp4"), None)
