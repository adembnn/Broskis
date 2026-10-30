"""Export the underground Blender scene for the game, preserving interactive tags."""
import bpy, os

HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'underground.blend')
DST=os.path.abspath(os.path.join(HERE,'..','..','public','assets','arenas','underground.glb'))
if not os.path.isfile(SRC): raise FileNotFoundError(SRC)
bpy.ops.wm.open_mainfile(filepath=SRC)
scene=bpy.context.scene
for o in list(scene.objects):
    if o.type in ('CAMERA','LIGHT'): bpy.data.objects.remove(o,do_unlink=True)

def root_parent(o):
    while o.parent is not None: o=o.parent
    return o

dyn={}; static=[]
for o in scene.objects:
    if o.type!='MESH': continue
    r=root_parent(o)
    if r.name.startswith(('phys_','break_','move_')) or o.name.startswith(('phys_','break_','move_')):
        dyn.setdefault(r,[]).append(o)
    else: static.append(o)

def join_group(members,name,props=None):
    if not members: return None
    bpy.ops.object.select_all(action='DESELECT')
    for o in members: o.select_set(True)
    bpy.context.view_layer.objects.active=members[0]
    bpy.ops.object.join(); obj=bpy.context.active_object; obj.name=name
    if props:
        for k,v in props.items(): obj[k]=v
    return obj

for root,members in dyn.items():
    join_group(members,root.name,{'mass':float(root.get('mass',10.0)),'collider':str(root.get('collider','box'))})
    bpy.data.objects.remove(root,do_unlink=True)
world=join_group(static,'static_world')
if world is None: raise RuntimeError('Underground has no static geometry')
os.makedirs(os.path.dirname(DST),exist_ok=True)
bpy.ops.object.select_all(action='DESELECT')
for o in scene.objects:
    if o.type=='MESH': o.select_set(True)
bpy.context.view_layer.objects.active=world
bpy.ops.export_scene.gltf(filepath=DST,export_format='GLB',export_extras=True,export_yup=True,export_apply=True,use_selection=True)
print('EXPORTED',DST,os.path.getsize(DST),'bytes; interactive',len(dyn))
