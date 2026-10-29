"""Gymnase v3 : rendus fixes (cameras du jeu, vues d'ensemble, gros plans), mesures et sortie de reports/arenes-v1/gymnase/. main() est appele par gym3.py.
"""
from gym3_common import *
from gym3_props_base import *
from gym3_scene import *

# ------------------------------------------------------------------ rendus
def set_hidden(names_prefix, hide):
    for o in bpy.data.objects:
        if any(o.name.startswith(p) or p in o.name for p in names_prefix): o.hide_render = hide

HERO = (0.0, RING_Y, -4.0)
CAMLINES = []

def check_view(nm, P, O, cp):
    """La camera du jeu reste dans la salle, et rien d'autre que les combattants n'est touche par les rayons camera -> tete et torse des deux combattants."""
    inside = abs(cp.x) < HX - 0.2 and abs(cp.z) < HZ - 0.2 and cp.y < 7.2
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    res = []
    for who, T in (('heros', P), ('adversaire', O)):
        for hn, hh in (('torse', 1.0), ('tete', 1.5)):
            o = G(*cp); tgt = G(T[0], T[1] + hh, T[2]); d = tgt - o; dist = d.length; d.normalize()
            hit, loc, nrm, idx, ob, mat = bpy.context.scene.ray_cast(dg, o, d, distance=dist - 0.02)
            res.append(f'{who}/{hn} : ' + ('degage' if (not hit or ob.users_collection[0].name == 'Fighters') else f'masque par {ob.name} a {loc.z:.2f} m de haut'))
    CAMLINES.append(f'camera {nm} : ({cp.x:.1f}, {cp.y:.1f}, {cp.z:.1f}) {"dans la salle" if inside else "HORS DE LA SALLE"} ; ' + ' ; '.join(res))


def main():
    build_scene()
    hero = character('knight', '#AF430B', 1.8, 'idle')
    charger = character('rogue_hooded', '#1F78C8', 1.65, 'run', 6)
    heavy = character('barbarian', '#2B3A9E', 2.25, 'idle')
    shooter = character('mage', '#0A5C99', 1.6, 'cast', 4)
    rim = light('rim', 'SPOT', (0, 0, 8), RIM, (1.0, 0.92, 0.8), size=0.4, spot=50, blend=0.6, shadow=False)
    key = light('hero_key', 'SPOT', (0, 0, 8), KEY, (1.0, 0.95, 0.88), size=0.5, spot=30, blend=0.7, shadow=False)
    def show(r, on):
        r.hide_render = not on
        for c in r.children: c.hide_render = not on
    for m_ in bpy.data.materials:
        if m_.name == 'M_props': m_.use_backface_culling = True
    tris, per = stats()
    shots = [   # nom, joueur, adversaire (x, y, z) du plan ; le y suit le sol (ring a 1,13)
        ('combat1_ring', (0.0, RING_Y, -4.0), (-1.2, RING_Y, 4.4)),
        ('combat2_est', (11.4, 0.0, 0.6), (8.6, 0.0, -1.6)),
        ('combat3_couloir', (-10.6, 0.0, -9.2), (-4.2, 0.0, -9.6)),
        ('combat4_scene', (7.4, 0.0, 11.6), (1.0, STAGE_Y, 13.6)),
    ]
    camlog = []
    for nm, P, O in shots:
        if SHOTS and nm not in SHOTS and 'all' not in SHOTS: continue
        show(heavy, False); show(shooter, False); show(hero, True); show(charger, True)
        place_char(hero, P, (O[0], O[2])); place_char(charger, O, (P[0], P[2]))
        dv = Vector((O[0] - P[0], 0, O[2] - P[2])); dv.normalize(); rp_ = Vector(O) + dv * 3.2; rim.location = G(rp_.x, O[1] + 3.8, rp_.z)
        rim.rotation_euler = (Vector(G((P[0] + O[0]) / 2, P[1] + 1.0, (P[2] + O[2]) / 2)) - rim.location).to_track_quat('-Z', 'Y').to_euler()
        kp = Vector(P) - dv * 4.0; key.location = G(kp.x, P[1] + 5.2, kp.z); key.rotation_euler = (Vector(G(P[0], P[1] + 1.0, P[2])) - key.location).to_track_quat('-Z', 'Y').to_euler()
        cp, aim = game_cam_pos(P, O); camlog.append((nm, cp)); check_view(nm, P, O, cp)
        for (W_, H_, suf) in ((1600, 900, ''), (832, 384, '_832x384')):
            if (FAST and suf == '') or (AB and suf): continue
            c = game_cam('cam_' + nm + suf, P, O, W_, H_)
            if AB:       # variantes de reglage de rendu pour les A/B de la passe d'artefacts (samples, filtre, interpolation)
                for im_ in bpy.data.images: pass
                for m_ in bpy.data.materials:
                    if m_.use_nodes:
                        for n_ in m_.node_tree.nodes:
                            if n_.type == 'TEX_IMAGE': n_.interpolation = os.environ.get('GYM_INTERP', 'Linear') if n_.image and n_.image.filepath.endswith(('terrain.png', 'props.png', 'decals.png')) else n_.interpolation
                bpy.context.scene.render.filter_size = float(os.environ.get('GYM_FILTER', '1.5'))
                os.makedirs(os.path.join(OUT, 'ab'), exist_ok=True)
                render(c, os.path.join(OUT, 'ab', f'{AB}.png'), W_, H_, samples=int(os.environ.get('GYM_SAMPLES', '48'))); continue
            render(c, os.path.join(OUT, f'{nm}{suf}.png'), W_, H_)
    if not SHOTS or 'affiche' in SHOTS or 'all' in SHOTS:
        for r_ in (hero, charger, heavy, shooter): show(r_, True)
        rim.hide_render = True
        place_char(hero, HERO, (0, 10)); place_char(charger, (-5, 0, 10.5), (0, -4)); place_char(heavy, (5, 0, 10.5), (0, -4)); place_char(shooter, (0, STAGE_Y, 13.5), (0, -4))
        set_hidden(['ceiling'], True)
        wide = make_cam('cam_wide', G(16.4, 5.6, -13.8), G(-2.0, 0.8, 4.5), 1600, 900, 64)
        render(wide, os.path.join(OUT, 'affiche.png'), 1600, 900)
        if not FAST:
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling', 'bunting'], True)
            top = make_cam('cam_top', G(0, 60, 0), G(0, 0, 0), 1600, 900, 40, ortho=44); top.rotation_euler = (0, 0, 0); top.data.clip_start = 20
            render(top, os.path.join(OUT, 'dessus.png'), 1600, 900)
            set_hidden(['roof', 'ring_rig', 'wallpanel_', 'ceiling'], False)
            for h in (hero, charger, heavy, shooter): show(h, False)
            close = [('gros_plan_juges', G(-4.6, 1.5, 8.9), G(0.4, 0.85, 9.5), 42),
                     ('gros_plan_gradins', G(-5.0, 2.4, -7.2), G(-2.0, 1.9, -12.0), 40),
                     ('gros_plan_coin_gary', G(-11.0, 1.9, -0.6), G(-17.0, 0.9, 0.4), 58),
                     ('gros_plan_ring', G(11.5, 1.6, 4.0), G(8.2, 0.9, 6.3), 46)]
            for nm, loc, look, fov in close:
                render(make_cam('cam_' + nm, loc, look, 1600, 900, fov), os.path.join(OUT, f'{nm}.png'), 1600, 900)
    json.dump({'cams': {n: [round(c.x, 2), round(c.y, 2), round(c.z, 2)] for n, c in camlog}}, open(os.path.join(OUT, 'cameras.json'), 'w'))
    write_measures(tris, per)
    rim.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'gym3.blend'))

def write_measures(tris, per):
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and o.users_collection[0].name != 'Fighters']
    kinds = {k: len([o for o in objs if o.name.startswith(k + '_')]) for k in ('static', 'phys', 'break', 'move')}
    used = sorted({m.name for o in objs for m in o.data.materials if m})
    lay = json.load(open(os.path.join(HERE, 'gym3-tex', 'layout.json')))
    fam = sorted(s for s in USED if s in lay['terrain_cells'] or (s in lay['props'] and s != 'ink'))      # 'ink' = sous-zone de la case rubber ; rideaux, fenetre et bande de securite = rectangles opaques de la feuille terrain (decalques, pas des familles)
    dec = sorted(s for s in USED if s in lay['decals'] or (s in lay['terrain'] and s not in lay['terrain_cells']))
    lines = ['MESURES gymnase v3 passe ' + PASS,
             f'triangles (apres modificateurs, contours inclus, sans les mannequins) : {tris}  (budget : 80 000)',
             f'objets de scene : {len(objs)} (budget 62) ; par type : {kinds}',
             f'materiaux utilises ({len(used)}) : ' + ', '.join(used),
             f'familles de surfaces utilisees ({len(fam)}, budget 16) : ' + ', '.join(fam),
             f'decalques utilises ({len(dec)}) : ' + ', '.join(dec),
             f'supports de texte lisibles ({len(lay["text"])}, budget 8) : ' + ', '.join(lay['text']),
             'textures PNG : ' + ', '.join(f"{n} {bpy.data.images[n].size[0]}x{bpy.data.images[n].size[1]}" for n in sorted(bpy.data.images.keys()) if n.endswith('.png'))]
    # appels de dessin (modele jeu) : statiques fusionnes par materiau + panneaux de mur (1 appel chacun, ils s'estompent) + 1 appel par materiau pour chaque famille d'objets mobiles
    dyn = [o for o in objs if o.name.split('_')[0] in ('phys', 'break', 'move')]
    fam_dyn = {}
    for o in dyn:
        key = o.name.rstrip('0123456789').rstrip('_').replace('_W', '').replace('_E', '')
        fam_dyn.setdefault(key, o)
    stat = [o for o in objs if o.name.startswith('static_') and not o.name.startswith('static_wallpanel')]
    panels = [o for o in objs if o.name.startswith('static_wallpanel')]
    smat = {m.name for o in stat for m in o.data.materials if m}
    dyn_calls = sum(len([m for m in o.data.materials if m]) for o in fam_dyn.values())
    merged = len(smat) + dyn_calls
    lines.append(f'appels de dessin, modele jeu : statiques fusionnes par materiau ({len(smat)}) + familles mobiles ({len(fam_dyn)} familles, instances identiques regroupees, {dyn_calls} appels) + panneaux de mur '
                 f'fusionnes en un maillage (le fondu se pilote par un attribut de sommet) = {merged}  (budget 60) ; si les {len(panels)} panneaux restent des maillages separes : {merged + len(panels) - 0}')
    pw = max(o.get('panel_width', 0) for o in panels)
    nofx = []
    for o in objs:
        for m in o.data.materials:
            if not m or m.name == 'M_ink': continue
            nodes = m.node_tree.nodes
            if any(n.bl_idname == 'ShaderNodeTexImage' for n in nodes) or any(n.bl_idname == 'ShaderNodeEmission' for n in nodes): continue
            nofx.append(f'{o.name}:{m.name}')
    emis = sorted({m.name for o in objs for m in o.data.materials if m and any(n.bl_idname == 'ShaderNodeEmission' for n in m.node_tree.nodes) and m.name != 'M_ink'})
    lines.append('AUDIT materiaux sans image (hors emissifs et contour) : ' + (', '.join(sorted(set(nofx))) if nofx else 'vide') + ' ; emissifs (lampes seulement) : ' + ', '.join(emis))
    lines.append('memoire GPU des textures (3 feuilles 1024, KTX2 8 bits par pixel avec mips, estimation) : %.1f Mo (budget 8 Mo) ; non compressees RGBA : %.1f Mo' % (3 * 1024 * 1024 * 1.333 / 1048576, 3 * 1024 * 1024 * 4 * 1.333 / 1048576))
    lines.append(f'plus large panneau de mur : {pw:.2f} m (limite 7)')
    bad = []
    for o in dyn:
        c = o.matrix_world.translation; gx, gz = c.x, -c.y
        hs = max(o.dimensions) / 2
        if (abs(gx) >= 18 or abs(gz) >= 15 or hs > 1.5) and not o.name.startswith('move_bleachers'): bad.append(f'{o.name} ({gx:.1f}, {gz:.1f}, demi-taille {hs:.2f})')
    lines.append('objets mobiles hors |x|<18, |z|<15 ou de demi-taille > 1,5 m (hors gradins, exempts) : ' + (', '.join(bad) if bad else 'aucun'))
    lines += CAMLINES
    # sol de combat libre : emprise (boite englobante au sol) des objets mobiles sur le parquet, hors ring, gradins et scene
    skip = ('move_bleachers', 'move_hoop', 'phys_trophy', 'phys_pa_nigel')
    foot = 0.0; names = []
    for o in dyn:
        if o.name.startswith(skip): continue
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; fx = max(p.x for p in pts) - min(p.x for p in pts); fy = max(p.y for p in pts) - min(p.y for p in pts)
        foot += fx * fy; names.append(o.name)
    area = (2 * HX) * (2 * HZ) - 16 * 16 - 32 * 4.5 - 20 * 2.2
    lines.append(f'sol de combat : parquet jouable {area:.0f} m2 (hors ring, gradins, scene) ; emprise des {len(names)} objets mobiles au sol {foot:.0f} m2 (boites englobantes, sans rotation) = {100 * (1 - foot / area):.1f} % libre (cible >= 85 %) ; le ring (16 x 16 m) ne porte que ses poteaux et 2 accessoires de coin hors du disque de 8 m')
    import math as _m
    starts = {'Charger': (-5, 10.5), 'Heavy': (5, 10.5), 'Shooter': (0, 13.5)}
    lines.append('apparitions du plan : joueur (0, 1,13, -4) ; ' + ' ; '.join(f'{k} a {_m.hypot(x - 0, z + 4):.1f} m du joueur' for k, (x, z) in starts.items()) + ' (minimum demande : 12 m)')
    lines.append('objets physiques nommes : ' + ', '.join(sorted(o.name for o in dyn)))
    lines.append('plus gros objets (triangles) :'); lines += [f'  {k} {v}' for k, v in sorted(per.items(), key=lambda kv: -kv[1])[:14]]
    open(os.path.join(OUT, 'mesures.txt'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
