"""Phase A (Blender): import a hero GLB, join, apply transforms, pack images; save hero.blend and verts.npy (mesh units).
usage: Blender -b -P blend_import.py -- GLB OUT_DIR"""
import os, sys
import bpy
import numpy as np
glb, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
for o in list(bpy.context.scene.objects):
    if o.type != "MESH":
        bpy.data.objects.remove(o)
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
ob.name = "hero"
n = len(ob.data.vertices)
co = np.empty(n * 3, np.float32); ob.data.vertices.foreach_get("co", co)
np.save(os.path.join(out, "verts.npy"), co.reshape(-1, 3))
try:
    bpy.ops.file.pack_all()
except Exception as e:
    print("pack_all:", e)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "hero.blend"), compress=False)
print("IMPORTED", n, "verts", len(ob.data.polygons), "faces", "materials", [m.name for m in ob.data.materials])
