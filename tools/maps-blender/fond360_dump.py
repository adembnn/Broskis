import bpy, sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fond360_base as FB
PD = FB.load_pd(); ns = FB.build_scene(PD)
tris, per = ns['stats']()
rows = []
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    bb = [o.matrix_world @ __import__('mathutils').Vector(c) for c in o.bound_box]
    rows.append(dict(name=o.name, coll=o.users_collection[0].name if o.users_collection else '', data=o.data.name, tris=per.get(o.name, 0),
        lo=[round(min(v[i] for v in bb), 1) for i in range(3)], hi=[round(max(v[i] for v in bb), 1) for i in range(3)], hide=o.hide_render,
        mats=[m.name for m in o.data.materials if m], mods=[m.type for m in o.modifiers], zone=o.get('zone', ''), level=o.get('level', '')))
json.dump(dict(tris=tris, rows=rows), open(os.path.join(FB.OUT, 'dump.json'), 'w'), indent=0)
print('DUMP', len(rows), tris)
