"""Factory test-hall set for the full-size lab clips (Blender, metres, z up). Imported by blend_render.py --set lab.
Everything the machine touches keeps the simulation's geometry: the hall floor is the sim's ground plane (z = 0); the
fighter's force plates sit flush in it; the rover's deck (top at h) and its five half-round bump bars (radius 0.03 L,
axes on the floor) are the sim's platform and logs; the dog's stand top is the sim's lifted torso support.
The fighter hangs from a constant-tension lift cable that runs through a slot in the spine to a fitting at the
airframe's centre of mass: the frozen test applies a vertical lift = weight there, then ramps it to zero; the cable top
is fixed above the pictured-pose centre of mass, so it stays within about 0.3 deg of vertical as the centre of mass
drifts (a few cm). At zero lift the line is released and reeled in.
"""
import math
import os
import bpy
import numpy as np
from mathutils import Vector

# tuning knobs (overridable from the environment for look tests)
LAB = {"bay": float(os.environ.get("LAB_BAY", 450.0)), "sun": float(os.environ.get("LAB_SUN", 8.0)),
       "sun_el": float(os.environ.get("LAB_SUN_EL", 14.0)),
       "haze": float(os.environ.get("LAB_HAZE", 0.003))}

# ---------------------------------------------------------------- materials
_mats = {}


def _new(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes.get("Principled BSDF")


def pbr(name, rgb, rough=0.5, metal=0.0, emit=None, strength=0.0):
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    _mats[name] = m
    return m


def _coord(nt, kind="Object"):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    return tc.outputs[kind]


def concrete(name="floor"):
    """Sealed concrete slab: mottled grey, 6 m saw-cut joints, patchy gloss."""
    m, nt, b = _new(name); L = nt.links
    co = _coord(nt)
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.18; n1.inputs["Detail"].default_value = 10
    L.new(co, n1.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeValToRGB")
    r1.color_ramp.elements[0].position = 0.35; r1.color_ramp.elements[0].color = (0.20, 0.205, 0.205, 1)
    r1.color_ramp.elements[1].position = 0.70; r1.color_ramp.elements[1].color = (0.36, 0.355, 0.34, 1)
    L.new(n1.outputs["Fac"], r1.inputs["Fac"])
    br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0; br.squash = 1.0
    br.inputs["Scale"].default_value = 1 / 6.0; br.inputs["Mortar Size"].default_value = 0.0035
    br.inputs["Brick Width"].default_value = 1.0; br.inputs["Row Height"].default_value = 1.0
    br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (1, 1, 1, 1)
    br.inputs["Mortar"].default_value = (0.25, 0.25, 0.25, 1)
    L.new(co, br.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    L.new(r1.outputs["Color"], mix.inputs["A"]); L.new(br.outputs["Color"], mix.inputs["B"])
    L.new(mix.outputs["Result"], b.inputs["Base Color"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 0.6; n2.inputs["Detail"].default_value = 6
    L.new(co, n2.inputs["Vector"])
    r2 = nt.nodes.new("ShaderNodeMapRange"); r2.inputs["From Min"].default_value = 0.35; r2.inputs["From Max"].default_value = 0.7
    r2.inputs["To Min"].default_value = 0.18; r2.inputs["To Max"].default_value = 0.55
    L.new(n2.outputs["Fac"], r2.inputs["Value"]); L.new(r2.outputs["Result"], b.inputs["Roughness"])
    n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 40; L.new(co, n3.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.04
    L.new(n3.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def hazard(name, width=0.25, rough=0.45, colours=((0.85, 0.62, 0.03), (0.02, 0.02, 0.02))):
    """Diagonal hazard stripes (object space)."""
    m, nt, b = _new(name); L = nt.links
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(_coord(nt), sep.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    L.new(sep.outputs["X"], add.inputs[0]); L.new(sep.outputs["Y"], add.inputs[1])
    add2 = nt.nodes.new("ShaderNodeMath"); add2.operation = "ADD"
    L.new(add.outputs[0], add2.inputs[0]); L.new(sep.outputs["Z"], add2.inputs[1])
    div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = 2 * width
    L.new(add2.outputs[0], div.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(div.outputs[0], fr.inputs[0])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.5
    L.new(fr.outputs[0], gt.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*colours[0], 1); mix.inputs["B"].default_value = (*colours[1], 1)
    L.new(gt.outputs[0], mix.inputs["Factor"]); L.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def bands(name, step=0.1, colours=((0.92, 0.92, 0.9), (0.02, 0.02, 0.02)), red_every=5):
    """Measuring-pole bands along object Z: step-metre black/white, every red_every-th band red."""
    m, nt, b = _new(name); L = nt.links
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(_coord(nt), sep.inputs["Vector"])
    div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"; div.inputs[1].default_value = step
    L.new(sep.outputs["Z"], div.inputs[0])
    fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "FLOOR"; L.new(div.outputs[0], fl.inputs[0])
    md = nt.nodes.new("ShaderNodeMath"); md.operation = "MODULO"; md.inputs[1].default_value = 2.0; L.new(fl.outputs[0], md.inputs[0])
    md5 = nt.nodes.new("ShaderNodeMath"); md5.operation = "MODULO"; md5.inputs[1].default_value = float(red_every * 2)
    L.new(fl.outputs[0], md5.inputs[0])
    isred = nt.nodes.new("ShaderNodeMath"); isred.operation = "COMPARE"; isred.inputs[1].default_value = float(red_every * 2 - 1)
    isred.inputs[2].default_value = 0.5; L.new(md5.outputs[0], isred.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*colours[0], 1); mix.inputs["B"].default_value = (*colours[1], 1)
    L.new(md.outputs[0], mix.inputs["Factor"])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"; mix2.inputs["B"].default_value = (0.75, 0.04, 0.03, 1)
    L.new(mix.outputs["Result"], mix2.inputs["A"]); L.new(isred.outputs[0], mix2.inputs["Factor"])
    L.new(mix2.outputs["Result"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.4
    return m


def ribbed(name, rgb=(0.50, 0.53, 0.55), pitch=0.25):
    """Insulated sandwich wall panel: vertical ribs as bump, slight metal."""
    m, nt, b = _new(name); L = nt.links
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "X"
    w.inputs["Scale"].default_value = 1.0 / pitch; w.inputs["Distortion"].default_value = 0.0
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); comb = nt.nodes.new("ShaderNodeCombineXYZ")
    co = _coord(nt); L.new(co, sep.inputs["Vector"])
    addxy = nt.nodes.new("ShaderNodeMath"); addxy.operation = "ADD"
    L.new(sep.outputs["X"], addxy.inputs[0]); L.new(sep.outputs["Y"], addxy.inputs[1])
    L.new(addxy.outputs[0], comb.inputs["X"]); L.new(comb.outputs["Vector"], w.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(w.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.3; L.new(co, n.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*[c * 0.85 for c in rgb], 1); r.color_ramp.elements[1].color = (*rgb, 1)
    L.new(n.outputs["Fac"], r.inputs["Fac"]); L.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.45; b.inputs["Metallic"].default_value = 0.25
    return m


def screen(name, rgb=(0.1, 0.5, 0.9)):
    """Monitor face: dark panel with a few emissive trace lines."""
    m, nt, b = _new(name); L = nt.links
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.bands_direction = "Z"
    w.inputs["Scale"].default_value = 9.0; w.inputs["Distortion"].default_value = 6.0; w.inputs["Detail"].default_value = 1.0
    L.new(_coord(nt, "Generated"), w.inputs["Vector"])
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"
    r.color_ramp.elements[0].color = (0.01, 0.02, 0.03, 1); r.color_ramp.elements[1].position = 0.93
    r.color_ramp.elements[1].color = (*rgb, 1)
    L.new(w.outputs["Fac"], r.inputs["Fac"])
    L.new(r.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 6.0
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1); b.inputs["Roughness"].default_value = 0.15
    return m


# ---------------------------------------------------------------- geometry helpers
COLL = None


def _link(o):
    for c in o.users_collection:
        c.objects.unlink(o)
    COLL.objects.link(o)
    return o


def box(name, size, loc, material, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    sx, sy, sz = (s / 2 for s in size)
    v = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    me.from_pydata(v, [], f); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = rot
    me.materials.append(material)
    COLL.objects.link(o)
    return o


def cyl(name, r, depth, loc, material, rot=(0, 0, 0), verts=32, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(material)
    if smooth:
        o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    return _link(o)


def rod(name, a, b, r, material, verts=12):
    """Cylinder from point a to point b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    o = cyl(name, r, d.length, (a + b) / 2, material, verts=verts)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def ibeam(name, a, b, h, w, material, depth_axis="x"):
    """Axis-aligned I-section from a to b: depth h along depth_axis, flange width w along the remaining axis."""
    a, b = Vector(a), Vector(b); c = (a + b) / 2; d = b - a
    ax = int(np.argmax(np.abs(d))); length = abs(d[ax])
    da = "xyz".index(depth_axis); fa = 3 - ax - da
    tf, tw = max(0.02, 0.06 * h), max(0.015, 0.04 * h)
    def sz(dep, fl):
        s = [0, 0, 0]; s[ax] = length; s[da] = dep; s[fa] = fl; return s
    out = [box(name + "_web", sz(h - 2 * tf, tw), c, material)]
    for k, sgn in enumerate((-1, 1)):
        p = c.copy(); p[da] += sgn * (h - tf) / 2
        out.append(box(f"{name}_f{k}", sz(tf, w), p, material))
    return out


def text(name, body, loc, size, material, rot=(0, 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = body; cu.size = size; cu.align_x = align; cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu); o.location = loc; o.rotation_euler = rot
    cu.materials.append(material); COLL.objects.link(o)
    return o


def area(name, loc, size, energy, rot=(0, 0, 0), colour=(1, 1, 1), shape="RECTANGLE", size_y=None, spread=None):
    li = bpy.data.lights.new(name, "AREA"); li.shape = shape; li.size = size; li.size_y = size_y or size
    li.energy = energy; li.color = colour
    if spread is not None:
        li.spread = math.radians(spread)
    o = bpy.data.objects.new(name, li); o.location = loc; o.rotation_euler = rot
    COLL.objects.link(o)
    return o


def aim(o, target):
    d = Vector(target) - o.location
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("-Z", "Y")


# ---------------------------------------------------------------- hall
def hall(x0, x1, y0, y1, H, door=None, windows="y1", lights_rows=3, light_power=9000.0, bay=8.0):
    """Closed steel-frame test hall. door = (wall, centre, width, height) opening onto a bright apron."""
    M = {"floor": concrete(), "wall": ribbed("wallpanel"), "steel": pbr("steel_blue", (0.12, 0.17, 0.22), 0.45, 0.6),
         "roof": pbr("roof", (0.10, 0.10, 0.11), 0.8), "lamp": pbr("lamp", (1, 1, 1), 0.3, 0, (1.0, 0.96, 0.9), 40.0),
         "lamphouse": pbr("lamphouse", (0.55, 0.56, 0.58), 0.35, 0.8),
         "window": pbr("window", (0.8, 0.85, 0.9), 0.1, 0, (0.75, 0.85, 1.0), 6.0),
         "skirt": pbr("skirt", (0.85, 0.62, 0.03), 0.5)}
    W, D = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    box("hall_floor", (W + 1, D + 1, 0.2), (cx, cy, -0.1), M["floor"])
    t = 0.25
    walls = {"x0": ((t, D, H), (x0 - t / 2, cy, H / 2)), "x1": ((t, D, H), (x1 + t / 2, cy, H / 2)),
             "y0": ((W, t, H), (cx, y0 - t / 2, H / 2)), "y1": ((W, t, H), (cx, y1 + t / 2, H / 2))}
    for k, (sz, loc) in walls.items():
        if door and door[0] == k:
            _, c, dw, dh = door
            along = 0 if k in ("y0", "y1") else 1
            lo, hi = (x0, x1) if along == 0 else (y0, y1)
            for i, (a, b) in enumerate(((lo, c - dw / 2), (c + dw / 2, hi))):
                s = list(sz); s[along] = b - a; p = list(loc); p[along] = (a + b) / 2
                box(f"wall_{k}_{i}", s, p, M["wall"])
            s = list(sz); s[along] = dw; s[2] = H - dh; p = list(loc); p[along] = c; p[2] = dh + (H - dh) / 2
            box(f"wall_{k}_lintel", s, p, M["wall"])
            # apron outside the door and an emissive sky backdrop (EEVEE world light is not occluded by the hall)
            out = 30.0
            sky = pbr("skywall", (0.6, 0.7, 0.85), 1.0, 0, (0.62, 0.72, 0.88), 1.1)
            if k in ("y0", "y1"):
                yy = (y1 + out) if k == "y1" else (y0 - out)
                box("skywall", (dw + 80, 0.2, 60), (c, yy, 20), sky).visible_shadow = False
            else:
                xx = (x1 + out) if k == "x1" else (x0 - out)
                box("skywall", (0.2, dw + 80, 60), (xx, c, 20), sky).visible_shadow = False
            if k == "y1":
                box("apron", (dw + 40, out, 0.2), (c, y1 + out / 2, -0.1), pbr("apron", (0.45, 0.44, 0.42), 0.8))
            elif k == "y0":
                box("apron", (dw + 40, out, 0.2), (c, y0 - out / 2, -0.1), pbr("apron", (0.45, 0.44, 0.42), 0.8))
            elif k == "x0":
                box("apron", (out, dw + 40, 0.2), (x0 - out / 2, c, -0.1), pbr("apron", (0.45, 0.44, 0.42), 0.8))
            else:
                box("apron", (out, dw + 40, 0.2), (x1 + out / 2, c, -0.1), pbr("apron", (0.45, 0.44, 0.42), 0.8))
        else:
            box(f"wall_{k}", sz, loc, M["wall"])
        # yellow kick strip along the wall foot
    for k, (sz, loc) in walls.items():
        s = list(sz); s[2] = 1.0; p = list(loc); p[2] = 0.5
        if k in ("x0", "x1"):
            p[0] += (0.02 if k == "x0" else -0.02)
        else:
            p[1] += (0.02 if k == "y0" else -0.02)
        if door and door[0] == k:
            continue
        box(f"kick_{k}", s, p, M["skirt"])
    box("roof", (W + 1, D + 1, 0.3), (cx, cy, H + 0.15), M["roof"])
    if LAB["haze"] > 0:
        hm = bpy.data.materials.new("haze"); hm.use_nodes = True; nt = hm.node_tree
        nt.nodes.remove(nt.nodes["Principled BSDF"])
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = LAB["haze"]; vol.inputs["Anisotropy"].default_value = 0.5
        vol.inputs["Color"].default_value = (0.9, 0.9, 0.92, 1)
        nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
        hz = box("haze", (W - 0.1, D - 0.1, H - 0.1), (cx, cy, H / 2), hm); hz.visible_shadow = False
    # columns along the long walls (y direction is long if D > W)
    long_y = D >= W
    n = int((D if long_y else W) // bay)
    for i in range(n + 1):
        u = (y0 if long_y else x0) + i * (D if long_y else W) / n
        for side in (0, 1):
            if long_y:
                x = x0 + 0.35 if side == 0 else x1 - 0.35
                ibeam(f"col{i}_{side}", (x, u, 0), (x, u, H - 0.3), 0.6, 0.35, M["steel"], "x")
            else:
                y = y0 + 0.35 if side == 0 else y1 - 0.35
                ibeam(f"col{i}_{side}", (u, y, 0), (u, y, H - 0.3), 0.6, 0.35, M["steel"], "y")
        # roof truss across the short span
        zb, zt = H - 2.2, H - 0.35
        if long_y:
            a, b = (x0, u), (x1, u)
            box(f"truss_b{i}", (W, 0.18, 0.18), (cx, u, zb), M["steel"]); box(f"truss_t{i}", (W, 0.18, 0.18), (cx, u, zt), M["steel"])
            k = 12
            for j in range(k):
                xa, xb = x0 + j * W / k, x0 + (j + 1) * W / k
                rod(f"truss_d{i}_{j}", (xa, u, zb if j % 2 == 0 else zt), (xb, u, zt if j % 2 == 0 else zb), 0.06, M["steel"], 8)
        else:
            box(f"truss_b{i}", (0.18, D, 0.18), (u, cy, zb), M["steel"]); box(f"truss_t{i}", (0.18, D, 0.18), (u, cy, zt), M["steel"])
            k = 12
            for j in range(k):
                ya, yb = y0 + j * D / k, y0 + (j + 1) * D / k
                rod(f"truss_d{i}_{j}", (u, ya, zb if j % 2 == 0 else zt), (u, yb, zt if j % 2 == 0 else zb), 0.06, M["steel"], 8)
    # high-bay lamps: light_power is per lamp for 164 m2 of floor per lamp, scaled so every hall gets the same floor light
    zl = H - 2.6
    light_power = light_power * (W * D / (n * lights_rows)) / 164.0
    for i in range(n):
        u = (y0 if long_y else x0) + (i + 0.5) * (D if long_y else W) / n
        for r in range(lights_rows):
            v = (x0 if long_y else y0) + (r + 0.5) * (W if long_y else D) / lights_rows
            p = (v, u, zl) if long_y else (u, v, zl)
            cyl(f"lamph{i}_{r}", 0.32, 0.35, (p[0], p[1], p[2] + 0.2), M["lamphouse"], verts=24)
            cyl(f"lamp{i}_{r}", 0.28, 0.02, p, M["lamp"], verts=24)
            li = area(f"bay{i}_{r}", (p[0], p[1], p[2] - 0.05), 1.2, light_power, colour=(1.0, 0.95, 0.88), shape="DISK", spread=150)
            li.data.use_shadow = False
    # clerestory windows high on one long wall
    if windows:
        nw = int((D if windows in ("x0", "x1") else W) // 6)
        for i in range(nw):
            if windows in ("x0", "x1"):
                y = y0 + (i + 0.5) * D / nw; x = x0 + 0.02 if windows == "x0" else x1 - 0.02
                box(f"win{i}", (0.05, 4.0, 1.6), (x, y, H - 3.4), M["window"])
            else:
                x = x0 + (i + 0.5) * W / nw; y = y0 + 0.02 if windows == "y0" else y1 - 0.02
                box(f"win{i}", (4.0, 0.05, 1.6), (x, y, H - 3.4), M["window"])
    return M


def world(sc, sky=(0.62, 0.70, 0.80), strength=0.12, haze=None, sun_rot=(52, 0, 150), sun_energy=4.0):
    haze = LAB["haze"] if haze is None else haze
    w = bpy.data.worlds.new("lab"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]; bg.inputs["Color"].default_value = (*sky, 1); bg.inputs["Strength"].default_value = strength
    # haze lives in a box inside the hall (hall()), not in the world: an infinite world volume extinguishes the sun
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); COLL.objects.link(sun)
    sun.data.energy = sun_energy; sun.data.color = (1.0, 0.92, 0.80); sun.data.angle = math.radians(1.5)
    sun.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    return sun


# ---------------------------------------------------------------- props
def barrier_line(name, pts, M, post_h=1.0, spacing=2.0):
    """Yellow/black posts with a red/white belt between them, along a polyline."""
    post = M.setdefault("post", hazard("post_paint", 0.08))
    base = M.setdefault("postbase", pbr("postbase", (0.05, 0.05, 0.05), 0.6))
    belt = M.setdefault("belt", hazard("belt", 0.15, colours=((0.8, 0.05, 0.04), (0.9, 0.9, 0.88))))
    prev = None
    k = 0
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, int((b - a).length // spacing))
        for i in range(n + 1):
            p = a + (b - a) * (i / n)
            if prev is not None and (p - prev).length < 1e-6:
                continue
            cyl(f"{name}_p{k}", 0.03, post_h, (p.x, p.y, post_h / 2), post, verts=12)
            cyl(f"{name}_b{k}", 0.17, 0.04, (p.x, p.y, 0.02), base, verts=16)
            if prev is not None:
                rod(f"{name}_belt{k}", (prev.x, prev.y, post_h - 0.08), (p.x, p.y, post_h - 0.08), 0.022, belt, 6)
            prev = p; k += 1


def light_stand(name, loc, target, M, power=1500.0, panel=(0.6, 0.6), colour=(1.0, 0.97, 0.92), h=2.6):
    """LED panel on a stand, aimed at target; carries a real area light."""
    blk = M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2))
    x, y, _ = loc
    for k in range(3):
        a = 2 * math.pi * k / 3
        rod(f"{name}_leg{k}", (x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), 0), (x, y, 0.9), 0.015, blk, 6)
    rod(f"{name}_mast", (x, y, 0.85), (x, y, h), 0.02, blk, 8)
    pan = box(f"{name}_panel", (panel[0], 0.06, panel[1]), (x, y, h + 0.1), blk)
    face = box(f"{name}_face", (panel[0] * 0.9, 0.005, panel[1] * 0.9), (0, 0, 0),
               M.setdefault("ledface", pbr("ledface", (1, 1, 1), 0.3, 0, (1.0, 0.97, 0.92), 25.0)))
    d = (Vector(target) - Vector((x, y, h + 0.1))).normalized()
    q = d.to_track_quat("-Y", "Z")
    pan.rotation_mode = "QUATERNION"; pan.rotation_quaternion = q
    face.rotation_mode = "QUATERNION"; face.rotation_quaternion = q
    face.location = Vector((x, y, h + 0.1)) + q @ Vector((0, -0.035, 0))
    li = area(f"{name}_light", tuple(Vector((x, y, h + 0.1)) + d * 0.08), panel[0], power, colour=colour, size_y=panel[1], spread=70)
    aim(li, target)
    return li


def tripod_camera(name, loc, target, M, h=1.5):
    blk = M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2))
    body = M.setdefault("cambody", pbr("cambody", (0.75, 0.76, 0.78), 0.35, 0.7))
    x, y, _ = loc
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        rod(f"{name}_leg{k}", (x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), 0), (x, y, h - 0.1), 0.014, blk, 6)
    d = (Vector(target) - Vector((x, y, h))).normalized()
    q = d.to_track_quat("Y", "Z")
    c = box(f"{name}_body", (0.16, 0.3, 0.16), (x, y, h), body); c.rotation_mode = "QUATERNION"; c.rotation_quaternion = q
    lens = cyl(f"{name}_lens", 0.055, 0.18, (0, 0, 0), blk, verts=20)
    lens.rotation_mode = "QUATERNION"; lens.rotation_quaternion = d.to_track_quat("Z", "Y")
    lens.location = Vector((x, y, h)) + d * 0.22


def daq_cart(name, loc, yaw, M):
    """Data-acquisition cart: steel trolley, two monitors, a rack box, a coil of cable."""
    st = M.setdefault("cartgrey", pbr("cartgrey", (0.25, 0.26, 0.27), 0.5, 0.6))
    blk = M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2))
    scr = M.setdefault("screen", screen("screen"))
    scr2 = M.setdefault("screen2", screen("screen2", (0.95, 0.55, 0.1)))
    x, y, _ = loc
    R = lambda dx, dy: (x + dx * math.cos(yaw) - dy * math.sin(yaw), y + dx * math.sin(yaw) + dy * math.cos(yaw))
    for z in (0.25, 0.85):
        box(f"{name}_shelf{z}", (1.1, 0.6, 0.03), (x, y, z), st, (0, 0, yaw))
    for dx in (-0.53, 0.53):
        for dy in (-0.27, 0.27):
            p = R(dx, dy); box(f"{name}_leg{dx}{dy}", (0.03, 0.03, 0.9), (p[0], p[1], 0.45), st, (0, 0, yaw))
            cyl(f"{name}_wheel{dx}{dy}", 0.05, 0.03, (p[0], p[1], 0.05), blk, (0, math.pi / 2, yaw), 12)
    box(f"{name}_rack", (0.5, 0.45, 0.35), (x, y, 0.45), blk, (0, 0, yaw))
    for i, (dx, m) in enumerate(((-0.27, scr), (0.27, scr2))):
        p = R(dx, 0.05)
        box(f"{name}_mon{i}", (0.52, 0.04, 0.34), (p[0], p[1], 1.12), blk, (math.radians(-8), 0, yaw))
        p2 = R(dx, 0.025)
        box(f"{name}_scr{i}", (0.48, 0.005, 0.30), (p2[0], p2[1], 1.12), m, (math.radians(-8), 0, yaw))
        box(f"{name}_monstand{i}", (0.06, 0.06, 0.18), (p[0], p[1] + 0.0, 0.95), blk, (0, 0, yaw))


def tool_chest(name, loc, yaw, M, rgb=(0.6, 0.05, 0.04)):
    red = M.setdefault("chest" + str(rgb), pbr("chest" + str(rgb), rgb, 0.35, 0.3))
    blk = M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2))
    x, y, _ = loc
    box(f"{name}_body", (1.2, 0.5, 1.0), (x, y, 0.55), red, (0, 0, yaw))
    for k in range(6):
        dx, dy = -0.26 * math.sin(yaw), 0.26 * math.cos(yaw)
        box(f"{name}_h{k}", (0.6, 0.02, 0.02), (x - dx, y - dy, 0.2 + k * 0.15), blk, (0, 0, yaw))
    for dx in (-0.5, 0.5):
        cyl(f"{name}_c{dx}", 0.05, 0.04, (x + dx * math.cos(yaw), y + dx * math.sin(yaw), 0.05), blk, (math.pi / 2, 0, yaw), 12)


def floor_cable(name, pts, M, r=0.012):
    blk = M.setdefault("cable", pbr("cable", (0.015, 0.015, 0.015), 0.55))
    for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        rod(f"{name}_{i}", (a[0], a[1], r), (b[0], b[1], r), r, blk, 6)


def floor_paint(name, size, loc, M, colour="yellow", rot=0.0):
    m = M.setdefault("paint_" + colour, pbr("paint_" + colour, {"yellow": (0.80, 0.58, 0.04), "white": (0.85, 0.85, 0.82),
                                                               "red": (0.6, 0.04, 0.03)}[colour], 0.35))
    return box(name, (size[0], size[1], 0.002), (loc[0], loc[1], 0.001), m, (0, 0, rot))


def rack(name, loc, yaw, M, length=6.0, h=4.5, levels=3):
    """Pallet racking with crates."""
    blue = M.setdefault("rackblue", pbr("rackblue", (0.05, 0.15, 0.45), 0.45, 0.4))
    orange = M.setdefault("rackorange", pbr("rackorange", (0.85, 0.35, 0.03), 0.45, 0.4))
    crate = M.setdefault("crate", pbr("crate", (0.45, 0.33, 0.2), 0.8))
    grey = M.setdefault("cartgrey", pbr("cartgrey", (0.25, 0.26, 0.27), 0.5, 0.6))
    x, y, _ = loc
    c, s = math.cos(yaw), math.sin(yaw)
    P = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    nb = int(length // 2.7)
    for i in range(nb + 1):
        u = -length / 2 + i * length / nb
        for v in (-0.5, 0.5):
            p = P(u, v); box(f"{name}_up{i}{v}", (0.09, 0.09, h), (p[0], p[1], h / 2), blue, (0, 0, yaw))
    for k in range(levels):
        z = 0.15 + k * h / levels
        for v in (-0.5, 0.5):
            p = P(0, v); box(f"{name}_beam{k}{v}", (length, 0.06, 0.12), (p[0], p[1], z + 0.1), orange, (0, 0, yaw))
        for i in range(nb):
            u = -length / 2 + (i + 0.5) * length / nb
            if (i + k) % 3 == 2:
                continue
            p = P(u, 0); hh = 0.6 + 0.35 * ((i * 7 + k * 3) % 4) / 3
            box(f"{name}_crate{k}{i}", (2.2, 0.95, hh), (p[0], p[1], z + 0.17 + hh / 2), crate if (i + k) % 2 else grey, (0, 0, yaw))


# ---------------------------------------------------------------- rig helpers
def ride(objs, arm, bone, name):
    """Join objs into one mesh that rides rigidly on an armature bone (same skinning as the hero)."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")
    mod = o.modifiers.new("rig", "ARMATURE"); mod.object = arm
    return o


def keyed_cable(name, top, bottoms, material, r=0.014):
    """Straight cable from a fixed point top to a moving point bottoms[f] (keyed every frame)."""
    me = bpy.data.meshes.new(name)
    n = 10
    v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for z in (0.0, 1.0) for k in range(n)]
    f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    me.from_pydata(v, [], f); me.update(); me.materials.append(material)
    o = bpy.data.objects.new(name, me); COLL.objects.link(o); o.rotation_mode = "QUATERNION"
    top = Vector(top)
    for fi, b in enumerate(bottoms):
        b = Vector(b); d = top - b
        o.location = b; o.rotation_quaternion = d.to_track_quat("Z", "Y"); o.scale = (1, 1, d.length)
        o.keyframe_insert("location", frame=fi + 1); o.keyframe_insert("rotation_quaternion", frame=fi + 1)
        o.keyframe_insert("scale", frame=fi + 1)
    return o


def lattice_tower(name, x, y, h, w, M):
    """Square lattice tower (four chords, horizontal ties every 1.5 m, alternating diagonals)."""
    yel = M["rig"]
    c = [(x - w / 2, y - w / 2), (x + w / 2, y - w / 2), (x + w / 2, y + w / 2), (x - w / 2, y + w / 2)]
    for i, (a, b) in enumerate(c):
        box(f"{name}_chord{i}", (0.16, 0.16, h), (a, b, h / 2), yel)
    n = int(h // 1.5)
    for k in range(n + 1):
        z = min(h - 0.1, 0.1 + k * 1.5)
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            rod(f"{name}_tie{k}_{i}", (a[0], a[1], z), (b[0], b[1], z), 0.045, yel, 8)
            if k < n:
                z2 = min(h - 0.1, z + 1.5)
                p, q = ((a, b) if k % 2 == 0 else (b, a))
                rod(f"{name}_dia{k}_{i}", (p[0], p[1], z), (q[0], q[1], z2), 0.035, yel, 8)
    box(f"{name}_foot", (w + 0.8, w + 0.8, 0.06), (x, y, 0.03), M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2)))


def force_plate(name, x, y, sx, sy, M):
    """Dynamometer plate set flush in the floor (top 0.5 mm proud), hazard-striped frame round it."""
    plate = M.setdefault("plate", pbr("plate", (0.55, 0.56, 0.58), 0.28, 1.0))
    box(f"{name}_top", (sx, sy, 0.02), (x, y, 0.0005 - 0.01), plate)
    hz = M.setdefault("hazfloor", hazard("hazfloor", 0.12))
    t = 0.12
    for i, (s, p) in enumerate((((sx + 2 * t, t), (x, y - sy / 2 - t / 2)), ((sx + 2 * t, t), (x, y + sy / 2 + t / 2)),
                                ((t, sy), (x - sx / 2 - t / 2, y)), ((t, sy), (x + sx / 2 + t / 2, y)))):
        box(f"{name}_haz{i}", (s[0], s[1], 0.002), (p[0], p[1], 0.001), hz)
    bolt = M.setdefault("bolt", pbr("bolt", (0.2, 0.2, 0.21), 0.4, 1.0))
    for i in (-1, 1):
        for j in (-1, 1):
            cyl(f"{name}_bolt{i}{j}", 0.03, 0.006, (x + i * (sx / 2 - 0.08), y + j * (sy / 2 - 0.08), 0.0015), bolt, verts=12)


# ---------------------------------------------------------------- per-machine sets
def build(machine, sc, ctx):
    """ctx: names, centres (scaled mesh frame), V (scaled verts), lab, mats, arm, course, cam, focus, nf."""
    global COLL
    COLL = sc.collection
    return {"stealth_fighter": fighter, "rover_truck": rover, "robot_dog": dog}[machine](sc, ctx)


def fighter(sc, ctx):
    V, lab, names, mats, course = ctx["V"], ctx["lab"], ctx["names"], ctx["mats"], ctx["course"]
    com = np.array(course["com"])
    sun = world(sc, sky=(0.55, 0.63, 0.75), sun_energy=LAB["sun"])
    M = hall(-30, 30, -34, 40, 16.0, door=("x0", 2.0, 30.0, 13.0), windows="y1", lights_rows=3, light_power=LAB["bay"])
    el = math.radians(LAB["sun_el"])   # low late-afternoon sun through the hangar door, across the aircraft
    sun.location = (-60, -6, 2 + 60 * math.tan(el)); aim(sun, (0, 0, 2))
    M["rig"] = pbr("rigyellow", (0.80, 0.55, 0.02), 0.45, 0.2)
    wheel = {n: V[lab == names.index(n)] for n in names if n.startswith("gwheel")}
    # force plates under the three wheels (top flush with the sim's ground plane)
    for n, P in wheel.items():
        c = P.mean(0); big = n != "gwheel0"
        force_plate(f"fp_{n}", c[0], c[1], 1.8 if big else 1.4, 1.8 if big else 1.4, M)
    # drop rig: portal frame over the centre of mass
    xc, yc = com[0], com[1]
    for side in (-1, 1):
        lattice_tower(f"tower{side}", xc + side * 9.5, yc, 12.0, 1.2, M)
    for dz in (11.3, 12.4):
        box(f"xbeam{dz}", (20.2, 0.22, 0.22), (xc, yc - 0.45, dz), M["rig"]); box(f"xbeamb{dz}", (20.2, 0.22, 0.22), (xc, yc + 0.45, dz), M["rig"])
    for k in range(14):
        xa = xc - 9.5 + k * 19.0 / 14; xb = xa + 19.0 / 14
        for yy in (yc - 0.45, yc + 0.45):
            rod(f"xdia{k}{yy}", (xa, yy, 11.3 if k % 2 == 0 else 12.4), (xb, yy, 12.4 if k % 2 == 0 else 11.3), 0.04, M["rig"], 8)
    box("winch", (1.6, 1.3, 1.0), (xc, yc, 13.0), M["rig"])
    cyl("drum", 0.38, 1.1, (xc, yc, 13.0), pbr("drum", (0.3, 0.3, 0.32), 0.35, 1.0), (0, math.pi / 2, 0), 24)
    box("sheave", (0.35, 0.5, 0.5), (xc, yc, 11.0), pbr("sheave", (0.15, 0.15, 0.16), 0.4, 0.8))
    text("rigsign", "LIFT SIMULATOR  -  CONSTANT TENSION", (xc, yc - 0.58, 11.85), 0.32,
         pbr("signblack", (0.02, 0.02, 0.02), 0.5), (math.pi / 2, 0, 0))
    # lift line: the sim applies lift at the airframe's centre of mass, so the cable runs down through a slot in the
    # spine to a fitting at the centre of mass (a hook above it would add a pitching moment the sim does not have).
    # When the lift has ramped to zero the line carries nothing: it is released and reeled in at 2.5 m/s.
    near = V[(np.abs(V[:, 0] - xc) < 0.3) & (np.abs(V[:, 1] - yc) < 0.3)]
    ztop = float(near[:, 2].max())
    slot = pbr("slot", (0.01, 0.01, 0.012), 0.6)
    ride([box("slotplate", (0.16, 1.4, 0.02), (xc, yc, ztop + 0.005), slot),
          box("slotrimL", (0.03, 1.5, 0.04), (xc - 0.1, yc, ztop + 0.01), M["rig"]),
          box("slotrimR", (0.03, 1.5, 0.04), (xc + 0.1, yc, ztop + 0.01), M["rig"])], ctx["arm"], names[0], "liftslot")
    top = (xc, yc, 10.75)
    lift, times = ctx.get("lift"), ctx.get("times")
    bottoms, rel = [], None
    for f in range(len(mats)):
        c = (mats[f, 0] @ np.r_[com, 1.0])[:3]
        if lift is not None and lift[f] <= 0.0 and rel is None:
            rel = (f, c.copy())
        if rel is not None:
            z = min(top[2] - 0.4, rel[1][2] + 2.5 * float(times[f] - times[rel[0]]))
            c = np.array([rel[1][0], rel[1][1], z])
        bottoms.append(c)
    keyed_cable("liftcable", top, bottoms, pbr("wire", (0.35, 0.35, 0.36), 0.3, 1.0), 0.02)
    hook_m = pbr("hookblock", (0.80, 0.55, 0.02), 0.45, 0.2)
    hk = box("hookend", (0.12, 0.12, 0.3), (0, 0, 0), hook_m)     # quick-release end, visible once reeled out of the slot
    for f, b in enumerate(bottoms):
        hk.location = (b[0], b[1], b[2] + 0.15); hk.keyframe_insert("location", frame=f + 1)
    # measuring pole beside the nose gear (10 cm bands, red every 50 cm)
    nose = wheel["gwheel0"].mean(0)
    cyl("pole", 0.07, 4.0, (nose[0] - 1.6, nose[1] + 0.2, 2.0), bands("poleband"), verts=16)
    box("polefoot", (0.4, 0.4, 0.03), (nose[0] - 1.5, nose[1] + 0.2, 0.015), M.setdefault("black", pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2)))
    # test-zone markings and barriers
    for i, (s, p) in enumerate((((26, 0.15), (0, -15)), ((26, 0.15), (0, 17)), ((0.15, 32), (-13, 1)), ((0.15, 32), (13, 1)))):
        floor_paint(f"zone{i}", s, p, M)
    hz = M.setdefault("hazfloor", hazard("hazfloor", 0.12))
    box("zonehaz", (26, 0.5, 0.002), (0, -15.4, 0.001), hz)
    text("baytext", "DROP TEST BAY 2", (6.0, -13.0, 0.003), 0.8, M.setdefault("paint_white", pbr("paint_white", (0.85, 0.85, 0.82), 0.35)),
         (0, 0, math.radians(42)))
    barrier_line("barA", [(-14, -16), (-14, 18), (14, 18), (14, -16)], M)
    # instruments, lights, people-scale props
    light_stand("ledA", (-6.5, -10.0, 0), (nose[0], nose[1], 0.8), M, 2500.0, (0.9, 0.6))
    light_stand("ledB", (9.0, 0.0, 0), (wheel["gwheel2"].mean(0)[0], wheel["gwheel2"].mean(0)[1], 0.8), M, 2500.0, (0.9, 0.6))
    light_stand("ledC", (-8.0, -8.0, 0), (nose[0], nose[1], 1.0), M, 1500.0, (0.9, 0.6))
    tripod_camera("hscA", (-3.2, -9.0, 0), (nose[0], nose[1], 0.6), M, 1.1)
    tripod_camera("hscB", (7.5, 5.5, 0), (wheel["gwheel2"].mean(0)[0], wheel["gwheel2"].mean(0)[1], 0.7), M, 1.1)
    daq_cart("daq", (17.0, -10.0, 0), math.radians(-35), M)
    floor_cable("cabA", [(-3.2, -9.0), (2, -12.5), (16.5, -10.2)], M)
    floor_cable("cabB", [(7.5, 5.5), (15, 2), (17.2, -9.6)], M)
    tool_chest("chest1", (-18.0, 12.0, 0), math.radians(20), M)
    tool_chest("chest2", (19.0, 14.0, 0), math.radians(-90), M, (0.05, 0.2, 0.5))
    rack("rackA", (0, 37.5, 0), 0.0, M, length=24.0, h=5.0)
    rack("rackB", (27.0, 20.0, 0), math.pi / 2, M, length=16.0, h=5.0)
    # camera: three-quarter front, eye level, 40 mm
    cam, focus = ctx["cam"], ctx["focus"]
    cam.data.lens = float(os.environ.get("LAB_LENS", 30)); cam.data.dof.aperture_fstop = 8.0; cam.data.clip_end = 400
    focus.location = (0.0, -1.0, 3.2); cam.location = tuple(float(v) for v in os.environ.get("LAB_CAM", "15.5,-20.5,2.3").split(","))
    return {"lift": True}


def rover(sc, ctx):
    course, mats, V, lab, names = ctx["course"], ctx["mats"], ctx["V"], ctx["lab"], ctx["names"]
    L, h, edge = course["L"], course["h"], course["edge_y"]
    sun = world(sc, sky=(0.55, 0.63, 0.75), sun_energy=LAB["sun"])
    M = hall(-22, 22, -50, 22, 14.0, door=("y0", 0.0, 24.0, 12.0), windows="x0", lights_rows=3, light_power=LAB["bay"])
    el = math.radians(LAB["sun_el"])   # low sun through the far door, raking along the track toward the camera side
    sun.location = (-12, -110, 60 * math.tan(el)); aim(sun, (0, -20, 0))
    deck = pbr("deck", (0.30, 0.30, 0.29), 0.55)
    # the deck spans exactly the sim platform: a 2 mm hazard-painted front slice plus the body behind it
    box("deck", (4 * L, 3 * L - 0.002, h), (0, edge + 0.002 + (3 * L - 0.002) / 2, h / 2), deck)
    edge_m = hazard("deckedge", 0.25)
    box("deckface", (4 * L, 0.002, h), (0, edge + 0.001, h / 2), edge_m)
    box("deckangle", (4 * L, 0.08, 0.02), (0, edge + 0.04, h - 0.01), pbr("angle", (0.5, 0.5, 0.52), 0.35, 1.0))
    floor_paint("decklineL", (0.15, 3 * L - 0.4), (-3.2, edge + 1.5 * L), M) .location.z = h + 0.001
    floor_paint("decklineR", (0.15, 3 * L - 0.4), (3.2, edge + 1.5 * L), M).location.z = h + 0.001
    bar = hazard("barpaint", 0.3)
    for k, y in enumerate(course["logs_y"]):
        o = cyl(f"bar{k}", 0.03 * L, 3 * L, (0, y, 0), bar, (0, math.pi / 2, 0), 48)
    for side in (-1, 1):
        floor_paint(f"lane{side}", (0.15, 40.0), (side * 4.2, edge - 20.0), M)
    text("lanetext", "SUSPENSION TRACK 1", (0, edge - 3.6, 0.0005), 0.9, M.setdefault("paint_white", pbr("paint_white", (0.85, 0.85, 0.82), 0.35)),
         (0, 0, 0))
    # timing gates at the deck edge and after the last bar
    gate = pbr("gate", (0.1, 0.1, 0.1), 0.4, 0.5); led = pbr("gateled", (1, 0.1, 0.05), 0.3, 0, (1.0, 0.1, 0.05), 30.0)
    for gy in (edge - 0.6, course["logs_y"][-1] - 2.0):
        for side in (-1, 1):
            box(f"gate{gy}{side}", (0.12, 0.12, 1.4), (side * 5.0, gy, 0.7), gate)
            box(f"gateled{gy}{side}", (0.13, 0.05, 0.05), (side * 5.0, gy, 1.1), led)
    cone = pbr("cone", (0.9, 0.25, 0.02), 0.5)
    for k in range(9):
        y = edge - 1.5 - k * 3.0
        if min(abs(y - b) for b in course["logs_y"]) < 0.03 * L + 0.17 + 0.2:   # keep cone bases off the bars
            continue
        for side in (-1, 1):
            bpy.ops.mesh.primitive_cone_add(radius1=0.17, radius2=0.03, depth=0.7, location=(side * 6.0, y, 0.35), vertices=16)
            o = bpy.context.active_object; o.name = f"cone{k}{side}"; o.data.materials.append(cone); _link(o)
    # barriers outside the bar ends (|x| = 1.5 L) and off the deck
    xb = 1.5 * L + 0.7
    barrier_line("barL", [(-xb, edge - 0.5), (-xb, -44)], M); barrier_line("barR", [(xb, -44), (xb, edge - 0.5)], M)
    daq_cart("daq", (12.0, -14.0, 0), math.radians(-70), M)
    floor_cable("cab", [(5.0, edge - 0.6), (9.0, -12.0), (11.6, -13.8)], M)   # ends before the first bar (y -16.2)
    # instruments stand outside the barriers, clear of the bar ends
    light_stand("ledA", (12.4, -20.0, 0), (0, -20.0, 0.5), M, 2500.0, (1.0, 0.7))
    light_stand("ledB", (-12.4, -24.0, 0), (0, -22.0, 0.5), M, 1500.0, (1.0, 0.7))
    tripod_camera("hsc", (12.2, -17.2, 0), (0, -21.0, 0.6), M, 1.2)
    tool_chest("chest1", (-15.0, -8.0, 0), math.radians(80), M)
    rack("rackA", (-20.0, -20.0, 0), math.pi / 2, M, length=20.0, h=5.0)
    rack("rackB", (20.0, 8.0, 0), math.pi / 2, M, length=14.0, h=5.0)
    # follow camera, smoothed, low and ahead-right of the truck
    cam, focus = ctx["cam"], ctx["focus"]
    cam.data.lens = 32; cam.data.dof.aperture_fstop = 8.0; cam.data.clip_end = 400
    root = mats[:, 0, :3, 3]
    k = 12; pad = np.pad(root, ((k, k), (0, 0)), mode="edge")
    smooth = np.array([pad[f:f + 2 * k + 1].mean(0) for f in range(len(mats))])
    com = np.array(ctx["centres"][0])
    off = np.array([7.8, -7.2, 2.1])
    for f in range(len(mats)):
        c = smooth[f] + com * np.array([1, 1, 0]) + np.array([0, 0, 1.3])
        focus.location = c.tolist(); focus.keyframe_insert("location", frame=f + 1)
        cam.location = (c + off).tolist(); cam.keyframe_insert("location", frame=f + 1)
    return {}


def dog(sc, ctx):
    course = ctx["course"]
    sun = world(sc, sky=(0.55, 0.63, 0.75), haze=0.0, sun_energy=0.0)
    M = hall(-12, 12, -9, 11, 7.0, door=None, windows="y1", lights_rows=3, light_power=LAB["bay"], bay=4.0)
    sun.location = (-10, 40, 20); aim(sun, (0, 0, 0))
    top = course["underside"] + course["lift"] - 0.002
    alu = pbr("alu", (0.62, 0.63, 0.65), 0.32, 1.0); dark = pbr("darksteel", (0.08, 0.085, 0.09), 0.45, 0.8)
    box("pedestal", (0.15, 0.36, top - 0.018), (0, 0.03, 0.018 + (top - 0.018) / 2), alu)
    box("cap", (0.2, 0.42, 0.012), (0, 0.03, top - 0.006), dark)
    box("base", (0.55, 0.85, 0.018), (0, 0.03, 0.009), dark)
    for i in (-1, 1):
        for j in (-1, 1):
            cyl(f"bolt{i}{j}", 0.012, 0.012, (i * 0.23, 0.03 + j * 0.38, 0.022), alu, verts=12)
    # test cell: yellow floor lines, a hazard threshold, the bench behind, a calibration board
    for i, (s, p) in enumerate((((3.2, 0.08), (0, -1.6)), ((3.2, 0.08), (0, 1.6)), ((0.08, 3.2), (-1.6, 0)), ((0.08, 3.2), (1.6, 0)))):
        floor_paint(f"cell{i}", s, p, M)
    box("cellhaz", (3.2, 0.25, 0.002), (0, -1.82, 0.001), hazard("hazfloor", 0.08))
    bench = pbr("benchtop", (0.32, 0.24, 0.16), 0.5); grey = pbr("benchgrey", (0.3, 0.32, 0.34), 0.45, 0.5)
    box("benchtop", (2.4, 0.8, 0.04), (0.3, 2.4, 0.9), bench)
    for i in (-1, 1):
        box(f"benchleg{i}", (0.06, 0.7, 0.88), (0.3 + i * 1.12, 2.4, 0.44), grey)
    box("pegboard", (2.4, 0.03, 1.1), (0.3, 2.8, 1.6), pbr("peg", (0.55, 0.5, 0.42), 0.7))
    tool = pbr("toolred", (0.6, 0.05, 0.04), 0.4, 0.2)
    for k in range(7):
        box(f"tool{k}", (0.04, 0.02, 0.2 + 0.05 * (k % 3)), (-0.6 + 0.3 * k, 2.77, 1.6), tool if k % 2 else alu)
    blk = pbr("black", (0.02, 0.02, 0.022), 0.5, 0.2)
    box("mon", (0.6, 0.04, 0.38), (0.9, 2.55, 1.25), blk, (math.radians(-6), 0, math.radians(-10)))
    box("monscr", (0.56, 0.005, 0.34), (0.9, 2.53, 1.25), screen("benchscreen"), (math.radians(-6), 0, math.radians(-10)))
    box("monfoot", (0.05, 0.05, 0.12), (0.9, 2.56, 0.98), blk)
    box("laptop", (0.34, 0.24, 0.02), (-0.3, 2.3, 0.93), blk)
    box("psu", (0.3, 0.3, 0.16), (-0.6, 2.5, 1.0), pbr("psu", (0.75, 0.75, 0.73), 0.4, 0.3))
    # checkerboard calibration board on an easel
    ck = bpy.data.materials.new("checker"); ck.use_nodes = True; nt = ck.node_tree
    ct = nt.nodes.new("ShaderNodeTexChecker"); ct.inputs["Scale"].default_value = 8.0
    ct.inputs["Color1"].default_value = (0.9, 0.9, 0.88, 1); ct.inputs["Color2"].default_value = (0.02, 0.02, 0.02, 1)
    nt.links.new(nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"], ct.inputs["Vector"])
    nt.links.new(ct.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bx, by = 2.4, 2.3
    board = box("board", (0.8, 0.02, 0.6), (bx, by, 1.1), ck, (math.radians(-10), 0, math.radians(-45)))
    for k in range(3):
        a = 2 * math.pi * k / 3
        rod(f"easel{k}", (bx + 0.35 * math.cos(a), by + 0.35 * math.sin(a), 0), (bx, by, 0.85), 0.012, blk, 6)
    rack("rackA", (-6.0, 9.6, 0), 0.0, M, length=8.0, h=3.2)
    tool_chest("chest", (-3.0, 3.5, 0), math.radians(10), M)
    daq_cart("daq", (2.6, -0.6, 0), math.radians(110), M)
    floor_cable("tether", [(0.0, 0.0), (0.6, -0.4), (2.4, -0.5)], M)
    rod("tether_up", (0.0, 0.25, top + 0.12), (0.0, 0.25, 0.012), 0.008, M.setdefault("cable", pbr("cable", (0.015, 0.015, 0.015), 0.55)), 6)
    light_stand("ledA", (-1.9, -2.4, 0), (0, 0.0, 0.45), M, 90.0, (0.6, 0.4), h=1.8)
    light_stand("ledB", (1.2, -1.9, 0), (0, 0.0, 0.5), M, 50.0, (0.6, 0.4), h=1.9)
    cam, focus = ctx["cam"], ctx["focus"]
    cam.data.lens = 38; cam.data.dof.aperture_fstop = 4.0; cam.data.clip_end = 100
    focus.location = (0.0, 0.0, 0.48); cam.location = (-2.35, -1.55, 1.35)
    return {}
