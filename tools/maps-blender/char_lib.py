"""Vrais personnages du jeu (KayKit, CC0) pour les rendus des arenes : decodes (meshopt) puis figes dans une pose, teintes en couleur unie,
armes retirees, contour d'encre. Meme code que la piscine (pool.py), range ici pour etre partage sans toucher pool.py.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
from pool_lib import *
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ personnages du jeu (KayKit, CC0) : decodes puis poses
CHAR_DIR = os.path.join(os.environ.get('TEMP', '/tmp'), 'pool_chars')
KEEP = ('Body', 'Arm', 'Leg', 'Head', 'Cape')
def decoded(name):
    import subprocess
    os.makedirs(CHAR_DIR, exist_ok=True); dst = os.path.join(CHAR_DIR, name + '.glb')
    if not os.path.exists(dst):
        subprocess.run(['node', os.path.join(HERE, 'pool_decode_glb.mjs'), os.path.join(REPO, 'public', 'assets', 'characters', name + '.glb'), dst], check=True)
    return dst

def tinted_char_mat(objs, tint):
    """Materiau image : la palette KayKit passee en niveaux de gris puis multipliee par la teinte (le heros reste rouge, les bots jaunes) ; la tete garde l'image d'origine."""
    import numpy as np
    src = None
    for o in objs:
        if o.type == 'MESH' and 'Head' in o.name and o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree:
            for n in o.data.materials[0].node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: src = n.image
    key = 'char_' + tint.lstrip('#') + '_' + (src.name if src else 'x')
    if key in MATS: return MATS[key]
    w, h = src.size; px = np.array(src.pixels[:], dtype=np.float32).reshape(h, w, 4)
    lum = px[..., 0] * 0.2126 + px[..., 1] * 0.7152 + px[..., 2] * 0.0722
    tc = np.array([int(tint.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    q = np.where(lum < 0.30, 0.72, np.where(lum < 0.62, 0.95, 1.2))                  # 3 tons nets (ombre, base, eclat), couleur proche de la teinte demandee
    out = np.clip(q[..., None] * tc[None, None, :], 0, 1)
    img = bpy.data.images.new(key, w, h, alpha=True); img.colorspace_settings.name = 'sRGB'
    arr = np.dstack([out, np.ones((h, w))]).astype(np.float32); img.pixels.foreach_set(arr.ravel()); img.pack()
    m = bpy.data.materials.new('M_' + key); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); tx = nt.nodes.new('ShaderNodeTexImage')
    tx.image = img; tx.interpolation = 'Closest'; bs.inputs['Roughness'].default_value = 0.85
    for n_ in ('Specular IOR Level', 'Specular'):
        if n_ in bs.inputs: bs.inputs[n_].default_value = 0.0
    nt.links.new(tx.outputs['Color'], bs.inputs['Base Color']); nt.links.new(bs.outputs[0], o_.inputs[0]); MATS[key] = m; return m

def character(name, tint, height, action='idle', frame=0):
    """Importe le personnage, ne garde que le corps (sans armes ni boucliers), le fige dans la pose, le teinte en couleur unie
    (la tete garde sa texture : visage) et le met a la taille voulue. Retourne la racine (un Empty) a placer."""
    before = set(bpy.data.objects.keys()); acts0 = set(bpy.data.actions.keys())
    bpy.ops.import_scene.gltf(filepath=decoded(name))
    new = [bpy.data.objects[k] for k in bpy.data.objects.keys() if k not in before]
    rig = next(o for o in new if o.type == 'ARMATURE')
    acts = [bpy.data.actions[k] for k in bpy.data.actions.keys() if k not in acts0]
    act = next((a for a in acts if a.name.startswith(action)), acts[0])
    rig.animation_data_create(); rig.animation_data.action = act
    try: rig.animation_data.action_slot = act.slots[0]
    except Exception: pass
    bpy.context.scene.frame_set(int(act.frame_range[0] + frame)); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    root = bpy.data.objects.new('char_' + name, None); collection('Fighters').objects.link(root)
    mat = tinted_char_mat(new, tint); ink = ink_mat(); parts = []
    for o in new:
        if o.type != 'MESH': continue
        if not any(k in o.name for k in KEEP) or 'Helmet' in o.name or 'Hat' in o.name:
            bpy.data.objects.remove(o, do_unlink=True); continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        me.transform(o.matrix_world)
        o.modifiers.clear(); o.parent = None; o.data = me; o.matrix_world = Matrix.Identity(4); o.vertex_groups.clear()
        if 'Head' not in o.name: me.materials.clear(); me.materials.append(mat)
        me.materials.append(ink)
        s = o.modifiers.new('Outline', 'SOLIDIFY'); s.thickness = 0.06; s.offset = 1; s.use_flip_normals = True; s.use_rim = False; s.material_offset = len(me.materials) - 1
        for c in list(o.users_collection): c.objects.unlink(o)
        collection('Fighters').objects.link(o); parts.append(o)
    bpy.data.objects.remove(rig, do_unlink=True)
    lo, hi = 1e9, -1e9
    for o in parts:
        for v in o.data.vertices: lo = min(lo, v.co.z); hi = max(hi, v.co.z)
    k = height / max(hi - lo, 1e-3)
    for o in parts: o.parent = root; o.location.z -= lo
    root.scale = (k, k, k); root.rotation_mode = 'XYZ'
    return root

FACING = math.pi / 2     # le modele regarde vers -y de Blender : +90 degres le met face a +x

def place_char(root, P, face):
    root.location = G(*P); d = Vector((face[0] - P[0], -(face[1] - P[2]), 0))
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x) + FACING)

