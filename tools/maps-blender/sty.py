# Boîte à outils de style BROSKIS pour Blender (live MCP ou headless).
# Règles (reports/research/blender-stylise-agent.md) : tout est biseauté + normales pondérées, couleurs par
# matériaux toon partagés (aperçu Eevee ; le jeu refait le toon), contour par coque inversée, proportions trapues.
import bpy, bmesh, math, random
from mathutils import Vector

INK = (0.026, 0.012, 0.006, 1)  # #2B1D14 en linéaire approx.

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)

_mats = {}

def toon(name, hexcol, shadow_mul=0.55, shadow_hue=(0.85, 0.8, 1.05), sheen=1.12):
    """Matériau toon partagé (aperçu Eevee) : diffuse -> ShaderToRGB -> rampe constante 3 bandes, ombre teintée."""
    key = 'M_' + name
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    base = srgb(hexcol)
    m = bpy.data.materials.new(key); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    sh = tuple(base[i] * shadow_mul * shadow_hue[i] for i in range(3)) + (1,)
    e[0].position = 0.0; e[0].color = sh
    e[1].position = 0.33; e[1].color = base
    hi = e.new(0.82); hi.color = tuple(min(1, base[i] * sheen + 0.02) for i in range(3)) + (1,)
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'AO'
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs[0].default_value = 0.0  # AO à 0 tant qu'il n'est pas cuit
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(dif.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mul.inputs[6]); nt.links.new(vc.outputs[0], mul.inputs[7])
    nt.links.new(mul.outputs[2], out.inputs[0])
    m['base_hex'] = hexcol
    m.diffuse_color = base
    return m

def ink_mat():
    if 'M_ink' in bpy.data.materials:
        return bpy.data.materials['M_ink']
    m = bpy.data.materials.new('M_ink'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = INK
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    m.use_backface_culling = True
    try: m.use_backface_culling_shadow = True
    except Exception: pass
    return m

def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

def link(obj, c):
    for uc in list(obj.users_collection): uc.objects.unlink(obj)
    c.objects.link(obj)
    return obj

def _finish(obj, mat, c, bevel, seg, outline, sub):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.clear(); obj.data.materials.append(mat)
    if bevel:
        b = obj.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = seg
        b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35); b.harden_normals = True
        b.use_clamp_overlap = True
    if sub:
        s = obj.modifiers.new('Sub', 'SUBSURF'); s.levels = s.render_levels = sub
    if bevel and not sub:
        wn = obj.modifiers.new('WNormal', 'WEIGHTED_NORMAL'); wn.keep_sharp = True
    bpy.ops.object.shade_smooth()
    if outline:
        add_outline(obj, outline)
    if c: link(obj, c)
    return obj

def add_outline(obj, t):
    ink = ink_mat()
    if ink.name not in [m.name for m in obj.data.materials if m]:
        obj.data.materials.append(ink)
    s = obj.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = t; s.offset = 1
    s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(obj.data.materials) - 1
    return s

def box(name, size, loc, mat, c=None, bevel=None, seg=3, outline=None, sub=0, rot=(0, 0, 0)):
    """Boîte biseautée. size = (x, y, z) en m, loc = centre. bevel par défaut = 10 % du plus petit côté."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = size
    if bevel is None: bevel = 0.10 * min(size)
    return _finish(o, mat, c, bevel, seg, outline, sub)

def cyl(name, r, h, loc, mat, c=None, verts=24, bevel=None, seg=2, outline=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name
    if bevel is None: bevel = 0.12 * min(r, h / 2)
    return _finish(o, mat, c, bevel, seg, outline, 0)

def sphere(name, r, loc, mat, c=None, outline=None, seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object; o.name = name
    return _finish(o, mat, c, 0, 1, outline, 0)

def tube_between(name, a, b, r, mat, c=None, verts=12, outline=None):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object; o.name = name
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    return _finish(o, mat, c, 0, 1, outline, 0)

def rope(name, a, b, r, sag, mat, c=None, n=16, outline=None):
    """Corde qui s'affaisse : courbe bézier avec épaisseur, convertie en maillage."""
    a, b = Vector(a), Vector(b)
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 3; cu.resolution_u = 4
    sp = cu.splines.new('POLY'); sp.points.add(n)
    for i in range(n + 1):
        t = i / n; p = a.lerp(b, t); p.z -= sag * 4 * t * (1 - t)
        sp.points[i].co = (p.x, p.y, p.z, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.active_object
    o.data.materials.clear(); o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    if outline: add_outline(o, outline)
    if c: link(o, c)
    return o

def tag(obj, kind, mass=None, collider=None):
    """Convention moteur : static_/phys_/break_/move_ + propriétés mass/collider."""
    if not obj.name.startswith(kind + '_'):
        obj.name = f'{kind}_{obj.name}'
    if mass is not None: obj['mass'] = float(mass)
    if collider: obj['collider'] = collider
    return obj

def parent_keep(child, parent):
    m = child.matrix_world.copy(); child.parent = parent; child.matrix_world = m
