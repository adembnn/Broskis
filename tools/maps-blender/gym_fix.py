"""Réparations de la scène Gym avant export (fiche #13, lot collisions).
Appelé par export_gym.py juste après l'ouverture du .blend ; rejouable (ne fait rien si déjà réparé).

1. Position comptée deux fois : certaines pièces (roadcase, barrières d'allée, cadre des paniers de basket)
   ont des enfants dont la position LOCALE reprend déjà la position MONDE du parent. Une fois posés sous le
   parent, ils se retrouvent à 2x la distance (roadcase à x=±20, barrières à ±22, cadres à ±32,6 : le glb a
   alors une pièce de 16 m de large et le corps physique est loin du mur). On retire la position du parent.
2. Gradin mobile move_bleach_row0 : une seule planche de 26 m pour 10 kg. Découpé en 13 tronçons de 2 m
   (contremarche + assise ensemble, un parent par tronçon), 30 kg chacun.
"""
import bpy
from mathutils import Vector

TAGS = ('phys_', 'break_', 'move_')
CHUNK = 2.0
CHUNK_MASS = 30.0


def _log(msg):
    print('[gym_fix] ' + msg)


def fix_doubled_children(scene):
    """Enfants d'une pièce taguée dont la position locale = position monde (compte double)."""
    fixed = 0
    for root in list(scene.objects):
        if root.parent is not None or not root.name.startswith(TAGS):
            continue
        rl = root.location.copy()
        if abs(rl.x) + abs(rl.y) < 4.0:
            continue  # pièce proche du centre : un décalage double ne se verrait pas, et aucun cas connu
        for ch in root.children_recursive:
            if ch.parent is not root:
                continue
            # Local proche de la position du parent (au lieu de proche de 0) : position comptée deux fois.
            if (ch.location - rl).length < 3.0 and ch.location.length > 3.0 and ch.matrix_parent_inverse == ch.matrix_parent_inverse.Identity(4):
                ch.location = ch.location - rl
                fixed += 1
    _log(f'{fixed} enfants ramenés à leur vraie position (position comptée deux fois)')
    bpy.context.view_layer.update()
    return fixed


def split_bleach_row0(scene):
    names = ('move_bleach_row0_riser', 'move_bleach_row0_seat')
    objs = [scene.objects.get(n) for n in names]
    if not all(objs):
        _log('move_bleach_row0 absent ou déjà découpé : rien à faire')
        return 0
    # Chaque pièce est une boîte de 8 sommets sans rotation : on la redimensionne par sommet.
    for o in objs:
        assert o.type == 'MESH' and len(o.data.vertices) == 8, f'{o.name}: boîte de 8 sommets attendue'
        assert all(abs(a) < 1e-6 for a in o.rotation_euler), f'{o.name}: rotation non nulle'
        if any(abs(s - 1.0) > 1e-6 for s in o.scale):
            raise RuntimeError(f'{o.name}: échelle non appliquée')
    riser = objs[0]
    xs = [v.co.x for v in riser.data.vertices]
    x_lo, x_hi = min(xs) + riser.location.x, max(xs) + riser.location.x  # monde
    n = int(round((x_hi - x_lo) / CHUNK))
    step = (x_hi - x_lo) / n
    y_c, z_c = riser.location.y, riser.location.z
    colls = {o.name: list(o.users_collection) for o in objs}
    for i in range(n):
        lo = x_lo + i * step
        hi = lo + step
        cx = (lo + hi) / 2
        root = bpy.data.objects.new(f'move_bleach_row0_c{i:02d}', None)
        for c in colls[names[0]]:
            c.objects.link(root)
        root.location = (cx, y_c, z_c)
        root['mass'] = CHUNK_MASS
        root['collider'] = 'box'
        for o, part in zip(objs, ('riser', 'seat')):
            # Le siège dépasse de 0,024 m de chaque côté (solidify) : on garde ce recouvrement aux extrémités seulement.
            m = o.data.copy()
            for v in m.vertices:
                v.co.x = (lo if v.co.x < 0 else hi) - o.location.x
            c = o.copy()
            c.data = m
            c.name = f'bleach_row0_c{i:02d}_{part}'
            for col in colls[o.name]:
                col.objects.link(c)
            c.parent = root
            c.location = o.location - root.location
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    _log(f'move_bleach_row0 découpé en {n} tronçons de {step:.2f} m ({CHUNK_MASS:.0f} kg)')
    return n


def apply(scene):
    fix_doubled_children(scene)
    split_bleach_row0(scene)
