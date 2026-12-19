"""Phase C (Blender): rig the hero mesh rigidly to the MuJoCo bodies (one bone per body, vertex weight 1), key the
per-frame transforms from a trajectory npz, build the tabletop set, render PNG frames, and write the projected
marker positions of every body for the compositor.
usage: Blender -b -P blend_render.py -- MACHINE TRAJ_NPZ OUT_DIR [--frames A:B] [--res W H] [--samples N] [--set table|lab]
--set lab builds the full-size factory test hall from lab_set.py (use with full-size trajectories)."""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:]
machine, traj, out = argv[0], argv[1], argv[2]
opt = {"frames": None, "res": (960, 720), "samples": 32, "set": "table", "still": None}
i = 3
while i < len(argv):
    if argv[i] == "--frames":
        a, b = argv[i + 1].split(":"); opt["frames"] = (int(a), int(b)); i += 2
    elif argv[i] == "--res":
        opt["res"] = (int(argv[i + 1]), int(argv[i + 2])); i += 3
    elif argv[i] == "--samples":
        opt["samples"] = int(argv[i + 1]); i += 2
    elif argv[i] == "--set":
        opt["set"] = argv[i + 1]; i += 2
    elif argv[i] == "--still":
        opt["still"] = int(argv[i + 1]); i += 2
    else:
        i += 1
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(out, exist_ok=True)
Z = np.load(traj, allow_pickle=False)
names = [str(n) for n in Z["names"]]
mats = Z["mats"].astype(np.float64)
s = float(Z["scale"])
course = json.loads(str(Z["course"])) if "course" in Z.files else {}
nf = len(mats)

bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, machine, "hero.blend"))
sc = bpy.context.scene
ob = bpy.data.objects["hero"]
for o in sc.objects:
    o.select_set(False)
ob.select_set(True); bpy.context.view_layer.objects.active = ob
ob.scale = (s, s, s)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# ---- rigid skinning
lab = np.load(os.path.join(HERE, machine, "labels.npy"))
V = np.load(os.path.join(HERE, machine, "verts.npy")).astype(np.float64) * s
assert len(lab) == len(ob.data.vertices), (len(lab), len(ob.data.vertices))
centres = []
for j, n in enumerate(names):
    idx = np.where(lab == j)[0]
    vg = ob.vertex_groups.new(name=n)
    vg.add(idx.tolist(), 1.0, "REPLACE")
    centres.append(V[idx].mean(0) if len(idx) else np.zeros(3))
arm_data = bpy.data.armatures.new("rig")
arm = bpy.data.objects.new("rig", arm_data)
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
for n in names:
    b = arm_data.edit_bones.new(n)
    b.head = (0, 0, 0); b.tail = (0, 0.01, 0); b.roll = 0
bpy.ops.object.mode_set(mode="POSE")
mod = ob.modifiers.new("rig", "ARMATURE"); mod.object = arm; mod.use_vertex_groups = True
for j, n in enumerate(names):
    pb = arm.pose.bones[n]; pb.rotation_mode = "QUATERNION"
    for f in range(nf):
        M = Matrix(mats[f, j].tolist())
        loc, rot, _ = M.decompose()
        pb.location = loc; pb.rotation_quaternion = rot
        pb.keyframe_insert("location", frame=f + 1); pb.keyframe_insert("rotation_quaternion", frame=f + 1)
bpy.ops.object.mode_set(mode="OBJECT")

# ---- set
def mat(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1); bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return m

def wood(name, base, dark):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexWave"); tex.wave_type = "BANDS"; tex.inputs["Scale"].default_value = 28.0
    tex.inputs["Distortion"].default_value = 9.0; tex.inputs["Detail"].default_value = 4.0; tex.inputs["Detail Scale"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55
    return m

def box(name, size, loc, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    o.data.materials.append(material); return o

# ---- camera object (placed below)
root_pos = mats[:, 0, :3, 3] + 0.0
focus = bpy.data.objects.new("focus", None); sc.collection.objects.link(focus)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50; cam.data.sensor_width = 36
cam.data.dof.use_dof = True; cam.data.dof.focus_object = focus; cam.data.dof.aperture_fstop = 2.0
tr = cam.constraints.new("TRACK_TO"); tr.target = focus; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
com = np.array(centres[0])
if opt["set"] == "table":
    L = course.get("L", 0.3)
    table = box("table", (6, 6, 0.02), (0, 0, -0.01), wood("tablewood", (0.40, 0.26, 0.15), (0.34, 0.21, 0.11)))
    if machine == "rover_truck":
        h, edge = course["h"], course["edge_y"]
        box("platform", (4 * L, 3 * L, h), (0, edge + 1.5 * L, h / 2), wood("block", (0.78, 0.66, 0.48), (0.66, 0.53, 0.36)))
        dowel = wood("dowel", (0.62, 0.48, 0.32), (0.55, 0.41, 0.26))
        for k, y in enumerate(course["logs_y"]):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.03 * L, depth=3 * L, location=(0, y, 0), rotation=(0, math.pi / 2, 0), vertices=48)
            o = bpy.context.active_object; o.name = f"log{k}"; o.data.materials.append(dowel)
            bpy.ops.object.shade_smooth()
    elif machine == "robot_dog":
        top = course["underside"] + course["lift"] - 0.002
        steel = mat("stand", (0.18, 0.18, 0.2), 0.35, 0.8)
        box("pedestal", (0.05, 0.12, top), (0, 0.01, top / 2), steel)
        box("plate", (0.16, 0.26, 0.006), (0, 0.01, 0.003), steel)
    elif machine == "stealth_fighter":
        box("runway", (0.16, 1.2, 0.001), (0, 0, 0.0005), mat("tarmac", (0.09, 0.09, 0.10), 0.85))
        for k in range(-5, 6):
            box(f"dash{k}", (0.004, 0.04, 0.0012), (0, k * 0.1, 0.0006), mat(f"paint{k}", (0.85, 0.85, 0.8), 0.6))

    # ---- light and world
    world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.6, 0.68, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.5
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = 3.5; sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = math.radians(6)
    sun.rotation_euler = (math.radians(50), math.radians(-15), math.radians(35))
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA")); sc.collection.objects.link(fill)
    fill.data.energy = 30; fill.data.size = 1.0; fill.data.color = (0.8, 0.88, 1.0)
    fill.location = (-0.8, 0.6, 0.9); fill.rotation_euler = (math.radians(-40), math.radians(-35), 0)

    # ---- camera: the rover is followed (smoothed), the others are static
    if machine == "rover_truck":
        k = 9; pad = np.pad(root_pos, ((k, k), (0, 0)), mode="edge")
        smooth = np.array([pad[f:f + 2 * k + 1].mean(0) for f in range(nf)])
        offset = np.array([0.62, -0.52, 0.48])
        for f in range(nf):
            c = smooth[f] + com * np.array([1, 1, 0]) + np.array([0, 0, 0.04])
            focus.location = c.tolist(); focus.keyframe_insert("location", frame=f + 1)
            cam.location = (c + offset).tolist(); cam.keyframe_insert("location", frame=f + 1)
    elif machine == "stealth_fighter":
        focus.location = (0, 0.0, 0.035); cam.location = (0.55, -0.62, 0.36)
    else:
        focus.location = (0, 0.0, 0.16); cam.location = (-0.72, -0.42, 0.42)

else:
    sys.path.insert(0, HERE)
    import lab_set
    lab_info = lab_set.build(machine, sc, {"names": names, "centres": centres, "V": V, "lab": lab, "mats": mats, "arm": arm,
                                           "course": course, "cam": cam, "focus": focus, "nf": nf,
                                           "times": Z["times"], "lift": Z["lift"] if "lift" in Z.files else None})

# ---- render settings
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try:
        sc.render.engine = eng; break
    except TypeError:
        pass
try:
    sc.eevee.taa_render_samples = opt["samples"]
except Exception:
    pass
sc.render.resolution_x, sc.render.resolution_y = opt["res"]
sc.render.resolution_percentage = 100
sc.render.fps = 24
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = os.path.join(out, "f_")
try:
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    try:
        sc.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
if opt["set"] == "lab":
    sc.render.use_overwrite = False   # resume: frames already on disk are skipped
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    for k, v in (("shadow_pool_size", "1024"), ("volumetric_end", 120.0), ("volumetric_tile_size", "8"), ("volumetric_samples", 64), ("use_volumetric_shadows", False),
                 ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("shadow_step_count", 8)):
        try:
            setattr(sc.eevee, k, v)
        except Exception as e:
            print("eevee setting", k, e)
    sc.view_settings.exposure = float(os.environ.get("LAB_EXPOSURE", 0.0))
f0, f1 = opt["frames"] or (1, nf)
if opt["still"]:
    f0 = f1 = opt["still"]
sc.frame_start, sc.frame_end = f0, f1

# ---- marker projections (body centres) for the compositor
proj = {}
for f in range(f0, f1 + 1):
    sc.frame_set(f)
    pts = []
    for j in range(len(names)):
        w = mats[f - 1, j] @ np.r_[centres[j], 1.0]
        v = world_to_camera_view(sc, cam, Vector(w[:3].tolist()))
        pts.append([v.x * opt["res"][0], (1 - v.y) * opt["res"][1], v.z])
    proj[f] = pts
json.dump({"names": names, "proj": proj}, open(os.path.join(out, "markers.json"), "w"))
if os.environ.get("LAB_DEBUG"):
    exec(open(os.environ["LAB_DEBUG"]).read()); sys.exit(0)
bpy.ops.render.render(animation=True)
print("RENDERED", f0, f1, out)
