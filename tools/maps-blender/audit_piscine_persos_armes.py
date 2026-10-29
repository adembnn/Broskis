"""Audit piscine : rendus isoles 768x768 (vues a et b) des personnages et des armes 3D chargeables dans l'arene.
Personnages : GLB KayKit decompresses (node tools/maps-blender/pool_decode_glb.mjs, meshopt) ; accessoires de main masques sauf casque et cape ; SANS le contour d'encre,
que le moteur ajoute a l'execution (coque `__encre` : voir captures du moteur). Armes : public/assets/armes3d/*.glb decompresses de meme dans <tmp>/armes/.
Lancer : blender -b --factory-startup --python audit_piscine_persos_armes.py -- --out <dossier absolu> --tmp <dossier des glb decompresses>
"""
import bpy, sys, os, math, glob
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d
OUT = os.path.abspath(opt('--out')); TMP = os.path.abspath(opt('--tmp'))
os.makedirs(OUT, exist_ok=True)
SIZE = 768

JOBS = [(f'perso_{n}', os.path.join(TMP, f'{n}.glb')) for n in ('knight', 'rogue_hooded')]
JOBS += [(f'arme_{os.path.basename(p)[:-4]}', p) for p in sorted(glob.glob(os.path.join(TMP, 'armes', '*.glb')))]
HIDE_HAND = ('1H_Sword', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield', 'Round_Shield', 'Spike_Shield', '1H_Sword_Offhand', 'Knife', 'Knife_Offhand', '1H_Crossbow', '2H_Crossbow', 'Throwable')

def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for b in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures, bpy.data.actions):
        for x in list(b):
            b.remove(x)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
try:
    sc.eevee.taa_render_samples = 32
except Exception:
    pass
sc.render.resolution_x = SIZE; sc.render.resolution_y = SIZE; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.36, 0.38, 0.41, 1); bg.inputs['Strength'].default_value = 1.1
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(35))
fill = bpy.data.lights.new('fill', 'SUN'); fill.energy = 0.9
fo = bpy.data.objects.new('fill', fill); sc.collection.objects.link(fo); fo.rotation_euler = (math.radians(60), 0, math.radians(215))
cd = bpy.data.cameras.new('cam'); cd.angle = math.radians(40); cd.clip_start = 0.01; cd.clip_end = 500
cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
KEEP = {so, fo, cam}

for name, path in JOBS:
    for o in list(bpy.data.objects):
        if o not in KEEP:
            bpy.data.objects.remove(o, do_unlink=True)
    for b in (bpy.data.meshes, bpy.data.materials):
        for x in list(b):
            b.remove(x)
    bpy.ops.import_scene.gltf(filepath=path)
    for m in bpy.data.materials:
        m.use_backface_culling = False
        pb = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if pb:
            pb.inputs['Roughness'].default_value = 0.92
            if 'Metallic' in pb.inputs: pb.inputs['Metallic'].default_value = 0.0
    objs = [o for o in bpy.data.objects if o not in KEEP]
    if name.startswith('perso_'):
        for o in objs:
            if o.type == 'MESH' and any(o.name.startswith(h) for h in HIDE_HAND) or o.name in HIDE_HAND:
                o.hide_render = True
    meshes = [o for o in objs if o.type == 'MESH' and not o.hide_render]
    lo = Vector((1e9,) * 3); hi = Vector((-1e9,) * 3)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        eo = o.evaluated_get(dg)
        for c in eo.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z))); hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)))
    c = (lo + hi) / 2; rad = max((hi - lo).length / 2, 0.05); dist = rad / math.sin(math.radians(20)) * 0.85
    for tag, v in (('a', Vector((0.62, -0.78, 0.30))), ('b', Vector((-0.66, 0.74, 0.30)))):
        loc = c + v.normalized() * dist
        cam.location = loc; cam.rotation_euler = (c - loc).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, f'{name}_{tag}.png')
        bpy.ops.render.render(write_still=True)
    print('ok', name, len(meshes), 'meshes', flush=True)
print('FINI')
