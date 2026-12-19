"""C4 (GH demo): the fighter artefact clip. Left = the v2 test (existing frames_lab panel), right = the v3b test (the new
panel). Same lab layout, fonts and drawing code as clips/compose.py (1920 x 874 composed frame).

Alignment: both runs share one sim clock (identical start, identical dynamics until the v3b lift-off), so composed
frame k shows sim time times[k] on both sides; the shorter side (v3b, 211 frames) holds its last frame. t = 0 is the end
of the pre-roll; the first tyre touchdown is at t = 0.0127 s in both runs (measured in the v3b model).

usage: python clips/compose_artefact.py                 writes REPO/media/fighter_lift_artefact.mp4 (all frames)
                                                        and REPO/media/fighter_artefact.gif (6 s around the v2 lift removal)
       python clips/compose_artefact.py --test N OUTDIR  first N composed frames to OUTDIR (MP4 + GIF), no REPO writes
"""
import json
import os
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FP = os.path.dirname(HERE)
ROOT = os.path.dirname(FP)                       # physics_workflow
sys.path.insert(0, HERE)
import compose as C                              # noqa: E402  fonts, layout, draw_panel, rings_for, CLIPS

MACHINE = "stealth_fighter"
ARM_V2 = "gpt__stealth_fighter__full__withheld__s2"
ARM_V3 = ARM_V2 + "_v3b"
FRAMES = os.path.join(HERE, "frames_lab")
REPO_MEDIA = os.path.join(ROOT, "derived-not-guessed", "media")
W, H, TOP, BOT = C.W, C.H, C.TOP, C.BOT          # 960, 720, 84, 70
COMPOSED = (2 * W, TOP + H + BOT)                 # 1920 x 874
TITLE = "Fighter, full size (18 m): the same answer under two drop tests"
HEADER = "real time   MuJoCo proxy, motion baked onto the hero model"
LABEL_L = ("v2 test: lift = weight held 1.5 τ, then ramped off", "after the bounce the airframe floats, then drops")
LABEL_R = ("v3b test: lift ends when the airframe stops descending", "the reduced-mass drop: no float phase")
VERDICT_L = "fails F2 and F3 under v2: all three struts bottom as the lift comes off"
VERDICT_R = "passes under v3b, as do all 44 fighter answers"
FOOTER = "GPT answer from a text description only (condition W). The failure on the left came from the test."
RED, GREEN, GREY = (255, 110, 110), (120, 220, 120), (160, 160, 160)
FPS = 24


class Panel:
    """One run's panel: frame files, marker projections and the trajectory npz (as compose.panel, with explicit paths)."""

    def __init__(self, arm):
        self.dir = os.path.join(FRAMES, f"{MACHINE}__{arm}")
        self.files = sorted(f for f in os.listdir(self.dir) if f.startswith("f_") and f.endswith(".png"))
        self.mk = json.load(open(os.path.join(self.dir, "markers.json")))
        self.Z = np.load(os.path.join(HERE, MACHINE, f"traj_{arm}.npz"))
        self.names = [str(n) for n in self.Z["names"]]
        self.times = self.Z["times"]

    def n(self):
        return len(self.files)


def build():
    return Panel(ARM_V2), Panel(ARM_V3)


def compose_frame(k, L, R):
    """Composed frame for index k (0-based). Each side holds its last frame once its own clip has ended."""
    fl = min(k, L.n() - 1) + 1
    fr = min(k, R.n() - 1) + 1
    A = Image.open(os.path.join(L.dir, L.files[fl - 1])).convert("RGB")
    B = Image.open(os.path.join(R.dir, R.files[fr - 1])).convert("RGB")
    cfg = C.CLIPS[MACHINE]
    liftL = float(L.Z["lift"][fl - 1])
    liftR = float(R.Z["lift"][fr - 1])
    C.draw_panel(A, L.mk, L.names, C.rings_for(MACHINE, L.Z, L.names, fl, L.mk), fl, LABEL_L, VERDICT_L, True,
                 cfg["ring_text"], None, liftL)
    C.draw_panel(B, R.mk, R.names, C.rings_for(MACHINE, R.Z, R.names, fr, R.mk), fr, LABEL_R, VERDICT_R, False,
                 cfg["ring_text"], None, liftR)
    canvas = Image.new("RGB", COMPOSED, (18, 18, 20))
    canvas.paste(A, (0, TOP))
    canvas.paste(B, (W, TOP))
    d = ImageDraw.Draw(canvas)
    d.text((20, 12), TITLE, font=C.f_big, fill=(255, 255, 255))
    d.text((20, 50), HEADER, font=C.f_small, fill=(190, 190, 190))
    d.line([(W, TOP), (W, TOP + H)], fill=(18, 18, 20), width=4)
    d.text((20, TOP + H + 12), VERDICT_L, font=C.f_mid, fill=RED)
    d.text((W + 20, TOP + H + 12), VERDICT_R, font=C.f_mid, fill=GREEN)
    d.text((20, TOP + H + 42), FOOTER, font=C.f_small, fill=GREY)
    return canvas


def ffmpeg_exe():
    return imageio_ffmpeg.get_ffmpeg_exe()


def write_mp4(path, indices, L, R):
    """Stream composed frames to H.264 (yuv420p, CRF 23). Never holds the clip in memory."""
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{COMPOSED[0]}x{COMPOSED[1]}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in indices:
        p.stdin.write(compose_frame(k, L, R).tobytes())
    p.stdin.close()
    assert p.wait() == 0, "ffmpeg failed"


def write_gif(path, indices, L, R, width=800):
    """Loop GIF at 12 fps: every second composed frame of the window (24 fps source), 64-colour palette, then gifsicle
    lossy 100 to keep the file under 6 MB (the route used for the README loops)."""
    raw = path + ".raw.gif"
    vf = (f"scale={width}:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=64:stats_mode=diff[p];"
          f"[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle")
    cmd = [ffmpeg_exe(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{COMPOSED[0]}x{COMPOSED[1]}",
           "-r", "12", "-i", "-", "-vf", vf, "-loop", "0", raw]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in indices:
        p.stdin.write(compose_frame(k, L, R).tobytes())
    p.stdin.close()
    assert p.wait() == 0, "ffmpeg (gif) failed"
    subprocess.run(["gifsicle", "-O3", "--lossy=100", raw, "-o", path], check=True)
    os.remove(raw)


def gif_window(L):
    """6 s (144 composed frames, every second one kept) centred on the v2 lift reaching zero (3 tau)."""
    tau = (18.0 / 9.81) ** 0.5
    t_zero = 3.0 * tau
    k_zero = int(np.argmin(np.abs(L.times - t_zero)))
    k0 = max(0, k_zero - 72)
    return list(range(k0, k0 + 144, 2)), k_zero, k0


if __name__ == "__main__":
    L, R = build()
    n_all = max(L.n(), R.n())
    if "--test" in sys.argv:
        i = sys.argv.index("--test")
        N, out = int(sys.argv[i + 1]), sys.argv[i + 2]
        os.makedirs(out, exist_ok=True)
        write_mp4(os.path.join(out, "test_artefact.mp4"), range(N), L, R)
        win, _, _ = gif_window(L)
        write_gif(os.path.join(out, "test_artefact.gif"), win[: max(1, N // 2)], L, R)
        print("test wrote", out, "frames", N)
        sys.exit(0)
    assert L.n() == 305 and R.n() == 211, (L.n(), R.n())     # full v2 panel and full v3b panel must exist
    os.makedirs(REPO_MEDIA, exist_ok=True)
    write_mp4(os.path.join(REPO_MEDIA, "fighter_lift_artefact.mp4"), range(n_all), L, R)
    win, k_zero, k0 = gif_window(L)
    write_gif(os.path.join(REPO_MEDIA, "fighter_artefact.gif"), win, L, R)
    print("wrote MP4", n_all, "frames; GIF window k0", k0, "lift zero at k", k_zero,
          "t_zero", round(float(L.times[k_zero]), 3), "s")
