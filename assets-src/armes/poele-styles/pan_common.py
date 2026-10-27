"""Shared helpers for the 'Pan of Steel' style test (3 art directions).

Run through Blender, never directly:
    blender -b -P pan_A.py -- <workdir>
Each pan_X.py builds the pan procedurally (lathe + ellipsoids + extruded polygons),
renders flat colour / shade / mask passes with Cycles CPU into <workdir>, saves the
.blend next to the scripts and writes <workdir>/X-info.json (triangle counts).
compose.py (system Python, PIL + numpy) turns the passes into the final images.

Axes (same as the game export): +Y up. The pan is built lying flat, bowl opening
towards +Y, handle towards +X. The 'grip' empty sits on the handle.
"""
import bpy, bmesh, math, json, sys, os
from mathutils import Vector, Matrix

RES = 2048          # render size; compose.py downsamples to 1024 (antialiasing)
ORTHO = 1.00        # same camera for the three directions
TARGET = Vector((0.02, 0.03, 0.0))
CAM_EL = 42.0       # elevation, degrees
CAM_AZ = -24.0      # azimuth, degrees (camera at +Z looking towards -Z, so +X = image right)
SUN_DIR = Vector((-0.55, 0.85, 0.50)).normalized()  # towards the light


# ---------------------------------------------------------------- colours
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hexlin(h):
    h = h.lstrip('#')
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (_lin(r), _lin(g), _lin(b), 1.0)


def rgblin(rgb):
    return (_lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2]), 1.0)


# ---------------------------------------------------------------- profiles
def chaikin(pts, tags, iters):
    """Corner cutting on an open polyline (end points kept), tags per segment."""
    for _ in range(iters):
        n = len(pts)
        newp = [pts[0]]
        newt = []
        for i in range(n - 1):
            p, q = pts[i], pts[i + 1]
            a = (0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1])
            b = (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])
            if i == 0:
                newt.append(tags[0])
            else:
                t0, t1 = tags[i - 1], tags[i]
                newt.append('lisere' if 'lisere' in (t0, t1) else t1)
            newp.append(a)
            newp.append(b)
            newt.append(tags[i])
        newp.append(pts[-1])
        newt.append(tags[-1])
        pts, tags = newp, newt
    return pts, tags


def chaikin_closed(pts, iters):
    for _ in range(iters):
        n = len(pts)
        out = []
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            out.append((0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]))
            out.append((0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1]))
        pts = out
    return pts


# ---------------------------------------------------------------- parts
def new_part(outline=True, smooth=True):
    return {'v': [], 'f': [], 'm': [], 'outline': outline, 'smooth': smooth}


def lathe(profile, tags, segs, axis='y', outline=True):
    """Surface of revolution. profile = [(radius, height)], tags = material per segment."""
    P = new_part(outline)

    def to3(r, h, a):
        if axis == 'y':
            return (r * math.cos(a), h, r * math.sin(a))
        return (h, r * math.cos(a), r * math.sin(a))

    ring = []
    for (r, h) in profile:
        if r < 1e-7:
            idx = len(P['v'])
            P['v'].append(to3(0, h, 0))
            ring.append([idx] * segs)
        else:
            idxs = []
            for j in range(segs):
                idxs.append(len(P['v']))
                P['v'].append(to3(r, h, 2 * math.pi * j / segs))
            ring.append(idxs)
    for i in range(len(profile) - 1):
        for j in range(segs):
            j1 = (j + 1) % segs
            quad = [ring[i][j], ring[i][j1], ring[i + 1][j1], ring[i + 1][j]]
            uniq = []
            for v in quad:
                if not uniq or uniq[-1] != v:
                    uniq.append(v)
            if len(uniq) > 1 and uniq[0] == uniq[-1]:
                uniq.pop()
            if len(uniq) >= 3:
                P['f'].append(uniq)
                P['m'].append(tags[i])
    return P


def ellipsoid(center, radii, mat, segs=10, rings=7, rot=None, outline=True):
    prof = []
    for k in range(rings + 1):
        t = math.pi * k / rings
        prof.append((math.sin(t), -math.cos(t)))
    P = lathe(prof, [mat] * rings, segs, 'y', outline)
    S = Matrix.Diagonal(Vector((radii[0], radii[1], radii[2], 1.0)))
    M = Matrix.Translation(Vector(center)) @ (rot.to_4x4() if rot is not None else Matrix.Identity(4)) @ S
    return xform(P, M)


def xform(P, M):
    P['v'] = [tuple(M @ Vector(v)) for v in P['v']]
    return P


def extruded_polygon(poly_xz, y0, thick, mat, outline=False, smooth_top=True):
    """Prism from a star-shaped polygon in the XZ plane, bottom at y0, top at y0+thick."""
    P = new_part(outline)
    n = len(poly_xz)
    cx = sum(p[0] for p in poly_xz) / n
    cz = sum(p[1] for p in poly_xz) / n
    P['v'].append((cx, y0 + thick, cz))      # 0 top centre
    P['v'].append((cx, y0, cz))              # 1 bottom centre
    for (x, z) in poly_xz:
        P['v'].append((x, y0 + thick, z))
    for (x, z) in poly_xz:
        P['v'].append((x, y0, z))
    for i in range(n):
        j = (i + 1) % n
        P['f'].append([0, 2 + i, 2 + j]); P['m'].append(mat)
        P['f'].append([1, 2 + n + j, 2 + n + i]); P['m'].append(mat)
        P['f'].append([2 + i, 2 + n + i, 2 + n + j, 2 + j]); P['m'].append(mat)
    P['smooth'] = False
    return P


def merge(parts):
    out = new_part()
    return parts


# ---------------------------------------------------------------- scene
def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_materials(names):
    mats = {}
    for n in names:
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        mats[n] = m
    return mats


def set_emission(mat, rgba):
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = rgba
    em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs['Surface'])


def make_hull_material():
    m = bpy.data.materials.new('hull')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    mix = nt.nodes.new('ShaderNodeMixShader')
    em = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    nt.links.new(geo.outputs['Backfacing'], mix.inputs['Fac'])
    nt.links.new(em.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    m['em_node'] = em.name
    return m


def set_hull_color(m, rgba):
    m.node_tree.nodes[m['em_node']].inputs['Color'].default_value = rgba


def tri_count(parts, only_outline=False):
    n = 0
    for P in parts:
        if only_outline and not P['outline']:
            continue
        n += sum(len(f) - 2 for f in P['f'])
    return n


def build_objects(parts, mat_names, mats, hull_t, name):
    """Assemble all parts into one mesh object (+ one inverted-hull object)."""
    bm = bmesh.new()
    ranges = []
    vmaps = []
    for P in parts:
        vs = [bm.verts.new(v) for v in P['v']]
        start = len(bm.faces)
        for f, m in zip(P['f'], P['m']):
            try:
                face = bm.faces.new([vs[i] for i in f])
            except ValueError:
                continue
            face.material_index = mat_names.index(m)
            face.smooth = P['smooth']
        ranges.append((start, len(bm.faces), P['outline'], P.get('hull_t', hull_t)))
        vmaps.append(vs)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()

    # inverted hull from outline parts
    hb = bmesh.new()
    if hull_t > 0:
        vmap = {}
        for (a, b, ol, ht) in ranges:
            if not ol:
                continue
            for k in range(a, b):
                f = bm.faces[k]
                nv = []
                for v in f.verts:
                    if v.index not in vmap:
                        n = v.normal.copy()
                        vmap[v.index] = hb.verts.new(v.co + n * ht)
                    nv.append(vmap[v.index])
                nv.reverse()
                try:
                    hb.faces.new(nv)
                except ValueError:
                    pass
        hb.normal_update()

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for n in mat_names:
        me.materials.append(mats[n])
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)

    hme = bpy.data.meshes.new(name + '_outline')
    hb.to_mesh(hme)
    hb.free()
    hobj = bpy.data.objects.new(name + '_outline_hull', hme)
    bpy.context.scene.collection.objects.link(hobj)
    return obj, hobj


def add_grip(pos, parent):
    e = bpy.data.objects.new('grip', None)
    e.empty_display_type = 'ARROWS'
    e.empty_display_size = 0.04
    e.location = pos
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    return e


def setup_scene():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.filter_width = 1.0
    sc.render.resolution_x = RES
    sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    sc.render.image_settings.color_depth = '8'
    sc.view_settings.view_transform = 'Standard'
    try:
        sc.view_settings.look = 'None'
    except Exception:
        pass
    sc.display_settings.display_device = 'sRGB'
    # camera (orthographic, identical for every direction)
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = ORTHO
    co = bpy.data.objects.new('cam', cam)
    bpy.context.scene.collection.objects.link(co)
    el, az = math.radians(CAM_EL), math.radians(CAM_AZ)
    d = 4.0
    pos = TARGET + Vector((d * math.cos(el) * math.sin(az), d * math.sin(el), d * math.cos(el) * math.cos(az)))
    co.location = pos
    f = (TARGET - pos).normalized()
    r = f.cross(Vector((0, 1, 0))).normalized()
    u = r.cross(f)
    co.rotation_euler = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z))).to_euler()
    sc.camera = co
    # sun (only used by the shade pass)
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = math.pi
    sun.angle = math.radians(1.0)
    so = bpy.data.objects.new('sun', sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler()  # light travels along local -Z
    return sc


def render(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def run_passes(workdir, style, mats, hull_mat, hull_obj, passes, shade=True):
    """passes: {name: {'palette': {mat_name: rgba_linear}, 'outline': rgba_linear or None}}"""
    sc = bpy.context.scene
    vl = bpy.context.view_layer
    for pname, spec in passes.items():
        for mn, m in mats.items():
            set_emission(m, spec['palette'][mn])
        if spec.get('outline') is not None:
            set_hull_color(hull_mat, spec['outline'])
            hull_obj.hide_render = False
        else:
            hull_obj.hide_render = True
        render(os.path.join(workdir, f'{style}-{pname}.png'))
    if shade:
        dm = bpy.data.materials.new('white')
        dm.use_nodes = True
        bsdf = dm.node_tree.nodes.get('Principled BSDF')
        nt = dm.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        df = nt.nodes.new('ShaderNodeBsdfDiffuse')
        df.inputs['Color'].default_value = (0.8, 0.8, 0.8, 1.0)
        nt.links.new(df.outputs[0], out.inputs['Surface'])
        vl.material_override = dm
        hull_obj.hide_render = True
        render(os.path.join(workdir, f'{style}-shade.png'))
        vl.material_override = None


def args():
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else []
