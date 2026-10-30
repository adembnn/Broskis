"""Millbrook High School Gym — BROSKIS map modeled in Blender (issue #13).
Deterministic, re-runnable: `blender --background --factory-startup --python gym.py`.
Outputs 4 renders (1600x900 EEVEE) to tools/maps-blender/out/.
Naming convention for game import: static_* / phys_* / break_* / move_*.
phys_/break_ objects carry custom props: mass (kg), collider (box|cylinder|sphere|convex).
"""
import bpy, math, os, random
from mathutils import Vector

random.seed(13)
OUT = os.path.join(os.path.dirname(__file__), 'out')
os.makedirs(OUT, exist_ok=True)

INK = (0.169, 0.114, 0.078, 1)   # #2B1D14
KRAFT = (0.77, 0.60, 0.42, 1)    # #C49A6C
PAPER = (0.95, 0.89, 0.76, 1)    # #F3E3C3
RED = (0.88, 0.27, 0.17, 1)      # #E0452B
BLUE = (0.18, 0.49, 0.88, 1)     # #2F7DE1
YELLOW = (0.97, 0.76, 0.15, 1)   # #F7C325
WOOD = (0.62, 0.42, 0.25, 1)
WOOD_D = (0.45, 0.30, 0.17, 1)
STEEL = (0.55, 0.57, 0.56, 1)
MAT_W = (0.93, 0.91, 0.85, 1)    # toile écrue du ring
BRICK = (0.55, 0.28, 0.20, 1)
BLOCK = (0.78, 0.72, 0.62, 1)    # parpaing peint
GLASS = (0.12, 0.22, 0.38, 1)
GREEN = (0.35, 0.55, 0.35, 1)
GREY = (0.55, 0.55, 0.58, 1)

R = 8.0          # demi-côté du ring (16 m)
RY = 1.0         # hauteur du tablier
HALF = 21.0      # demi-côté du hall (ring ≈ 14 % du sol → à l'œil « gros »)
H = 9.0          # hauteur des murs

# ---------- helpers ----------
def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for m in list(bpy.data.materials): bpy.data.materials.remove(m)

def toon(name, color, rough=0.85):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bs = nt.nodes.new('ShaderNodeBsdfDiffuse'); bs.inputs['Color'].default_value = color
    bs.inputs['Roughness'].default_value = rough
    s2r = nt.nodes.new('ShaderNodeShaderToRGB')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    cr = ramp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements.remove(cr.elements[1])
    cr.elements[0].position = 0.25; cr.elements[0].color = (0.45, 0.45, 0.45, 1)
    cr.elements.new(0.7).color = (1, 1, 1, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'; mix.inputs[0].default_value = 1.0
    nt.links.new(bs.outputs[0], s2r.inputs[0]); nt.links.new(s2r.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[2])
    bc = nt.nodes.new('ShaderNodeRGB'); bc.outputs[0].default_value = color
    nt.links.new(bc.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], nt.nodes.new('ShaderNodeBsdfEmission').inputs[0] if False else out.inputs[0])
    return m

def flat(name, color, emission=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    if p: p.inputs['Base Color'].default_value = color; p.inputs['Roughness'].default_value = 0.9
    if emission: p.inputs['Emission Strength'].default_value = emission; p.inputs['Emission Color'].default_value = color
    return m

MATS = {}
def mat(name, color, toonish=True):
    if name not in MATS: MATS[name] = toon(name, color) if toonish else flat(name, color)
    return MATS[name]

INK_M = None  # créé après clear()
def inkmat():
    global INK_M
    if INK_M is None: INK_M = flat('ink', INK)
    return INK_M

def outline(obj, thick=0.06):
    mod = obj.modifiers.new('ink', 'SOLIDIFY')
    mod.thickness = thick; mod.offset = 1.0; mod.use_flip_normals = True
    mod.material_offset = len(obj.data.materials)
    obj.data.materials.append(inkmat())

def bevel(obj, w=0.08):
    mod = obj.modifiers.new('bev', 'BEVEL'); mod.width = w; mod.segments = 2

def box(name, loc, scale, material, bev=0.08, ol=False):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = (scale[0]/2, scale[1]/2, scale[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if bev: bevel(o, bev)
    if ol: outline(o)
    return o

def cyl(name, loc, r, d, material, rot=(0,0,0), ol=False, verts=12):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=verts, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(material)
    if ol: outline(o)
    return o

def plane_obj(name, loc, scale, material, rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(location=loc, size=1, rotation=rot)
    o = bpy.context.active_object; o.name = name; o.scale = scale
    o.data.materials.append(material)
    return o

def phys(o, mass, collider='box'):
    o['mass'] = mass; o['collider'] = collider
    if not o.name.startswith(('phys_', 'break_', 'move_')): o.name = 'phys_' + o.name
    return o

# ---------- clear ----------
clear()

# ---------- hall ----------
box('static_floor', (0,0,-0.2), (HALF*2, HALF*2, 0.4), mat('floor', WOOD), 0.02)
# court lines (vinyle fin posé)
for x in (-14, 14):
    box('static_line', (x,0,0.01), (0.3, HALF*2-4, 0.02), flat('ln', PAPER), 0)
for y in (-10, 10):
    box('static_line', (0,y,0.01), (HALF*2-4, 0.3, 0.02), flat('ln', PAPER), 0)
# walls : brique en bas, parpaing peint en haut
for (x,y,rot,dim) in [(0,-HALF,0,(HALF*2,0.5,H)), (0,HALF,0,(HALF*2,0.5,H)), (-HALF,0,0,(0.5,HALF*2,H)), (HALF,0,0,(0.5,HALF*2,H))]:
    bx = box('static_wall', (x, y, H/2), dim, mat('brick', BRICK), 0)
    bup = box('static_wallup', (x, y, H-2.4), (dim[0], dim[1], 2.4), mat('block', BLOCK), 0)
    bx.rotation_euler[2] = rot
# fenêtres hautes (bleu nuit émissif)
for i in range(-4, 5):
    for (x,y,ry) in [(i*4.4,-HALF+0.28,0), (i*4.4,HALF-0.28,0)]:
        plane_obj('static_window', (x, y, H-2.2), (1.5, 0.9, 1), flat('glass', GLASS, 0.15), (math.pi/2,0,0) if y<0 else (math.pi/2,0,0))
for i in range(-3, 4):
    for (x,y) in [(-HALF+0.28, i*5.4), (HALF-0.28, i*5.4)]:
        p = plane_obj('static_window', (x, y, H-2.2), (1.5, 0.9, 1), flat('glass', GLASS, 0.15), (math.pi/2,0,math.pi/2))
# poutres + suspensions
for y in (-12, -4, 4, 12):
    box('static_truss', (0, y, H-0.4), (HALF*2, 0.25, 0.25), mat('steel', STEEL), 0.03)
    for x in (-14, 0, 14):
        cyl('static_lamp', (x, y, H-1.3), 0.05, 0.9, mat('steel', STEEL))
        cyl('static_lampd', (x, y, H-1.8), 0.45, 0.2, flat('lampd', PAPER, 0.8), verts=14)

# ---------- ring (16 m) ----------
box('static_ringbase', (0,0,RY-0.35), (R*2+0.8, R*2+0.8, 0.7), mat('kraft', KRAFT), 0.12)
box('static_ringmat', (0,0,RY), (R*2, R*2, 0.28), mat('mat', MAT_W), 0.1)
box('static_ringedge', (0,0,RY+0.02), (R*2-0.5, R*2-0.5, 0.3), mat('matB', PAPER), 0.1)
# jupe imprimée : bandes kraft + étoiles vinyle (motif Nigel, pas de lettres)
sk = box('static_skirt', (0,0,RY-0.55), (R*2+1.0, R*2+1.0, 1.0), mat('kraft', KRAFT), 0.06)
for side in range(4):
    for i in range(-6, 7, 2):
        a = i * (R-0.5)/7
        if side == 0: pos = (a, -R-0.52, RY-0.55); ry = 0
        elif side == 1: pos = (a, R+0.52, RY-0.55); ry = 0
        elif side == 2: pos = (-R-0.52, a, RY-0.55); ry = math.pi/2
        else: pos = (R+0.52, a, RY-0.55); ry = math.pi/2
        bpy.ops.mesh.primitive_cylinder_add(vertices=5, radius=0.22, depth=0.04, location=pos, rotation=(math.pi/2,0,ry))
        st = bpy.context.active_object; st.name = 'static_star'; st.data.materials.append(flat('star', PAPER if (i//2)%2 else INK))
# poteaux + coussins + cordes (3 nappes, légère flèche = courbe)
postc = [(-R,-R), (R,-R), (R,R), (-R,R)]
padc = [RED, BLUE, STEEL, STEEL]
for i,((px,py),pc) in enumerate(zip(postc,padc)):
    cyl('static_post', (px,py,RY+1.35), 0.09, 2.7, mat('steel', STEEL), ol=True)
    box('static_pad', (px,py,RY+1.1), (0.32,0.32,0.7), flat('pad%d'%i,pc), 0.06, ol=True)
def rope(a, b, h, sag=0.12, col=None):
    # corde cylindrique avec flèche : courbe à 3 points
    cu = bpy.data.curves.new('rope', 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(2)
    mid = ((a[0]+b[0])/2, (a[1]+b[1])/2, h-sag)
    for bp, co in zip(sp.bezier_points, [a[:2]+(h,), mid, b[:2]+(h,)]):
        bp.co = co; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = 0.035; cu.bevel_resolution = 2
    o = bpy.data.objects.new('static_rope', cu); bpy.context.collection.objects.link(o)
    o.data.materials.append(flat('rope', col or RED))
for hh in (RY+0.55, RY+0.95, RY+1.35):
    for a,b in [((-R,-R),(R,-R)),((R,-R),(R,R)),((R,R),(-R,R)),((-R,R),(-R,-R))]:
        rope(a, b, hh, 0.1, RED)
# marchepieds à 2 coins
for (sx,sy) in [(-1,-1),(1,1)]:
    box('static_step1', (sx*(R+0.8), sy*(R-0.6), 0.5), (1.0,1.0,0.5), mat('steel', STEEL), 0.05)
    box('static_step2', (sx*(R+0.5), sy*(R+0.3), 0.25), (0.8,0.8,0.25), mat('steel', STEEL), 0.05)

# ---------- gradins télescopiques (mur y-, move_) + fans carton ----------
BZ = -HALF + 2.0
for r in range(8):
    z = 0.45*r + 0.5; y = BZ - 0.9*r
    row = box('move_bleacher%d' % r, (0, y, z), (30, 0.85, 0.18), mat('wood', WOOD), 0.04)
    riser = box('move_bleacherR%d' % r, (0, y-0.42, z-0.25), (30, 0.1, 0.5), mat('woodD', WOOD_D), 0.02)
for sx in (-1, 1):
    box('static_rail', (sx*15.2, BZ-3.6, 1.8), (0.15, 7.2, 1.8), mat('steel', STEEL), 0.03)
    cyl('static_railp', (sx*15.2, BZ-3.6, 2.7), 0.05, 7.2, mat('steel', STEEL), rot=(math.pi/2,0,0))
# fans en carton (plans avec marges vinyle ; corps kraft + tête papier + bras levés partiel)
def fan(x, y, z, up):
    body = plane_obj('static_fanB', (x, y, z), (0.5, 0.62, 1), mat('kraft', KRAFT), (math.pi/2,0,0))
    head = plane_obj('static_fanH', (x, y+0.01, z+0.62), (0.34, 0.34, 1), flat('fhead', PAPER), (math.pi/2,0,0))
    if up:
        for s in (-1,1):
            plane_obj('static_fanA', (x+s*0.42, y+0.005, z+0.3), (0.12, 0.4, 1), mat('kraft', KRAFT), (math.pi/2,0,s*0.5))
for r in (1,2,3,4,5,6):
    y = BZ - 0.9*r + 0.05; z = 0.45*r + 0.62
    for i in range(9):
        if random.random() < 0.3: continue
        fan(-13 + i*3.2 + random.uniform(-0.4,0.4), y, z, random.random()<0.35)

# ---------- scène de l'école + rideau (bout +x) ----------
box('static_stage', (HALF-4, 0, 1.0), (8, 16, 2.0), mat('woodD', WOOD_D), 0.06)
box('static_stagefront', (HALF-4.2, 0, 2.6), (0.3, 16, 3.4), flat('curt', (0.45,0.12,0.14,1)), 0.04)
box('static_curttop', (HALF-4.2, 0, 4.6), (0.35, 16, 0.9), flat('curtT', (0.35,0.08,0.1,1)), 0.04)

# ---------- paniers aux deux bouts (x ±) ----------
def hoop(sx):
    x = sx*(HALF-3.5)
    pole = cyl('static_hpole', (x+sx*0.5, 0, 2.0), 0.09, 4.0, mat('steel', STEEL))
    box('static_harm', (x+sx*0.2, 0, 3.9), (0.6,0.15,0.15), mat('steel', STEEL), 0.03)
    bb = box('break_backboard' if sx<0 else 'static_backboard', (x-sx*0.35, 0, 3.6), (0.06, 1.8, 1.05), flat('bb', PAPER), 0.03, ol=True)
    sq = box('static_bsq', (x-sx*0.36, 0, 3.45), (0.02, 0.6, 0.45), flat('redsq', RED), 0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.23, minor_radius=0.025, major_segments=12, minor_segments=6,
        location=(x-sx*0.65, 0, 3.05), rotation=(0,0,0))
    rim = bpy.context.active_object; rim.name='static_rim'; rim.data.materials.append(flat('rim', RED))
    net = cyl('static_net', (x-sx*0.65, 0, 2.85), 0.2, 0.35, flat('net', MAT_W), verts=8)
    net.scale.z = 1
    # pad mural
    box('static_padw', (sx*(HALF-0.28), 0, 2.4), (0.15, 3.4, 2.8), mat('bluep', BLUE), 0.08)
hoop(1); hoop(-1)

# ---------- marqueur ----------
box('static_score', (0, -HALF+0.5, H-2.2), (3.6, 0.4, 1.6), flat('scb', INK), 0.08, ol=True)
# chiffres via panneau peint (matériau émissif, chiffres faits de segments)
seg = flat('seg', YELLOW, 0.9)
for i,(x,y) in enumerate([(-0.9,0),(0.9,0)]):
    for zz in (-0.28, 0.28):
        box('static_seg', (x, -HALF+0.29, H-2.2+zz), (0.5,0.04,0.12), seg, 0.01)
    for xx in (-0.24, 0.24):
        box('static_seg', (x+xx, -HALF+0.29, H-2.2), (0.12,0.04,0.5), seg, 0.01)

# ---------- props phys_* ----------
def chair(x, y, ry=0.0, n='phys_chair'):
    seat = box(n, (x, y, 0.45), (0.45, 0.42, 0.06), mat('matiere', STEEL), 0.02)
    back = box(n, (x, y-0.2, 0.75), (0.45, 0.05, 0.5), mat('matiere', STEEL), 0.02)
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            cyl(n, (x+dx, y+dy, 0.22), 0.02, 0.45, mat('matiere', STEEL))
    for o in (seat, back): phys(o, 4)
    return seat

# rangées de chaises face au ring + éparses
for i in range(6): chair(-6+i*1.4, 14.5, 0, 'phys_chair_row')
for i,(x,y) in enumerate([(-12,6),(11,-3),(9,9),(-13,-2),(6,12)]): chair(x, y, random.random(), 'phys_chair_s')

# chariot à chaises empilées
box('phys_chaircart', (-14, 12, 0.6), (1.2, 0.7, 1.2), mat('wood', WOOD), 0.05)['mass']=80
for i in range(5): box('phys_cartstack', (-14, 12, 0.3+i*0.16), (1.0,0.55,0.12), mat('matiere', STEEL), 0.02)['mass']=3

# chariot à ballons + ballons
box('phys_ballcart', (12.5, -8, 0.7), (1.1, 1.1, 1.1), mat('matiere', STEEL), 0.06)['mass']=30
ballm = flat('ball', (0.9,0.45,0.1,1))
for i in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.24, location=(12.5+random.uniform(-0.3,0.3), -8+random.uniform(-0.3,0.3), 0.9+i*0.45))
    ob = bpy.context.active_object; ob.name='phys_ball'; ob.data.materials.append(ballm); ob['mass']=0.6; ob['collider']='sphere'; bevel(ob,0.0)
for i,(x,y) in enumerate([(-4,11),(5,-11),(14,3)]):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.24, location=(x,y,0.24))
    ob = bpy.context.active_object; ob.name='phys_ball_loose'; ob.data.materials.append(ballm); ob['mass']=0.6; ob['collider']='sphere'

# tapis de gym roulés/empilés
for i in range(3):
    box('phys_mat', (-11, -10+i*0.8, 0.15+i*0.02), (3.0, 0.7, 0.18), mat('bluemat', BLUE), 0.06)['mass']=15
# cheval d'arçons
box('phys_vault', (10, -12.5, 0.8), (1.4, 0.6, 1.6), mat('kraft', KRAFT), 0.1)['mass']=45
# cônes
conem = flat('cone', (0.95,0.4,0.1,1))
for i,(x,y) in enumerate([(-8,9),(7,10),(13,-4),(-9,-8)]):
    bpy.ops.mesh.primitive_cone_add(radius1=0.28, radius2=0.08, depth=0.6, vertices=10, location=(x,y,0.3))
    ob = bpy.context.active_object; ob.name='phys_cone'; ob.data.materials.append(conem); ob['mass']=1; ob['collider']='cone' if False else 'convex'
# seau + serpillière
cyl('phys_bucket', (13, 10, 0.3), 0.3, 0.6, flat('buck', GREY))['mass']=6
cyl('phys_mop', (13.3, 10.3, 1.0), 0.03, 1.4, mat('wood', WOOD), rot=(0.3,0.2,0))['mass']=1
# poubelles
for i,(x,y) in enumerate([(-13,13),(14,-12)]):
    cyl('phys_bin', (x,y,0.5), 0.35, 1.0, flat('bin', GREY))['mass']=8
# table à snacks + table des juges + cloche
box('phys_snacktable', (11, 13, 0.75), (2.2, 0.8, 0.1), mat('wood', WOOD), 0.03)['mass']=12
for dx in (-0.9,0.9):
    box('phys_snackleg', (11+dx, 13, 0.35), (0.08,0.7,0.7), mat('steel', STEEL), 0.01)['mass']=3
box('phys_judgetable', (0, 12.5, 0.75), (2.6, 0.8, 0.1), mat('kraft', KRAFT), 0.03)['mass']=14
for dx in (-1.0,1.0):
    box('phys_judgeleg', (dx, 12.5, 0.35), (0.08,0.7,0.7), mat('steel', STEEL), 0.01)['mass']=3
cyl('phys_bell', (0.9, 12.4, 0.85), 0.12, 0.18, flat('bell', (0.85,0.7,0.3,1)))['mass']=0.5; bpy.context.active_object['collider']='sphere'
# caisses d'affiches Nigel
for i,(x,y) in enumerate([(-9,12.6),(-8.5,11.8),(7,-12.6)]):
    box('break_crate', (x,y,0.35), (0.9,0.7,0.7), mat('wood', WOOD), 0.04, ol=True)['mass']=18
# props posés sur le tablier du ring
box('phys_crate_ring', (-R+0.8, -R+0.8, RY+0.4), (0.8,0.8,0.8), mat('wood', WOOD), 0.04, ol=True)['mass']=16
chair_ring = chair(2, -R+1.0, 0.4, 'phys_chair_ring')

# ---------- KayKit fighters (échelle) ----------
# Les GLB KayKit sont compressés meshopt (import impossible en Blender 5.0 headless) : chibis
# de gabarit construits procéduralement à la même échelle (~1 m), juste pour lire l'échelle.
def chibi(x, y, color):
    m = flat('fb'+str(x)+str(y), color, 0.6)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.32, location=(x, y, RY+0.5))
    b = bpy.context.active_object; b.name='static_fighter'; b.scale=(1,1,1.15); b.data.materials.append(m); bevel(b,0.0)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.26, location=(x, y, RY+1.05))
    h = bpy.context.active_object; h.name='static_fighterH'; h.data.materials.append(m); outline(h, 0.05); outline(b, 0.05)
chibi(-2.5, 0.5, RED)
for (x,y) in [(2.5,-0.5), (-0.5,-2.5), (1.0,2.2)]:
    chibi(x, y, BLUE)

# ---------- lumières ----------
bpy.ops.object.light_add(type='SUN', location=(0,0,10))
sun = bpy.context.active_object; sun.name='static_sun'; sun.data.energy=2.2; sun.rotation_euler=(math.radians(50),0,math.radians(-30)); sun.data.angle=0.5
bpy.ops.object.light_add(type='AREA', location=(0,-4,12))
a = bpy.context.active_object; a.name='static_amb'; a.data.energy=1400; a.data.shape='DISK'; a.data.size=14; a.data.color=(0.95,0.9,0.85)
bpy.ops.object.light_add(type='SPOT', location=(0,0,14))
sp = bpy.context.active_object; sp.name='static_ringlight'; sp.data.energy=2500; sp.data.spot_size=0.9; sp.data.spot_blend=0.4; sp.data.color=(1.0,0.93,0.8); sp.rotation_euler=(0,0,0)
bpy.data.worlds['World'].use_nodes = True
bpy.data.worlds['World'].node_tree.nodes['Background'].inputs[0].default_value=(0.05,0.05,0.07,1)
bpy.data.worlds['World'].node_tree.nodes['Background'].inputs[1].default_value=0.4

# ---------- caméras ----------
def cam(name, loc, look, focal=50, ortho=None):
    cd = bpy.data.cameras.new(name); c = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(c); c.location = loc
    d = Vector(look) - Vector(loc); c.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    cd.lens = focal
    if ortho: cd.type='ORTHO'; cd.ortho_scale = ortho
    return c
# 1 combat : derrière/au-dessus d'un combattant au bord du ring (rig : dist ~6.5, h ~3.6, lat ~2)
cam('cam_fight', (-9.5, 6.5, 5.0), (2, -1, 1.2), 50)
# 2 large 3/4
cam('cam_wide', (26, 24, 18), (0,-2,2), 28)
# 3 top-down ortho
cam('cam_top', (0, 0, 40), (0,0,0), 50, ortho=HALF*2+4)
# 4 props
cam('cam_props', (-5.5, 17.5, 3.2), (-13.5, 12, 0.6), 40)

# ---------- rendu ----------
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1600; sc.render.resolution_y = 900; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = False
sc.view_settings.look = 'AgX - Medium High Contrast'
for name in ('cam_fight','cam_wide','cam_top','cam_props'):
    sc.camera = bpy.data.objects[name]
    sc.render.filepath = os.path.join(OUT, name+'.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', name)

# stats
tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')
print('TRIS total:', tris)
physn = [o.name for o in bpy.data.objects if o.name.startswith(('phys_','break_','move_'))]
print('PROPS', len(physn))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'gym.blend'))
