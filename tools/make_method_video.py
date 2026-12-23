"""Render media/method.mp4 from the stored audit poses. Needs a Menagerie checkout (see quadruped_audit.py).

    python tools/make_method_video.py --menagerie scratch/menagerie --out media/method.mp4
    python tools/make_method_video.py --menagerie scratch/menagerie --still 21.0 --out frame.png
    python tools/make_method_video.py --menagerie scratch/menagerie --triptych --out triptych.mp4
    python tools/make_method_video.py --menagerie scratch/menagerie --figures --out docs/figures
"""
import argparse
from functools import lru_cache
import heapq
import itertools
import json
import math
from pathlib import Path
import sys

import imageio_ffmpeg
import mujoco
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.quadruped_audit import RESULTS, ROBOTS, TOL, Pair  # noqa: E402

W, H, FPS = 1920, 1080, 30
BG, INK, DIM = (13, 27, 40), (240, 244, 247), (150, 167, 180)
FRONT, REAR, GOOD, BAD = (92, 176, 255), (226, 130, 255), (94, 227, 190), (255, 112, 92)
FONTS = ("/System/Library/Fonts/Helvetica.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
ROWS = [r for r in json.loads(RESULTS.read_text()) if r["side"] == "left"]
HERO = 3                                                        # Spot


@lru_cache
def font(size, bold=False):
    path = next(p for p in FONTS if Path(p).exists())
    return ImageFont.truetype(path, size, index=1 if bold and path.endswith("ttc") else 0)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Stage:
    """One robot on a plain backdrop, with the two tested legs tinted."""

    def __init__(self, root, index, width, height):
        robot, self.row = ROBOTS[index], ROWS[index]
        spec = mujoco.MjSpec.from_file(str(Path(root) / robot.model))
        rgb = [c / 255 for c in BG]
        spec.add_texture(name="backdrop", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, width=64, height=384,
                         builtin=mujoco.mjtBuiltin.mjBUILTIN_FLAT, rgb1=rgb, rgb2=rgb)
        spec.worldbody.add_light(pos=[1, 3, 4], dir=[-.25, -.7, -1], type=mujoco.mjtLightType.mjLIGHT_DIRECTIONAL,
                                 diffuse=[.55, .55, .55], specular=[.2, .2, .2], castshadow=False)
        v = getattr(spec.visual, "global_", None) or getattr(spec.visual, "global")
        v.offwidth, v.offheight = width, height
        spec.visual.quality.offsamples = 8
        spec.visual.headlight.ambient[:] = [.42] * 3
        spec.visual.headlight.diffuse[:] = [.45] * 3
        m = self.model = spec.compile()
        stand = np.zeros(m.nq)
        root_pose = m.key_qpos[0][:7] if m.nkey else [0, 0, 0.28, 1, 0, 0, 0]
        stand[:7], stand[7:19] = root_pose, robot.stand
        self.pair = Pair(m, stand, *robot.pair("left"))
        self.stand, self.worst = self.pair.stand, np.array(self.row["worst"]["pose_rad"])
        if "barkour" in robot.model:                            # its CAD colours would hide the tint
            m.geom_matid[:] = -1
            m.geom_rgba[:, :3] = .62
        for leg, colour in zip((0, 1), (FRONT, REAR)):
            hip = m.jnt_bodyid[self.pair.joints[2 * leg]]
            for g in range(m.ngeom):
                if self.pair._below(g, hip):
                    m.geom_matid[g] = -1
                    m.geom_rgba[g] = [*(c / 255 for c in colour), 1]
        self.renderer = mujoco.Renderer(m, height, width)
        self.cam, self.opt = mujoco.MjvCamera(), mujoco.MjvOption()
        self.opt.geomgroup[:] = [1, 1, 1, 0, 0, 0]
        self.size = width, height
        self.data = self.pair.data
        self.pair.pose(self.stand)
        hips = self.data.xanchor[[self.pair.joints[0], self.pair.joints[2]]]
        self.centre, self.length = hips.mean(0), np.linalg.norm(hips[0] - hips[1])

    def see_through(self, alpha):
        """Fade the rear leg so that a front foot inside it stays visible."""
        for g in range(self.model.ngeom):
            if self.pair._below(g, self.model.jnt_bodyid[self.pair.joints[2]]):
                self.model.geom_rgba[g, 3] = alpha

    def contact(self, q):
        self.pair.pose(q)
        a, b = min(self.pair.cross, key=lambda p: self.pair.gap(*p))
        ends = np.zeros(6)
        gap = mujoco.mj_geomDistance(self.model, self.data, a, b, 10, ends)
        return gap, (ends[:3] + ends[3:]) / 2

    def shot(self, q, zoom=1.0, focus=None, blend=0.0, azimuth=-90, elevation=-7, drop=0.2):
        self.pair.data.qpos[self.pair.adr] = q
        mujoco.mj_forward(self.model, self.data)
        look = self.centre - [0, 0, drop * self.length]
        self.cam.lookat = look if focus is None else (1 - blend) * look + blend * np.asarray(focus)
        self.cam.distance, self.cam.azimuth, self.cam.elevation = 3.3 * self.length / zoom, azimuth, elevation
        self.renderer.update_scene(self.data, self.cam, self.opt)
        return Image.fromarray(self.renderer.render())

    def project(self, point):
        a, b = self.renderer.scene.camera
        pos, f, up = (np.array(a.pos) + b.pos) / 2, np.array(a.forward), np.array(a.up)
        right, r = np.cross(f, up), np.asarray(point) - (np.array(a.pos) + b.pos) / 2
        w, h = self.size
        scale = a.frustum_near / (r @ f) * (h / 2) / a.frustum_top
        return w / 2 + (r @ right) * scale, h / 2 - (r @ up) * scale


def text(d, xy, s, size, fill=INK, bold=False, anchor="la"):
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor)


def caption(d, title, sub=""):
    text(d, (110, 78), title, 60, bold=True)
    if sub:
        text(d, (110, 158), sub, 36, DIM)


def badge(d, x, y, s, colour):
    w = d.textlength(s, font=font(38, True))
    d.rounded_rectangle((x, y, x + w + 56, y + 70), 14, outline=colour, width=4)
    text(d, (x + 28, y + 35), s, 38, colour, True, "lm")


def ring(d, x, y, r, colour):
    d.ellipse((x - r, y - r, x + r, y + r), outline=colour, width=7)


def slice_cells(pair, box, steps):
    """The verifier on a two-hip slice with the knees at the standing pose. Returns the cells in the order visited."""
    rate = np.array([(*pair.reach[a], *pair.reach[b]) for a, b in pair.cross])
    order, log, count = itertools.count(), [], 0

    def look(c, h):
        pair.pose([c[0], pair.stand[1], c[1], pair.stand[3]])
        gaps = np.array([pair.gap(a, b) for a, b in pair.cross])
        clear = (gaps - rate[:, [0, 2]] @ h - TOL).min()
        return "hit" if gaps.min() <= 0 else "clear" if clear > 0 else "open"

    heap = [(0, next(order), box.mean(1), np.ptp(box, axis=1) / 2)]
    while heap and count < steps:
        depth, _, c, h = heapq.heappop(heap)
        state = look(c, h)
        log.append((c, h, state))
        count += 1
        if state != "clear" and depth < 12:
            axis = int(np.argmax(h))
            half = h.copy()
            half[axis] /= 2
            for sign in (-1, 1):
                child = c.copy()
                child[axis] += sign * half[axis]
                heapq.heappush(heap, (depth + 1, next(order), child, half))
    return log


class Film:
    def __init__(self, root):
        self.hero = Stage(root, HERO, W, H)
        self.six = [Stage(root, i, 580, 400) for i in range(6)]
        self.panel = Stage(root, HERO, 900, 720)
        p = self.panel.pair
        self.box = p.range[[0, 2]]
        self.cells = slice_cells(p, self.box, 9000)
        self.scenes = [(5, self.title), (7, self.front), (7, self.rear), (10, self.both), (10, self.robots),
                       (8, self.question), (13, self.method), (12, self.repair), (6, self.end)]
        self.seconds = sum(s for s, _ in self.scenes)
        self.tiles, self.tile_marks = [], []
        for s in self.six:
            s.see_through(0.45)
            self.tiles.append(s.shot(s.worst, 1.3))
            self.tile_marks.append(s.project(s.contact(s.worst)[1]))

    def frame(self, t):
        for seconds, scene in self.scenes:
            if t < seconds or scene == self.end:
                return scene(min(t, seconds), seconds)
            t -= seconds

    def title(self, t, n):
        im = self.hero.shot(self.hero.stand, 0.98 + 0.01 * t)
        d = ImageDraw.Draw(im)
        caption(d, "Each leg passes its collision test.", "Can the legs still hit each other?")
        text(d, (110, H - 80), "Boston Dynamics Spot, public simulation model (MuJoCo Menagerie)", 28, DIM)
        return im

    def alone(self, t, leg, name, colour):
        s = self.hero
        q = s.stand.copy()
        q[2 * leg:2 * leg + 2] += ease(t / 3) * (s.worst - s.stand)[2 * leg:2 * leg + 2]
        gap = 1000 * s.pair.clearance(q, s.pair.alone[leg])
        im = s.shot(q, 1.0)
        d = ImageDraw.Draw(im)
        caption(d, f"Check {leg + 1}: the {name} leg alone", "Everything else stands still.")
        d.ellipse((110, 236, 136, 262), fill=colour)
        text(d, (152, 249), f"{name} leg", 32, colour, anchor="lm")
        text(d, (110, H - 210), f"gap at this pose  {gap:.0f} mm", 40)
        if t > 3.3:
            badge(d, 110, H - 140, "PASS", GOOD)
        return im

    def front(self, t, n):
        return self.alone(t, 0, "front", FRONT)

    def rear(self, t, n):
        return self.alone(t, 1, "rear", REAR)

    def both(self, t, n):
        s = self.hero
        q = s.stand + ease(t / 3.5) * (s.worst - s.stand)
        gap, touch = s.contact(q)
        _, where = s.contact(s.worst)                           # the camera zooms towards the final contact
        k = ease((t - 4) / 2)
        s.see_through(1 - 0.6 * k)
        im = s.shot(q, 1.0 + 1.1 * k, where, 0.75 * k)
        s.see_through(1)
        d = ImageDraw.Draw(im)
        caption(d, "Now both legs, in the same two poses", "Each pose passed by itself.")
        if gap < 0:
            ring(d, *s.project(touch), 60 + 45 * k, BAD)
            depth = f"  {-1000 * gap:.0f} mm" if t >= 3.5 else ""   # only the scored pose gets a number
            text(d, (110, H - 210), "overlap" + depth, 40, BAD, True)
            if t > 3.5:
                badge(d, 110, H - 140, "FAIL", BAD)
        return im

    def robots(self, t, n):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        caption(d, "The same failure in all six models we tested",
                "Left side: of 20,000 pose pairs that pass alone, the share that collide together")
        for i, (tile, mark, row) in enumerate(zip(self.tiles, self.tile_marks, ROWS)):
            if t < 0.5 + 0.45 * i:
                continue
            x, y = 60 + 600 * (i % 3), 225 + 415 * (i // 3)
            im.paste(tile.crop((0, 20, 580, 330)), (x, y))
            ring(d, x + mark[0], y + mark[1] - 20, 30, BAD)
            text(d, (x + 50, y + 325), row["robot"], 28, DIM)
            text(d, (x + 50, y + 360), f"{100 * row['full_range']['share']:.1f}%", 40, bold=True)
            text(d, (x + 185, y + 367), f"deepest sampled {row['full_range']['deepest_mm']:.0f} mm", 30, BAD)
        return im

    def question(self, t, n):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        caption(d, "Random samples can find a collision.", "They cannot show that there is none.")
        rng = np.random.default_rng(4)
        x0, y0, side = 610, 270, 700
        d.rectangle((x0, y0, x0 + side, y0 + side), outline=DIM, width=3)
        for x, y in rng.uniform(14, side - 14, (int(140 * ease(t / 4)), 2)):
            if math.hypot(x - 530, y - 190) > 62:
                d.ellipse((x0 + x - 6, y0 + y - 6, x0 + x + 6, y0 + y + 6), fill=GOOD)
        if t > 4.3:
            ring(d, x0 + 530, y0 + 190, 52, BAD)
            text(d, (x0 + side + 40, y0 + 190), "missed?", 40, BAD, True, "lm")
        text(d, (x0, y0 + side + 24), "Illustration: every dot is one pose of both legs", 28, DIM)
        return im

    def method(self, t, n):
        s = self.panel
        shown = max(1, int(len(self.cells) * ease((t - 4.5) / 6.5) ** 2.2)) if t > 4.5 else 1 + int(t > 2.8) * 2
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        caption(d, "Check whole boxes of poses, not single poses")
        x0, y0, side = 1080, 215, 700
        low, span = self.box[:, 0], np.ptp(self.box, axis=1)
        fill = {"clear": (38, 112, 100), "hit": (142, 58, 52), "open": (70, 82, 94)}
        for c, h, state in self.cells[:shown]:
            u, v = (c - h - low) / span * side, (c + h - low) / span * side
            box = (x0 + u[0], y0 + side - v[1], x0 + v[0], y0 + side - u[1])
            wide = box[2] - box[0] > 9
            d.rectangle(box, fill=fill[state], outline=BG if wide else None, width=1)
        d.rectangle((x0, y0, x0 + side, y0 + side), outline=DIM, width=2)
        text(d, (x0 + side / 2, y0 + side + 14), "front hip angle", 28, FRONT, anchor="ma")
        label = Image.new("RGB", (240, 40), BG)
        text(ImageDraw.Draw(label), (120, 20), "rear hip angle", 28, REAR, anchor="mm")
        im.paste(label.rotate(90, expand=True), (x0 - 52, y0 + side // 2 - 120))
        for i, (key, name) in enumerate((("clear", "whole box clear"), ("hit", "collision at centre"), ("open", "split further"))):
            x = x0 - 60 + 290 * i
            d.rectangle((x, 995, x + 26, 1021), fill=fill[key])
            text(d, (x + 38, 1008), name, 27, DIM, anchor="lm")
        lines = (("1  Measure the gap at the box centre.", 0.4), ("2  Subtract the most that both legs", 1.6),
                 ("    could close it inside the box.", 1.6), ("3  Still positive? The whole box is clear.", 2.9),
                 ("    If not, split it and repeat.", 4.0))
        for i, (line, start) in enumerate(lines):
            if t > start:
                text(d, (110, 300 + 68 * i), line, 42)
        if t > 5:
            text(d, (110, 720), "Shown: two hip angles, knees fixed.", 32, DIM)
            text(d, (110, 766), "The real check covers hips and knees together.", 32, DIM)
        return im

    def repair(self, t, n):
        s, row = self.hero, ROWS[HERO]
        low = row["shrink_all"]["paired"]["s"][0]
        box = s.pair.box(low)
        centre, half = box.mean(1), np.ptp(box, axis=1) / 2
        w = 2 * math.pi * t / 6
        q = centre + half * np.array([math.sin(w), math.cos(1.7 * w), -math.sin(1.3 * w), math.sin(2.1 * w)])
        im = s.shot(q, 0.92, drop=0.48)
        d = ImageDraw.Draw(im)
        caption(d, "Shrink the limits until every box is clear", "Spot, left side, hips and knees shrunk together. This repair gives up most of the motion.")
        full = float(np.ptp(row["range_deg"][0]))
        bars = (("Original hip range", full, DIM, 0.6),
                ("Verified, one leg at a time", row["shrink_all"]["alone"]["hip_span_deg"][0], REAR, 2.0),
                ("Verified, both legs together", row["shrink_all"]["paired"]["hip_span_deg"][0], GOOD, 3.4),
                ("Same, shrinking only the hips", row["shrink_hips"]["paired"]["hip_span_deg"][0], BAD, 5.6))
        for i, (name, value, colour, start) in enumerate(bars):
            if t > start:
                y = 800 + 66 * i
                text(d, (110, y), name, 34, anchor="lm")
                d.rectangle((640, y - 16, 640 + 900 * value / full * ease((t - start) / 0.8), y + 16), fill=colour)
                text(d, (660 + 900 * value / full, y), f"{value:.0f}°", 36, INK, True, "lm")
        return im

    def end(self, t, n):
        im = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(im)
        text(d, (110, 330), "Check legs in pairs, not one at a time.", 72, bold=True)
        text(d, (110, 460), "Six public models, front and rear leg on one side, hips and knees moving.", 38, DIM)
        text(d, (110, 516), "Geometry only: no walking, no controllers, no hardware.", 38, DIM)
        text(d, (110, 640), "derived-not-guessed", 44, GOOD, True)
        text(d, (110, 704), "Code, protocol and results are in the repository.", 36)
        text(d, (110, H - 80), "Robot models: MuJoCo Menagerie (BSD-3-Clause, Apache-2.0)", 28, DIM)
        return im


def write(path, frames, size):
    writer = imageio_ffmpeg.write_frames(str(path), size, fps=FPS, codec="libx264", macro_block_size=4,
                                         output_params=["-crf", "20", "-preset", "slow", "-movflags", "+faststart"])
    writer.send(None)
    for frame in frames:
        writer.send(np.asarray(frame).tobytes())
    writer.close()


def figure_six(film):
    """The six models at their deepest sampled poses, in two columns that stay readable on a narrow page."""
    im = Image.new("RGB", (1240, 1330), BG)
    d = ImageDraw.Draw(im)
    for i, (tile, mark, row) in enumerate(zip(film.tiles, film.tile_marks, ROWS)):
        x, y = 30 + 600 * (i % 2), 20 + 435 * (i // 2)
        im.paste(tile.crop((0, 20, 580, 320)), (x, y))
        ring(d, x + mark[0], y + mark[1] - 20, 34, BAD)
        text(d, (x + 30, y + 300), row["robot"], 34, bold=True)
        text(d, (x + 30, y + 344), f"{100 * row['full_range']['share']:.1f}% collide", 34)
        text(d, (x + 275, y + 344), f"deepest {row['full_range']['deepest_mm']:.0f} mm", 34, BAD)
    return im


def figure_box(film):
    """The box map alone, with labels large enough for a narrow page. Collisions are hatched as well as red."""
    im = Image.new("RGB", (1240, 1130), BG)
    x0, y0, side = 200, 40, 900
    d = ImageDraw.Draw(im)
    low, span = film.box[:, 0], np.ptp(film.box, axis=1)
    fill = {"clear": (38, 112, 100), "hit": (142, 58, 52), "open": (70, 82, 94)}
    mask = Image.new("L", im.size)
    m = ImageDraw.Draw(mask)
    for c, h, state in film.cells:
        u, v = (c - h - low) / span * side, (c + h - low) / span * side
        box = (x0 + u[0], y0 + side - v[1], x0 + v[0], y0 + side - u[1])
        d.rectangle(box, fill=fill[state], outline=BG if box[2] - box[0] > 11 else None, width=1)
        m.rectangle(box, fill=255 if state == "hit" else 0)
    hatch = Image.new("RGB", im.size, fill["hit"])
    hd = ImageDraw.Draw(hatch)
    for k in range(-im.height, im.width, 22):
        hd.line((k, im.height, k + im.height, 0), fill=(222, 130, 116), width=3)
    im.paste(hatch, mask=mask)
    d.rectangle((x0, y0, x0 + side, y0 + side), outline=DIM, width=2)
    deg = np.degrees(film.box)
    for i, anchor in ((0, "la"), (1, "ra")):
        text(d, (x0 + side * i, y0 + side + 12), f"{deg[0, i]:.0f}°", 38, FRONT, anchor=anchor)
    text(d, (x0 + side / 2, y0 + side + 12), "front hip angle", 40, FRONT, anchor="ma")
    text(d, (x0 - 14, y0 + side), f"{deg[1, 0]:.0f}°", 38, REAR, anchor="rb")
    text(d, (x0 - 14, y0), f"{deg[1, 1]:.0f}°", 38, REAR, anchor="rt")
    label = Image.new("RGB", (340, 54), BG)
    text(ImageDraw.Draw(label), (170, 27), "rear hip angle", 40, REAR, anchor="mm")
    im.paste(label.rotate(90, expand=True), (x0 - 90, y0 + side // 2 - 170))
    for x, key, name in ((60, "clear", "whole box clear"), (450, "hit", "collision at centre"), (890, "open", "split further")):
        swatch = (x, 1050, x + 40, 1090)
        d.rectangle(swatch, fill=fill[key])
        if key == "hit":
            im.paste(hatch.crop(swatch), swatch[:2])
        text(d, (x + 54, 1070), name, 38, anchor="lm")
    return im


LOOP = 6.5                                                      # seconds; starts and ends on the finished picture


def triptych(root, t):
    """Front alone, rear alone, both: the whole finding in one picture."""
    global _panel
    try:
        s = _panel
    except NameError:
        s = _panel = Stage(root, HERO, 640, 480)
    im = Image.new("RGB", (W, 760), BG)
    d = ImageDraw.Draw(im)
    text(d, (50, 22), "Boston Dynamics Spot, public simulation model", 34, DIM)
    k = 1 - ease((t - 1.8) / 0.7) if t < 2.7 else ease((t - 2.7) / 2.0)
    for i, (name, legs) in enumerate((("Front leg alone", (0,)), ("Rear leg alone", (1,)), ("Both together", (0, 1)))):
        q = s.stand.copy()
        for leg in legs:
            q[2 * leg:2 * leg + 2] += k * (s.worst - s.stand)[2 * leg:2 * leg + 2]
        both = i == 2
        gap = 1000 * (s.contact(q)[0] if both else s.pair.clearance(q, s.pair.alone[legs[0]]))
        if both:
            s.see_through(1 - 0.55 * k)
        im.paste(s.shot(q, 1.25), (640 * i, 155))
        s.see_through(1)
        text(d, (640 * i + 50, 90), name, 48, bold=True)
        if both and gap < 0:
            x, y = s.project(s.contact(q)[1])
            ring(d, 640 * i + x, 155 + y, 42, BAD)
        if k == 1:
            badge(d, 640 * i + 50, 650, "FAIL" if gap < 0 else "PASS", BAD if gap < 0 else GOOD)
        if both and gap < 0 and k == 1:
            text(d, (640 * i + 50, 148), "front foot inside rear thigh", 34, BAD)
        number = f"{abs(gap):.0f} mm " if gap >= 0 or k == 1 else ""   # only the scored pose gets a depth
        text(d, (640 * i + 240, 685), number + ("overlap" if gap < 0 else "gap"), 42, BAD if gap < 0 else INK, anchor="lm")
        if i:
            d.line((640 * i, 90, 640 * i, 720), fill=(45, 62, 77), width=2)
    return im


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--menagerie", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--still", type=float, nargs="+", help="save frames at these times instead, stacked")
    parser.add_argument("--triptych", action="store_true", help="render the three-panel loop used in the README")
    parser.add_argument("--figures", action="store_true", help="write box_check.png and six_robots.png into --out")
    args = parser.parse_args()
    if args.triptych:
        return write(args.out, (triptych(args.menagerie, i / FPS) for i in range(int(LOOP * FPS))), (W, 760))
    film = Film(args.menagerie)
    if args.figures:
        figure_box(film).save(args.out / "box_check.png", optimize=True)
        figure_six(film).save(args.out / "six_robots.png", optimize=True)
        return
    if args.still:
        frames = [film.frame(t).resize((W // 2, H // 2)) for t in args.still]
        sheet = Image.new("RGB", (W, H // 2 * math.ceil(len(frames) / 2)))
        for i, f in enumerate(frames):
            sheet.paste(f, (W // 2 * (i % 2), H // 2 * (i // 2)))
        sheet.save(args.out)
        return
    write(args.out, (film.frame(i / FPS) for i in range(film.seconds * FPS)), (W, H))
    print(f"{args.out}: {film.seconds} s")


if __name__ == "__main__":
    main()
