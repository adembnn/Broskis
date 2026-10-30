"""Vrais personnages du jeu (KayKit, CC0) pour les rendus des arenes : decodes (meshopt) puis figes dans une pose, palette en aplats, armes retirees, contour d'encre propre.
Lot A du chantier « assets 3D du gymnase » : le contour est calcule par champ de distance (gym3_hull.py), les maillages sont soudes et lisses (gym3_persos_forme.py), les couleurs et tailles viennent
des profils (gym3_persos_profils.py : option B pour les bots, vermillon pour le heros). Meme code que la piscine (pool.py), range ici pour etre partage sans toucher pool.py.
Appel inchange : character(name, tint, height, action, frame) -> racine (un Empty) a placer avec place_char. Pour un bot, la teinte et la hauteur passees par l'appelant sont REMPLACEES par
celles du profil (options B de la planche de bots) ; pour tout autre modele (le heros), `tint` est la couleur du tissu et `height` la taille.
Un modele de heros hors du depot (The Local Kid, branche hero/local-kid) se charge en posant GYM_CHAR_DIR=<dossier contenant <name>.glb>.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
from pool_lib import *
from gym3_hull import weld_hull
import gym3_persos_forme as F
import gym3_persos_profils as P
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ personnages du jeu (KayKit, CC0) : decodes puis poses
CHAR_DIR = os.path.join(os.environ.get('TEMP', '/tmp'), 'pool_chars')
HULL_TRIS = (('body', 1500), ('torso', 1500), ('hoodie', 900), ('localkid_head', 800), ('head', 900), ('skull', 800), ('limbs', 700), ('mask', 400), ('cape', 250), ('shield', 330), ('leg', 250))    # triangles de coque par piece (budget du personnage : < 8 000 coques comprises ; Body = torse + bras fusionnes)


def _source_glb(name):
    dirs = [os.environ.get('GYM_CHAR_DIR'), os.path.join(REPO, 'public', 'assets', 'characters')]
    for d in dirs:
        if d and os.path.exists(os.path.join(d, name + '.glb')): return os.path.join(d, name + '.glb')
    raise FileNotFoundError(name + '.glb')


def decoded(name):
    import subprocess
    src = _source_glb(name)
    os.makedirs(CHAR_DIR, exist_ok=True); dst = os.path.join(CHAR_DIR, name + '.glb')
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        subprocess.run(['node', os.path.join(HERE, 'pool_decode_glb.mjs'), src, dst], check=True)
    return dst


def character(name, tint, height, action='idle', frame=0):
    """Importe le personnage, ne garde que le corps (sans armes), le fige dans la pose, soude et lisse ses maillages, peint sa palette en aplats (profil du type),
    le met a la taille voulue et lui pose un contour d'encre d'epaisseur constante en metres. Retourne la racine (un Empty) a placer."""
    spec = P.profile(name, tint, height); height = spec['h']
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
    src_img = P.source_image(new); ink = ink_mat(); parts = []
    native = not P.is_kaykit(src_img)          # atlas hors KayKit (The Local Kid) : materiaux et normales d'origine gardes
    mats = {} if native else {m: P.palette_material(src_img, spec, m, MATS) for m in ('body', 'head')}
    sh = next((o for o in new if o.type == 'MESH' and P.wants_shield(o, spec)), None)
    if sh is not None and not native: mats['shield'] = P.palette_material(src_img, spec, 'shield', MATS, face=P.face_cell(sh.data))
    for o in new:
        if o.type != 'MESH': continue
        shield = P.wants_shield(o, spec)
        if not (P.is_body_part(o) or shield):
            bpy.data.objects.remove(o, do_unlink=True); continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        hand = o.matrix_world.translation.copy(); me.transform(o.matrix_world)
        o.modifiers.clear(); o.parent = None; o.data = me; o.matrix_world = Matrix.Identity(4); o.vertex_groups.clear()
        if not native: F.clean_part(me)
        if 'Cape' in o.name: F.hem_cape(me)
        if shield: F.aim_shield(me, hand, (0, -1, 0))         # bouclier leve face a l'adversaire (le modele regarde vers -y), pivot = la main
        if shield: F.add_shield_rim(me)
        if not native: me.materials.clear(); me.materials.append(mats['shield'] if shield else mats['head'] if any(k in o.name for k in ('Head', 'Skull', 'Jaw', 'Eyes')) else mats['body'])
        if shield: me.materials.append(solid_mat('shield_rim', spec['shield'], 0.8))      # liseré clair du bouclier (indice 1)
        for c in list(o.users_collection): c.objects.unlink(o)
        collection('Fighters').objects.link(o); parts.append((o, shield))
    bpy.data.objects.remove(rig, do_unlink=True)
    lo, hi = 1e9, -1e9
    for o, sh in parts:
        if sh: continue
        for v in o.data.vertices: lo = min(lo, v.co.z); hi = max(hi, v.co.z)
    k = height / max(hi - lo, 1e-3); wx = spec['wx']
    t_local = max(P.INK_M / (k * (1 + wx) / 2), 0.042)          # contour de meme epaisseur en metres pour tous les personnages (largeur de la racine comprise) ; plancher local 0,042 (le Heavy, grand et large, en tombe sinon plus bas : contour trop mince et sous le seuil de gym3_checks)
    for o, sh in parts:
        o.parent = root; o.location.z -= lo
    # torse et bras ne font plus qu'un maillage (meme materiau) : une seule coque, donc pas de fentes noires entre manche et torse (vues de profil), et gym3_checks compare la coque a toute sa source
    trunk = [o for o, sh in parts if any(k in o.name for k in ('Body', 'Torso')) and not sh]; arms = [o for o, sh in parts if 'Arm' in o.name and not sh]
    if trunk and arms:
        bm = bmesh.new(); bm.from_mesh(trunk[0].data)
        for o in arms: bm.from_mesh(o.data)
        bm.to_mesh(trunk[0].data); bm.free(); trunk[0].data.update()
        for o in arms: bpy.data.objects.remove(o, do_unlink=True)
        parts = [(o, sh) for o, sh in parts if o not in arms]
    vox = min(0.012, t_local / 4)
    for o, sh in parts:
        tris = next((t for key, t in HULL_TRIS if key in o.name.lower()), 250)
        weld_hull(o, t_local, ink, o.name + '_hull', tris=tris, voxel=vox, floor_z=(None if sh else lo))
    root.scale = (k * wx, k, k); root.rotation_mode = 'XYZ'
    return root

FACING = math.pi / 2     # le modele regarde vers -y de Blender : +90 degres le met face a +x

def place_char(root, P_, face):
    root.location = G(*P_); d = Vector((face[0] - P_[0], -(face[1] - P_[2]), 0))
    root.rotation_euler = (0, 0, math.atan2(d.y, d.x) + FACING)
