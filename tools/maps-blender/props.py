# Accessoires du gymnase (chacun = une fonction, un objet parent phys_/break_ avec ses pièces en enfants).
import bpy, math, random
from mathutils import Vector
from sty import toon, box, cyl, sphere, tube_between, tag, coll, link, add_outline

def _group(name, kind, mass, collider, loc, c):
    e = bpy.data.objects.new(f'{kind}_{name}', None); e.empty_display_size = 0.3
    e.location = loc; e['mass'] = float(mass); e['collider'] = collider
    c.objects.link(e); return e

def _adopt(parent, objs):
    for o in objs:
        m = o.matrix_world.copy(); o.parent = parent; o.matrix_world = m

def chair(name, loc, yaw=0, c=None, color='#2F6FB8', folded=False):
    c = c or coll('Props'); x, y, z = loc
    steel = toon('steel', '#8F9AA8'); seat = toon('chair_' + color, color)
    root = _group(name, 'phys', 6, 'box', (x, y, z), c)
    parts = []
    if folded:
        parts.append(box(name + '_back', (0.46, 0.06, 0.95), (x, y, z + 0.5), seat, c, bevel=0.02, outline=0.015, rot=(math.radians(-80), 0, 0)))
    else:
        for sx in (-0.2, 0.2):
            parts.append(tube_between(name + f'_legF{sx}', (x + sx, y - 0.2, z), (x + sx, y + 0.18, z + 0.95), 0.022, steel, c, verts=8))
            parts.append(tube_between(name + f'_legB{sx}', (x + sx, y + 0.2, z), (x + sx, y - 0.1, z + 0.46), 0.022, steel, c, verts=8))
        parts.append(box(name + '_seat', (0.46, 0.42, 0.06), (x, y - 0.02, z + 0.47), seat, c, bevel=0.02, seg=2, outline=0.015))
        parts.append(box(name + '_back', (0.46, 0.05, 0.26), (x, y + 0.17, z + 0.82), seat, c, bevel=0.02, seg=2, outline=0.015, rot=(math.radians(-8), 0, 0)))
    _adopt(root, parts); root.rotation_euler.z = yaw; return root

def basketball(name, loc, c=None):
    c = c or coll('Props')
    o = sphere(name, 0.15, loc, toon('ball', '#E8772A'), c, outline=0.012, seg=16)
    tag(o, 'phys', 0.6, 'sphere'); return o

def ball_cart(name, loc, yaw=0, c=None):
    c = c or coll('Props'); x, y, z = loc
    steel = toon('steel', '#8F9AA8'); dark = toon('wheel', '#2B2B33')
    root = _group(name, 'phys', 25, 'box', loc, c); parts = []
    W, D, H = 1.1, 0.6, 0.9
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(tube_between(name + f'_post{sx}{sy}', (x + sx * W / 2, y + sy * D / 2, z + 0.12), (x + sx * W / 2, y + sy * D / 2, z + H), 0.025, steel, c, verts=8))
            parts.append(cyl(name + f'_wheel{sx}{sy}', 0.07, 0.05, (x + sx * W / 2, y + sy * D / 2, z + 0.07), dark, c, verts=12, rot=(math.radians(90), 0, 0)))
    for zz in (0.18, H):
        for a, b in [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]:
            parts.append(tube_between(name + f'_bar{zz}{a}{b}', (x + a[0] * W / 2, y + a[1] * D / 2, z + zz), (x + b[0] * W / 2, y + b[1] * D / 2, z + zz), 0.02, steel, c, verts=6))
    random.seed(hash(name) & 0xffff)
    for i in range(3):
        for j in range(2):
            for k in range(2):
                parts.append(sphere(name + f'_b{i}{j}{k}', 0.15, (x - 0.35 + i * 0.35 + random.uniform(-.03, .03), y - 0.15 + j * 0.3, z + 0.35 + k * 0.3), toon('ball', '#E8772A'), c, outline=0.012, seg=14))
    _adopt(root, parts); root.rotation_euler.z = yaw; return root

def mat_stack(name, loc, n=3, yaw=0, c=None, color='#2F6FB8'):
    c = c or coll('Props'); x, y, z = loc; m = toon('mat_' + color, color)
    root = _group(name, 'phys', 15 * n, 'box', loc, c); parts = []
    for i in range(n):
        parts.append(box(name + f'_m{i}', (2.0, 1.2, 0.22), (x + random.uniform(-.06, .06), y + random.uniform(-.06, .06), z + 0.11 + i * 0.23), m, c, bevel=0.07, seg=2, sub=1, outline=0.02))
    _adopt(root, parts); root.rotation_euler.z = yaw; return root

def vault_box(name, loc, yaw=0, c=None):
    c = c or coll('Props'); x, y, z = loc
    wood = toon('vaultwood', '#D99A55'); pad = toon('red', '#E0452B')
    root = _group(name, 'phys', 40, 'box', loc, c); parts = []
    for i in range(4):
        w = 1.5 - i * 0.08; d = 0.9 - i * 0.05
        parts.append(box(name + f'_t{i}', (w, d, 0.24), (x, y, z + 0.12 + i * 0.25), wood, c, bevel=0.05, seg=2, outline=0.018))
    parts.append(box(name + '_pad', (1.2, 0.72, 0.18), (x, y, z + 1.12), pad, c, bevel=0.07, seg=3, sub=1, outline=0.02))
    _adopt(root, parts); root.rotation_euler.z = yaw; return root

def cone(name, loc, c=None):
    c = c or coll('Props'); x, y, z = loc
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.18, radius2=0.03, depth=0.5, location=(x, y, z + 0.28))
    o = bpy.context.active_object; o.name = 'phys_' + name; o.data.materials.append(toon('cone', '#F07A1E')); link(o, c)
    bpy.ops.object.shade_smooth(); add_outline(o, 0.012)
    b = box(name + '_base', (0.4, 0.4, 0.05), (x, y, z + 0.025), toon('cone', '#F07A1E'), c, bevel=0.015, outline=0.01)
    s = cyl(name + '_band', 0.12, 0.08, (x, y, z + 0.3), toon('ropewhite', '#F7F3EA'), c, verts=16, bevel=0)
    for p in (b, s):
        m = p.matrix_world.copy(); p.parent = o; p.matrix_world = m
    o['mass'] = 1.0; o['collider'] = 'cylinder'; return o

def trash_bin(name, loc, c=None, color='#3E7F5A'):
    c = c or coll('Props'); x, y, z = loc
    o = cyl(name, 0.3, 0.85, (x, y, z + 0.425), toon('bin_' + color, color), c, verts=20, outline=0.02)
    lid = cyl(name + '_lid', 0.33, 0.08, (x, y, z + 0.88), toon('bin_' + color, color), c, verts=20, outline=0.015)
    m = lid.matrix_world.copy(); lid.parent = o; lid.matrix_world = m
    tag(o, 'phys', 8, 'cylinder'); return o

def crate(name, loc, size=(0.7, 0.5, 0.45), yaw=0, c=None):
    c = c or coll('Props'); x, y, z = loc
    o = box(name, size, (x, y, z + size[2] / 2), toon('fankraft', '#D7AE7A'), c, bevel=0.03, seg=2, outline=0.018, rot=(0, 0, yaw))
    tag(o, 'break', 5, 'box'); return o

def folding_table(name, loc, yaw=0, c=None, skirt='#2F6FB8'):
    c = c or coll('Props'); x, y, z = loc
    top = toon('tabletop', '#E9E2D2'); sk = toon('skirt_' + skirt, skirt); steel = toon('steel', '#8F9AA8')
    root = _group(name, 'break', 20, 'box', loc, c); parts = []
    parts.append(box(name + '_top', (2.2, 0.8, 0.07), (x, y, z + 0.76), top, c, bevel=0.025, outline=0.018))
    parts.append(box(name + '_skirt', (2.2, 0.03, 0.55), (x, y - 0.4, z + 0.47), sk, c, bevel=0.01, outline=0.012))
    for sx in (-1, 1):
        parts.append(tube_between(name + f'_leg{sx}', (x + sx * 0.95, y, z), (x + sx * 0.95, y, z + 0.74), 0.025, steel, c, verts=8))
    _adopt(root, parts); root.rotation_euler.z = yaw; return root
