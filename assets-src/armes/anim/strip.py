# Re-imports an exported glb into an empty scene and renders frames of its clip (proves the glb animates).
#   blender.exe --background --python strip.py -- <glb> <out_prefix> <ortho_scale> <tx,ty,tz> <dx,dy,dz> <t0,t1,t2,t3>
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
glb, pref, osc = a[0], a[1], float(a[2])
tgt = Vector([float(x) for x in a[3].split(",")]); dirv = Vector([float(x) for x in a[4].split(",")])
times = [float(x) for x in a[5].split(",")]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=glb)
for o in sc.objects:
    ad = o.animation_data
    md = o.data.shape_keys.animation_data if o.type == 'MESH' and o.data.shape_keys else None
    print("[strip] obj", o.name, o.type, "action", ad.action.name if ad and ad.action else None,
          "sk action", md.action.name if md and md.action else None)
sc.render.fps = 30
cd = bpy.data.cameras.new("c"); cd.type = 'ORTHO'; cd.ortho_scale = osc
cam = bpy.data.objects.new("c", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = tgt + dirv.normalized() * 6
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
sc.display.shading.show_object_outline = True
sc.render.resolution_x = sc.render.resolution_y = 480
w = bpy.data.worlds.new("w"); sc.world = w; w.color = (0.55, 0.55, 0.6)
sc.display.shading.background_type = 'WORLD'
for k, t in enumerate(times):
    f = t * 30.0
    sc.frame_set(int(f), subframe=f - int(f))
    sc.render.filepath = f"{pref}_{k}.png"
    bpy.ops.render.render(write_still=True)
    print(f"[strip] t={t:.3f}s frame={f:.2f}")
