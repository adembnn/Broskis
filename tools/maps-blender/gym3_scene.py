"""Gymnase v3 : assemblage de la scene (lumieres, placement des objets physiques, build_scene, alpha-clip des decalques). Lots J (casse et physique : build_props) et K (export).
"""
from gym3_common import *
from gym3_props_base import *
from gym3_props_chaises import *
from gym3_props_mobilier import *
from gym3_props_mobiles import *
from gym3_props_fans import *
from gym3_props_ring import *
from gym3_salle import *
from gym3_murs import *
from gym3_ring import *

# ================================================================== lumieres
def build_lights(cans):
    """Lumiere B2 comme la piscine D3 : ambiance claire et bleutee, 8 projecteurs dores sur le ring, aplat lumineux sur tout le parquet (pas de clair-obscur)."""
    w = bpy.data.worlds.get('World') or bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#C9D6FF'); bg.inputs[1].default_value = AMB
    for r, z in enumerate((-9.0, 0.0, 9.0)):
        for c, x in enumerate((-13.0, -4.5, 4.5, 13.0)):
            light(f'neon_{r}{c}', 'AREA', G(x, 6.3, z), NEON, (1.0, 0.97, 0.9), size=2.6, target=G(x, 0, z), shadow=False)
    for i, p in enumerate(cans):
        dd = (V(p.x * 0.15, p.y * 0.15, RING_Y) - p).normalized()
        light(f'par_{i}', 'SPOT', p + dd * 0.8, PAR, (1.0, 0.86, 0.64), target=V(p.x * 0.15, p.y * 0.15, RING_Y), size=0.3, spot=50, blend=0.6)
    light('stands_wash', 'SPOT', G(0, 6.4, -4.0), STANDS, (1.0, 0.95, 0.85), target=G(0, 1.0, -12.5), size=0.6, spot=75, blend=0.8, shadow=False)
    light('stage_wash', 'SPOT', G(0, 6.0, 8.0), STANDS, (1.0, 0.95, 0.85), target=G(0, 1.2, 14.0), size=0.6, spot=70, blend=0.8, shadow=False)
    light('floor_fill', 'AREA', G(0, 8.0, 0), FLOOR, (0.85, 0.9, 1.0), size=30, target=G(0, 0, 0), shadow=False)

# ================================================================== placement des objets physiques (cotes du plan R-I)
def build_props():
    objs = []
    # 6 chaises a ramasser (phys_), eparpillees autour du ring
    for i, (x, z, face) in enumerate(((-9.9, -6.8, (0, 0)), (10.2, -6.1, (0, 0)), (-10.6, 6.9, (0, 0)), (10.4, 6.2, (0, 0)), (3.6, -9.4, (0, 4)), (-4.4, 11.9, (0, 0)))):
        objs.append(chair_single(f'chair{i}', G(x, 0, z), yaw_to((x, z), face) + [0.3, -0.4, 0.9, 2.5, -0.7, 0.2][i]))
    # 3 rangees de 4 chaises liees (break_ 'fracas') : places VIP de Nigel a l'est, une rangee a l'ouest
    objs.append(chair_row('chairrow0', G(11.2, 0, -1.8), yaw_to((11.2, -1.8), (0, -1.8)) + math.pi / 2 * 0 + 0.0, 4))
    objs.append(chair_row('chairrow1', G(12.3, 0, -1.8), yaw_to((12.3, -1.8), (0, -1.8)), 4))
    objs.append(chair_row('chairrow2', G(-11.4, 0, 2.6), yaw_to((-11.4, 2.6), (0, 2.6)), 4))
    objs.append(judges_table(G(0, 0, 9.4), math.pi / 2))
    objs.append(trophy(G(0.9, 0.78, 9.35), 0.3))
    objs.append(ball_cart(G(12.4, 0, 8.6), yaw_to((12.4, 8.6), (0, 0)) + 0.2))
    objs.append(chair_cart(G(-12.8, 0, -7.4), 0.5))
    objs.append(soda_machine(G(-17.9, 0, 3.6), 0.0))
    objs.append(crates(G(14.4, 0, 11.0), 2.6))
    objs.append(janitor_ladder(G(-17.0, 0, -2.4), 0.4))
    objs.append(wetfloor(G(-12.5, 0, 6.6), 0.6))
    objs.append(polisher(G(-15.2, 0, -5.2), 2.4))
    objs.append(hoop('hoop_W', G(-16.3, 6.6, 0), 0.0))
    objs.append(hoop('hoop_E', G(16.3, 6.6, 0), math.pi))
    objs.append(pa_stack(G(-8.2, STAGE_Y, 14.1), math.pi / 2 - 0.15))
    objs.append(merch_stall(G(-14.6, 0, 9.8), 0.0))
    objs.append(nigel_booth(G(12.6, 0, -9.0), yaw_to((12.6, -9.0), (0, 0))))
    objs.append(seesaw(G(-14.0, 0, 1.2), math.pi / 2))
    objs.append(springboard(G(14.2, 0, 3.8), math.pi))
    objs.append(control_post(G(-17.0, 0, -11.0), 0.0))
    for o in objs:                                   # proportions caricaturales : chaises et trophee gonfles, le reste un peu plus trapu
        k = 1.3 if o.name.startswith(('phys_chair', 'break_chairrow')) and 'cart' not in o.name else 2.0 if o.name == 'phys_trophy' else 1.12 if o.name in ('phys_ballcart', 'break_soda', 'phys_pa_nigel', 'move_polisher') else 1.0
        if k != 1.0: o.scale = (k, k, k)
    return objs

# ================================================================== scene complete
def build_scene():
    clear(); bpy.context.scene.unit_settings.system = 'METRIC'
    build_terrain(); build_wall_panels()
    A, W = build_wall_dressing(); A.build('wall_dressing', coll='Static', kind='static', mass=0, collider='box', outline=0.0)
    build_ring(); build_stage(); build_roof()
    cans = build_rig(); build_set_dressing()
    b = build_bleachers('bleachers'); build_fans(b)
    build_props(); build_lights(cans); (None if os.environ.get('GYM_NOCLIP') else clip_alpha())

def clip_alpha(thr=0.5):
    """Decalques decoupes net (alpha-clip) au lieu d'un fondu tramé : meme modele que le jeu (alphaTest), bords propres et sans scintillement."""
    for m in bpy.data.materials:
        if m.name not in ('M_props', 'M_decals') or not m.use_nodes: continue
        nt = m.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tx = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr
        for l in list(nt.links):
            if l.to_socket == bs.inputs['Alpha']: nt.links.remove(l)
        nt.links.new(tx.outputs['Alpha'], gt.inputs[0]); nt.links.new(gt.outputs[0], bs.inputs['Alpha'])
