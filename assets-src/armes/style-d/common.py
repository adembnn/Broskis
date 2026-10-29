"""Shared helpers for the style-D weapon redo (fiche #34): 'patched-up touring' look.

Run through Blender, never directly:
    blender -b -P ../<weapon>/<weapon>.py -- <workdir>
Each weapon script builds the model procedurally (lathes, sweeps, prisms), renders three
Cycles passes (flat colour + inverted-hull outline, white-diffuse shade, shiny mask) into
<workdir>, saves the .blend in <workdir> (not committed) and writes <workdir>/<name>-info.json
(triangle counts). compose.py (system Python, PIL + numpy) turns the passes into
grand / silhouette / 52px images and the review board.

Builds on ../poele-styles/pan_common.py (lathe, ellipsoid, chaikin, materials, passes).
Axes: +Y up, weapon built in its own pose, the 'grip' empty marks the hold point.
"""
import os, sys, math, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'poele-styles'))
from pan_common import *   # noqa: F401,F403  (lathe, ellipsoid, chaikin, new_part, build_objects, run_passes...)
import pan_common as pc
from mathutils import Vector, Matrix

SUN_DIR = Vector((-0.55, 0.85, 0.50)).normalized()
pc.RES = 3072   # 3x supersampling: compose.py downsamples to ~1000 px for crisp edges


# ---------------------------------------------------------------- geometry
def place(P, origin=(0, 0, 0), axis=None, roll=0.0):
    """Move a part built along +Y: rotate +Y onto `axis` (and roll about it), then translate."""
    M = Matrix.Identity(4)
    if axis is not None:
        a = Vector(axis).normalized()
        M = Vector((0, 1, 0)).rotation_difference(a).to_matrix().to_4x4()
        if roll:
            M = M @ Matrix.Rotation(roll, 4, 'Y')
    return xform(P, Matrix.Translation(Vector(origin)) @ M)


def torus(R, r, mat, segs=14, rsegs=7, outline=True):
    """Ring around Y (centre at origin): major radius R, tube radius r."""
    P = new_part(outline)
    for i in range(segs):
        a = 2 * math.pi * i / segs
        for j in range(rsegs):
            b = 2 * math.pi * j / rsegs
            rr = R + r * math.cos(b)
            P['v'].append((rr * math.cos(a), r * math.sin(b), rr * math.sin(a)))
    for i in range(segs):
        i1 = (i + 1) % segs
        for j in range(rsegs):
            j1 = (j + 1) % rsegs
            P['f'].append([i * rsegs + j, i1 * rsegs + j, i1 * rsegs + j1, i * rsegs + j1])
            P['m'].append(mat)
    return P


def sweep(points, radii, mat, segs=6, outline=True, cap_start=True, cap_end=True, squash=1.0):
    """Tube along a polyline (parallel-transport frames). radii: one per point."""
    pts = [Vector(p) for p in points]
    n = len(pts)
    tans = []
    for i in range(n):
        a = pts[max(i - 1, 0)]
        b = pts[min(i + 1, n - 1)]
        tans.append((b - a).normalized())
    ref = Vector((0, 0, 1)) if abs(tans[0].z) < 0.9 else Vector((1, 0, 0))
    nrm = tans[0].cross(ref).normalized()
    P = new_part(outline)
    rings = []
    for i in range(n):
        t = tans[i]
        nrm = (nrm - t * nrm.dot(t)).normalized()
        bn = t.cross(nrm)
        ring = []
        for j in range(segs):
            ang = 2 * math.pi * j / segs
            off = nrm * math.cos(ang) * radii[i] + bn * math.sin(ang) * radii[i] * squash
            ring.append(len(P['v']))
            P['v'].append(tuple(pts[i] + off))
        rings.append(ring)
    for i in range(n - 1):
        for j in range(segs):
            j1 = (j + 1) % segs
            P['f'].append([rings[i][j], rings[i + 1][j], rings[i + 1][j1], rings[i][j1]])
            P['m'].append(mat)
    for ring, pt, flip, on in ((rings[0], pts[0] - tans[0] * radii[0] * 0.5, True, cap_start),
                               (rings[-1], pts[-1] + tans[-1] * radii[-1] * 0.5, False, cap_end)):
        if not on:
            continue
        c = len(P['v'])
        P['v'].append(tuple(pt))
        for j in range(segs):
            j1 = (j + 1) % segs
            P['f'].append([c, ring[j1], ring[j]] if flip else [c, ring[j], ring[j1]])
            P['m'].append(mat)
    return P


def prism(poly, z0, z1, mat, outline=True, round_iters=2):
    """Prism from a closed 2D polygon in the XY plane, extruded from z0 to z1 (corners rounded)."""
    pts = chaikin_closed(poly, round_iters) if round_iters else list(poly)
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    P = new_part(outline, smooth=False)
    P['v'].append((cx, cy, z1))
    P['v'].append((cx, cy, z0))
    for (x, y) in pts:
        P['v'].append((x, y, z1))
    for (x, y) in pts:
        P['v'].append((x, y, z0))
    for i in range(n):
        j = (i + 1) % n
        P['f'].append([0, 2 + i, 2 + j]); P['m'].append(mat)
        P['f'].append([1, 2 + n + j, 2 + n + i]); P['m'].append(mat)
        P['f'].append([2 + i, 2 + n + i, 2 + n + j, 2 + j]); P['m'].append(mat)
    return P


def scale_part(P, s):
    return xform(P, Matrix.Diagonal(Vector((s[0], s[1], s[2], 1.0))))


def gaffer_wrap(r, y0, y1, mat='gaffer', laps=5, segs=10, bump=0.18):
    """Lumpy tape wrap around Y between y0 and y1 (outer radius r)."""
    prof = [(0, y0), (r * 0.92, y0)]
    h = y0
    step = (y1 - y0) / laps
    for i in range(laps):
        prof += [(r, h + step * 0.25), (r * (1 + bump), h + step * 0.55), (r, h + step * 0.85)]
        h += step
    prof += [(r * 0.92, y1), (0, y1)]
    pts, tg = chaikin(prof, [mat] * (len(prof) - 1), 1)
    return lathe(pts, tg, segs, 'y')


# ---------------------------------------------------------------- scene
def fit_camera(objs, el, az, pad=1.10):
    """Orthographic camera looking at the objects from (el, az); ortho scale fitted to the bbox."""
    e, a = math.radians(el), math.radians(az)
    d = Vector((math.cos(e) * math.sin(a), math.sin(e), math.cos(e) * math.cos(a)))   # target -> camera
    f = -d
    r = f.cross(Vector((0, 1, 0))).normalized()
    u = r.cross(f)
    lo = [1e9, 1e9]
    hi = [-1e9, -1e9]
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            for k, ax in enumerate((r, u)):
                s = w.dot(ax)
                lo[k] = min(lo[k], s)
                hi[k] = max(hi[k], s)
    cr, cu = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    target = r * cr + u * cu
    ortho = max(hi[0] - lo[0], hi[1] - lo[1]) * pad
    return target, d, f, r, u, ortho


def setup_scene(objs, el=18.0, az=-28.0, pad=1.10):
    target, d, f, r, u, ortho = fit_camera(objs, el, az, pad)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.cycles.filter_width = 0.8
    sc.render.resolution_x = pc.RES
    sc.render.resolution_y = pc.RES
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
    cam = bpy.data.cameras.new('cam')
    cam.type = 'ORTHO'
    cam.ortho_scale = ortho
    cam.clip_end = 50
    co = bpy.data.objects.new('cam', cam)
    sc.collection.objects.link(co)
    co.location = target + d * 4.0
    co.rotation_euler = Matrix(((r.x, u.x, -f.x), (r.y, u.y, -f.y), (r.z, u.z, -f.z))).to_euler()
    sc.camera = co
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy = math.pi
    sun.angle = math.radians(1.0)
    so = bpy.data.objects.new('sun', sun)
    sc.collection.objects.link(so)
    so.rotation_euler = SUN_DIR.to_track_quat('Z', 'Y').to_euler()
    return sc


def make_palette_image(MATS, HEX, boost=1.0):
    """4x4 grid of flat swatches (256 px). Returns (image, {material name: (u, v)})."""
    n, cell = 4, 64
    img = bpy.data.images.new('palette', n * cell, n * cell, alpha=False)
    img.colorspace_settings.name = 'Non-Color'          # write the sRGB bytes as they are
    px = [0.0] * (n * cell * n * cell * 4)
    uv = {}
    for i, m in enumerate(MATS):
        cx, cy = i % n, i // n
        h = HEX[m].lstrip('#')
        r, g, b = [min(1.0, int(h[k:k + 2], 16) / 255 * boost) for k in (0, 2, 4)]
        uv[m] = ((cx + 0.5) / n, (cy + 0.5) / n)
        for y in range(cell):
            row = ((cy * cell + y) * n * cell + cx * cell) * 4
            for x in range(cell):
                o = row + x * 4
                px[o:o + 4] = [r, g, b, 1.0]
    img.pixels.foreach_set(px)
    img.pack()
    img.colorspace_settings.name = 'sRGB'
    return img, uv


def export_glb(name, workdir, obj, grip, MATS, HEX, matrix, boost=1.0):
    """One mesh (single material = palette texture) + the 'grip' empty, glTF axes = our axes (+Y up).
    `matrix` re-poses the model to the game's convention (see WEAPON_FX in src/scene/weapons/tokens.ts)."""
    img, uvmap = make_palette_image(MATS, HEX, boost)
    me = obj.data
    names = [m.name for m in me.materials]
    uvl = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        u, v = uvmap[names[poly.material_index]]
        for li in poly.loop_indices:
            uvl.data[li].uv = (u, v)
        poly.material_index = 0
    me.materials.clear()
    mat = bpy.data.materials.new('weapon')
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = img
    tex.interpolation = 'Closest'
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 1.0
    me.materials.append(mat)
    obj.parent = None
    grip.parent = None
    me.transform(matrix)
    me.update()
    grip.location = matrix @ grip.location
    for o in bpy.data.objects:
        o.select_set(False)
    obj.select_set(True)
    grip.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = os.path.join(workdir, f'{name}-raw.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=False,
                              export_apply=True, export_texcoords=True, export_normals=True,
                              export_cameras=False, export_lights=False, export_animations=False)
    print('GLB', path)


def finish(name, workdir, here, parts, MATS, HEX, shiny, hull_default, grip, el, az, pad=1.10, glb=None, glb_boost=1.0):
    """Build, render the three passes, write info; optionally export the game glb (`glb` = 3x3 matrix)."""
    os.makedirs(workdir, exist_ok=True)
    mats = pc_mats[0]
    hull_mat = pc_mats[1]
    obj, hobj = build_objects(parts, MATS, mats, hull_default, name)
    gripobj = add_grip(grip, obj)
    hobj.parent = obj
    hobj.data.materials.append(hull_mat)
    bpy.context.view_layer.update()
    setup_scene([obj, hobj], el, az, pad)
    passes = {
        'flat': {'palette': {k: hexlin(v) for k, v in HEX.items()}, 'outline': hexlin('#15161A')},
        'mask': {'palette': {k: ((1 if k in shiny else 0),) * 3 + (1.0,) for k in HEX}, 'outline': None},
    }
    run_passes(workdir, name, mats, hull_mat, hobj, passes)
    info = {'name': name, 'tris': tri_count(parts), 'tris_hull': tri_count(parts, only_outline=True),
            'materials': len(MATS)}
    json.dump(info, open(os.path.join(workdir, f'{name}-info.json'), 'w'))
    hobj.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(workdir, f'{name}_D.blend'))   # not in the repo: the scripts are the source
    if glb is not None:
        bpy.data.objects.remove(hobj)       # the game draws its own outline hull
        export_glb(name, workdir, obj, gripobj, MATS, HEX, glb.to_4x4() if hasattr(glb, 'to_4x4') else glb, glb_boost)
    print('DONE', info)


pc_mats = [None, None]


def begin(MATS):
    clean_scene()
    pc_mats[0] = make_materials(MATS)
    pc_mats[1] = make_hull_material()
