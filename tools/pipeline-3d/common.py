# Shared helpers for the pipeline-3d spike (issue #23).
# Every weapon script builds in Blender coordinates (Z up, "front" = -Y), exports a GLB
# with +Y up, origin at the grip, real-world scale in metres.
# One shared palette material: all faces sample a 1-pixel-high strip texture whose
# colours come from src/art/tokens.js (and the weapon palettes of the catalogue),
# extracted to JSON by build.mjs. Per-face colour => single material => 1 draw call.

import bpy
import json
import math
import os
import sys
from mathutils import Vector


def argv():
    return sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def load_palette(path):
    """-> (names, hex colours, name->index). JSON written by build.mjs."""
    data = json.load(open(path, encoding="utf-8"))
    names = list(data["colors"].keys())
    return names, data["colors"], {n: i for i, n in enumerate(names)}


def hex_to_srgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    for block in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights):
        for item in list(block):
            block.remove(item)


def make_palette_material(names, colors):
    """One material fed by a Nx1 strip texture; face colour = UV pointed at a pixel."""
    n = len(names)
    img = bpy.data.images.new("palette", width=n, height=1, alpha=False)
    px = []
    for name in names:
        r, g, b = hex_to_srgb(colors[name])
        px += [r, g, b, 1.0]
    img.pixels = px
    img.pack()
    mat = bpy.data.materials.new("palette")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.65
    bsdf.inputs["Metallic"].default_value = 0.0
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def paint(obj, mat, index, total):
    """Assign `mat` and point every face's UVs at palette cell `index`."""
    if mat.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.material_index = 0
    uv = obj.data.uv_layers.active or obj.data.uv_layers.new(name="uv")
    u = (index + 0.5) / total
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = (u, 0.5)


def cube(loc, scale, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True, rotation=False)
    if bevel:
        _bevel(o, bevel)
    return o


def cyl(loc, radius, depth, vertices=16, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.active_object
    if bevel:
        _bevel(o, bevel)
    return o


def sphere(loc, scale, subdiv=3, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _bevel(obj, width, segments=2):
    m = obj.modifiers.new("bev", "BEVEL")
    m.width = width
    m.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)


def join(objs, name="weapon"):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]


def tris(obj):
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def decimate_to(obj, max_tris=1500):
    t = tris(obj)
    if t <= max_tris:
        return t
    m = obj.modifiers.new("dec", "DECIMATE")
    m.ratio = max_tris / t
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=m.name)
    return tris(obj)


def move_origin_to(obj, point=(0, 0, 0)):
    """World `point` becomes the object's origin (grip at 0,0,0)."""
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")
    bpy.context.scene.cursor.location = point
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    obj.select_set(False)


def export_glb(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", export_yup=True,
        export_apply=True, export_animations=False, export_skins=False,
        export_morph=False, export_cameras=False, export_lights=False,
    )


def render_preview(path, target=(0, 0, 0), dist=0.9, elev=18, azim=35, size=560):
    """Workbench studio render, 3/4 view, for judging the shape by eye."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "TEXTURE"
    sh.show_shadows = True
    sh.show_cavity = True
    sh.cavity_type = "WORLD"
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.film_transparent = False
    scene.world = bpy.data.worlds.new("w") if not scene.world else scene.world
    scene.world.color = (0.8, 0.78, 0.72)
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    e, a = math.radians(elev), math.radians(azim)
    cam.location = (target[0] + dist * math.cos(e) * math.sin(a),
                    target[1] - dist * math.cos(e) * math.cos(a),
                    target[2] + dist * math.sin(e))
    direction = Vector(target) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 60
    scene.camera = cam
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)


def finish(obj, palette_path, color_index_name, glb, png, max_tris=1500,
           preview_target=None, preview_dist=0.9):
    """Paint-check, decimate, report, export, preview."""
    n = decimate_to(obj, max_tris)
    print(f"TRIS {n}")
    export_glb(glb)
    render_preview(png, target=preview_target or (0, 0.0, 0.0), dist=preview_dist)
