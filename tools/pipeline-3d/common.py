# Shared helpers for the scripted weapon pipeline (issue #23).
# Colours come from src/art/tokens.js only. One flat-colour material per colour,
# shared across every part of a weapon; a per-object texture atlas was rejected
# as over-engineered for flat toon fills.
import math
import os
import sys

import bpy

# src/art/tokens.js
ENCRE = '#2B1D14'
VINYLE = '#F0E9DC'
PAPIER = '#F3E3C3'
CARTON = '#C49A6C'
ALERTE = '#F7C325'
P1 = '#E0452B'
P2 = '#2F7DE1'

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAW_DIR = os.path.join(REPO, 'out', 'pipeline-3d', 'raw')
PREVIEW_DIR = os.path.join(REPO, 'reports', 'pipeline-3d-essai')

_materials = {}


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def srgb_to_linear(c):
    return tuple((v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def material(name, hex_color):
    if name in _materials:
        return _materials[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*hex_rgb(hex_color), 1.0)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    bsdf.inputs[0].default_value = (*hex_rgb(hex_color), 1.0)   # Base Color
    bsdf.inputs[2].default_value = 0.9                          # Roughness
    bsdf.inputs[1].default_value = 0.0                          # Metallic
    _materials[name] = m
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _materials.clear()


def assign(obj, mat):
    obj.data.materials.append(mat)
    obj.color = mat.diffuse_color


def cube(name, loc, scale, mat, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (scale[0] / 2, scale[1] / 2, scale[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier='bevel')
    assign(o, mat)
    return o


def cyl(name, loc, radius, depth, mat, vertices=16, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        bpy.ops.object.modifier_apply(modifier='bevel')
    assign(o, mat)
    return o


def sphere(name, loc, scale, mat, seg=16, rings=8):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    assign(o, mat)
    return o


def cone(name, loc, r1, r2, depth, mat, vertices=12, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth,
                                    location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    assign(o, mat)
    return o


def rotate_all(mat3):
    """Rotate every mesh by a 3x3 mathutils.Matrix (world frame), baked into the export."""
    import mathutils
    m4 = mat3.to_4x4()
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.matrix_world = m4 @ o.matrix_world


# Frame convention: in the game a weapon's face points +Z and its grip goes -Y.
# Blender -Y exports to glTF +Z and Blender -Z to glTF -Y.
def finish(name):
    """Ground at origin, triangulate count, export glb, render preview."""
    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(PREVIEW_DIR, exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    tris = sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')
    # Recount after triangulation for the real budget number.
    bpy.ops.object.select_all(action='SELECT')
    tris = 0
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    print(f'[pipeline] {name}: {tris} triangles')
    glb = os.path.join(RAW_DIR, f'{name}.glb')
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_apply=True,
                              export_yup=True, export_materials='EXPORT')
    render_preview(name)


def render_preview(name):
    scn = bpy.context.scene
    scn.render.engine = 'BLENDER_WORKBENCH'
    scn.display.shading.light = 'STUDIO'
    scn.display.shading.color_type = 'MATERIAL'
    scn.display.shading.show_shadows = False
    scn.display.shading.show_cavity = True
    scn.display.shading.cavity_type = 'BOTH'
    scn.render.resolution_x = 640
    scn.render.resolution_y = 640
    scn.render.film_transparent = False
    world = bpy.data.worlds.new('w')
    scn.world = world
    scn.display.shading.background_type = 'WORLD'
    world.color = hex_rgb(CARTON)

    # Camera framing the whole object from a 3/4 view.
    meshes = [o for o in scn.objects if o.type == 'MESH']
    import mathutils
    mins = mathutils.Vector((1e9, 1e9, 1e9))
    maxs = mathutils.Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for v in o.bound_box:
            w = o.matrix_world @ mathutils.Vector(v)
            mins = mathutils.Vector(map(min, mins, w))
            maxs = mathutils.Vector(map(max, maxs, w))
    center = (mins + maxs) / 2
    size = max((maxs - mins).length, 0.01)
    bpy.ops.object.camera_add(location=center + mathutils.Vector((0.9, -1.5, 0.55)) * size)
    cam = bpy.context.object
    scn.camera = cam
    cam.data.lens = 50
    d = center - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    for o in meshes:
        o.select_set(False)
    out = os.path.join(PREVIEW_DIR, f'{name}-preview.png')
    scn.render.filepath = out
    bpy.ops.render.render(write_still=True)
    print(f'[pipeline] preview: {out}')
