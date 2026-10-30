"""Rendus des personnages du gymnase (lot A) : fiches pleine hauteur, gros plans de detail, bande de combat, au meme eclairage que les rendus de jeu.
Lancer :  blender -b --factory-startup --python tools/maps-blender/gym3_persos_rendu.py -- <mode> [--out=<dossier>] [--only=a,b]
Modes :   mesures  rendus pour gym3_persos_mesures.py : alignes (tous), vide (aucun), solo_<perso> (un seul) ; meme camera, meme eclairage, sortie dans --out
          fiches   4 personnages x 4 vues (face, dos, profil, trois-quarts) en pleine hauteur, 1000 x 1400
          details  gros plans 1600 x 900 : manches et mains, genoux, ceinture, bas de cape, tete, du heros et des bots
          bande    heros + 4 bots (Charger, Shooter, Heavy, Lobber si le modele existe) sur l'etoile du ring, camera de jeu, 1600 x 900 et 832 x 384, puis la meme scene en gris
Sortie par defaut : reports/arenes-v1/assets-3d/lot-a/apres/ (ces rendus bruts sont ignores par git ; seules les planches du rapport sont versionnees).
Aucune lecture de .env, aucun appel reseau. Ne modifie ni la scene du gymnase ni ses textures.
"""
import os, sys, math, json
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
MODE = args[0] if args else 'fiches'
OUT_ARG = next((a.split('=', 1)[1] for a in args if a.startswith('--out=')), None)
STUDIO = '--studio' in args      # cache le gymnase : personnages seuls sur fond gris clair (debug de la coque)
HIDE = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--hide=')), [])      # cache les pieces sources dont le nom contient l'un de ces mots (on ne voit plus que leur coque)
INK_DBG = next((a.split('=', 1)[1] for a in args if a.startswith('--ink=')), None)      # couleur de debug du contour (ex. --ink=FF00FF) pour voir ou passe la coque
ONLY = next((a.split('=', 1)[1].split(',') for a in args if a.startswith('--only=')), None)
import gym3
from gym3 import *
from char_lib import character, place_char
OUTD = OUT_ARG or os.path.join(REPO, 'reports', 'arenes-v1', 'assets-3d', 'lot-a', 'apres')
os.makedirs(OUTD, exist_ok=True)

# memes appels que audit_gym_assets.py : les teintes passees ici sont celles d'AVANT ; char_lib les remplace par les profils du lot A (option B) pour les bots
ROSTER = [('hero', 'knight', '#AF430B', 1.8, 'idle', 0), ('charger', 'rogue_hooded', '#1F78C8', 1.65, 'run', 6),
          ('heavy', 'barbarian', '#2B3A9E', 2.25, 'idle', 0), ('shooter', 'mage', '#0A5C99', 1.6, 'cast', 4)]
EXTRA = [('lobber', 'skeleton_mage', '#0A5C99', 1.8, 'idle', 0)]


def build_roster(extra=False):
    out = {}
    for key, model, tint, h, act, fr in ROSTER + (EXTRA if extra else []):
        try: out[key] = character(model, tint, h, act, fr); out[key]['h'] = h
        except Exception as e:
            print('PERSO SANS MODELE', key, model, repr(e)[:120])
    return out


def show(r, on):
    r.hide_render = not on
    for c in r.children: c.hide_render = (not on) or (c.type == 'MESH' and not c.name.endswith('_hull') and any(h in c.name for h in HIDE))


def lights_for(P):
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    rim.location = G(P[0] + 2, P[1] + 3.8, P[2] + 2); rim.rotation_euler = (Vector(G(P[0], P[1] + 1, P[2])) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    key.location = G(P[0] - 2, P[1] + 5.2, P[2] - 3); key.rotation_euler = (Vector(G(P[0], P[1] + 1, P[2])) - key.location).to_track_quat('-Z', 'Y').to_euler()
    return rim, key


def cam_around(root, zf, dist, az, el, fov, W, H, name):
    """Camera autour du personnage : zf = hauteur visee (fraction de sa taille), az = 0 face, 90 son cote droit (pour lui), 180 dos."""
    bpy.context.view_layer.update()
    M = root.matrix_world.to_3x3(); fwd = (M @ Vector((0, -1, 0))).normalized(); right = (M @ Vector((1, 0, 0))).normalized()
    h = root['h']; tgt = root.matrix_world.translation + Vector((0, 0, h * zf))
    a = math.radians(az); e = math.radians(el)
    d = (fwd * math.cos(a) + right * math.sin(a)) * math.cos(e) + Vector((0, 0, math.sin(e)))
    return make_cam(name, tgt + d * dist, tgt, W, H, fov)


def run_fiches(ch):
    for key, r in ch.items():
        if ONLY and key not in ONLY: continue
        for k in ch.values(): show(k, False)
        show(r, True); P = (0.0, RING_Y, 0.0); place_char(r, P, (0, 6)); rim, key_l = lights_for(P)
        for vue, az in (('face', 0), ('dos', 180), ('profil', 90), ('34', 38)):
            c = cam_around(r, 0.5, r['h'] * 2.3, az, 8, 30, 1000, 1400, 'cam_f')
            render(c, os.path.join(OUTD, f'fiche_{key}_{vue}.png'), 1000, 1400); bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.objects.remove(rim, do_unlink=True); bpy.data.objects.remove(key_l, do_unlink=True)
    print('fiches finies')


# (nom, perso, hauteur visee, distance en hauteurs de perso, azimut, elevation, fov)
DETAILS = [('d01_manches_mains_face', 'hero', 0.58, 0.55, 0, 6, 34), ('d02_manche_dos', 'hero', 0.62, 0.55, 150, 8, 34), ('d03_genoux_face', 'hero', 0.30, 0.55, 20, 6, 34),
           ('d04_ceinture_face', 'hero', 0.52, 0.45, 0, 4, 34), ('d05_cape_bas_dos', 'hero', 0.30, 0.6, 180, 10, 34), ('d06_cape_profil', 'hero', 0.45, 0.8, 90, 8, 34),
           ('d07_torse_face', 'hero', 0.68, 0.5, 15, 10, 34), ('d08_jambes_dos', 'hero', 0.25, 0.55, 165, 6, 34), ('d09_tete_profil', 'hero', 0.88, 0.40, 70, 8, 30),
           ('d10_heavy_ceinture_bouclier', 'heavy', 0.50, 0.55, -25, 6, 34), ('d11_heavy_dos', 'heavy', 0.55, 0.65, 160, 8, 34),
           ('d16_pieds_face', 'hero', 0.08, 0.40, 0, 22, 34), ('d17_pieds_profil', 'hero', 0.08, 0.40, 90, 10, 34),
           ('d12_charger_manches', 'charger', 0.55, 0.55, 20, 6, 34), ('d13_charger_cape_dos', 'charger', 0.45, 0.60, 180, 8, 34),
           ('d14_shooter_manches', 'shooter', 0.55, 0.55, -20, 6, 34), ('d15_shooter_cape_dos', 'shooter', 0.45, 0.60, 180, 8, 34)]


def run_details(ch):
    P = (0.0, RING_Y, 0.0)
    for nm, who, zf, dh, az, el, fov in DETAILS:
        if ONLY and nm not in ONLY or who not in ch: continue
        r = ch[who]
        for k in ch.values(): show(k, False)
        show(r, True); place_char(r, P, (0, 6)); rim, key_l = lights_for(P)
        c = cam_around(r, zf, r['h'] * dh * 2.2, az, el, fov, 1600, 900, 'cam_d')
        render(c, os.path.join(OUTD, nm + '.png'), 1600, 900); bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.objects.remove(rim, do_unlink=True); bpy.data.objects.remove(key_l, do_unlink=True)
    print('details finis')


def run_bande(ch):
    """Heros + bots alignes sur l'etoile du ring, vus par la camera du jeu."""
    Pc = {'hero': (0.0, RING_Y, -4.0), 'charger': (-3.4, RING_Y, 3.0), 'shooter': (0.4, RING_Y, 5.2), 'heavy': (3.4, RING_Y, 3.2), 'lobber': (-1.2, RING_Y, 1.0)}
    for k in ch.values(): show(k, True)
    for key, r in ch.items(): place_char(r, Pc[key], (0.0, -4.0) if key != 'hero' else (0.0, 4.0))
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key_l = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    P, O = Pc['hero'], (0.0, RING_Y, 3.4)
    dv = Vector((O[0] - P[0], 0, O[2] - P[2])); dv.normalize(); rp_ = Vector(O) + dv * 3.2; rim.location = G(rp_.x, O[1] + 3.8, rp_.z)
    rim.rotation_euler = (Vector(G((P[0] + O[0]) / 2, P[1] + 1.0, (P[2] + O[2]) / 2)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    kp = Vector(P) - dv * 4.0; key_l.location = G(kp.x, P[1] + 5.2, kp.z); key_l.rotation_euler = (Vector(G(P[0], P[1] + 1.0, P[2])) - key_l.location).to_track_quat('-Z', 'Y').to_euler()
    for (W_, H_, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
        c = game_cam('cam_bande' + suf, P, O, W_, H_); render(c, os.path.join(OUTD, f'bande{suf}.png'), W_, H_)
    # vue de face des quatre bots et du heros, camera basse, pour la lecture des formes et des signaux
    row = {'hero': -4.4, 'charger': -2.2, 'heavy': 0.0, 'shooter': 2.2, 'lobber': 4.4}
    for key, r in ch.items(): place_char(r, (row[key], RING_Y, 0.0), (row[key], 9.0))
    c = make_cam('cam_row', G(0.0, RING_Y + 1.5, -7.5), G(0.0, RING_Y + 1.0, 0.0), 1600, 900, 38)
    # la camera regarde vers +z (sud) : les personnages regardent vers +z aussi (dos a nous) -> on les retourne vers la camera
    for key, r in ch.items(): place_char(r, (row[key], RING_Y, 0.0), (row[key], 9.0))
    c.location = G(0.0, RING_Y + 1.5, 7.5); c.rotation_euler = (Vector(G(0.0, RING_Y + 1.0, 0.0)) - c.location).to_track_quat('-Z', 'Y').to_euler()
    render(c, os.path.join(OUTD, 'alignes.png'), 1600, 900)
    print('bande finie')


def run_mesures(ch):
    """Camera de face sur les personnages alignes sur l'etoile : un rendu avec tous, un a vide, un par personnage (les masques s'obtiennent par difference avec le vide)."""
    row = {'hero': -4.4, 'charger': -2.2, 'heavy': 0.0, 'shooter': 2.2, 'lobber': 4.4}
    for key, r in ch.items(): place_char(r, (row[key], RING_Y, 0.0), (row[key], 9.0))
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key_l = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    rim.location = G(2.0, RING_Y + 3.8, 2.0); rim.rotation_euler = (Vector(G(0, RING_Y + 1, 0)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
    key_l.location = G(0.0, RING_Y + 5.2, -4.0); key_l.rotation_euler = (Vector(G(0, RING_Y + 1, 0)) - key_l.location).to_track_quat('-Z', 'Y').to_euler()
    c = make_cam('cam_mes', G(0.0, RING_Y + 1.5, 7.5), G(0.0, RING_Y + 1.0, 0.0), 1600, 900, 38)
    for k in ch.values(): show(k, True)
    render(c, os.path.join(OUTD, 'alignes.png'), 1600, 900)
    for k in ch.values(): show(k, False)
    render(c, os.path.join(OUTD, 'vide.png'), 1600, 900)
    for key, r in ch.items():       # chaque personnage seul au centre eclaire de l'etoile : meme eclairage, meme fond pour tous (mesures et paires)
        place_char(r, (0.0, RING_Y, 0.0), (0.0, 9.0)); show(r, True); render(c, os.path.join(OUTD, f'solo_{key}.png'), 1600, 900); show(r, False)
    print('mesures finies')


def main():
    build_scene()
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
    ch = build_roster(extra=(MODE in ('bande', 'mesures')))
    if STUDIO:
        for o in bpy.data.objects:
            if o.type == 'MESH' and (not o.users_collection or o.users_collection[0].name != 'Fighters'): o.hide_render = True
        w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and not o.name.endswith('_hull') and any(h in o.name for h in HIDE): o.hide_render = True
    if INK_DBG == 'parts':      # une couleur par piece : on voit quelle coque dessine quel trait
        cols = {'Head': 'FF00FF', 'Skull': 'FF00FF', 'Body': '00FFFF', 'Arm': '00FF00', 'Leg': 'FFFF00', 'Cape': '0000FF', 'Shield': 'FF8800'}
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.endswith('_hull'):
                col = next((c for k, c in cols.items() if k in o.name), 'FFFFFF'); gm = glow_mat('dbg_' + col, '#' + col, 1.0); gm.use_backface_culling = True; o.data.materials.clear(); o.data.materials.append(gm)
    elif INK_DBG:
        m_ = bpy.data.materials.get('M_ink')
        if m_: m_.node_tree.nodes['Emission'].inputs[0].default_value = srgb('#' + INK_DBG)
    for r in ch.values(): show(r, False)
    {'fiches': run_fiches, 'details': run_details, 'bande': run_bande, 'mesures': run_mesures}[MODE](ch)


main()
