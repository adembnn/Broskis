# Reads the JSON chunk of a .glb and prints nodes, clips and channel targets.
#   python glbinfo.py file.glb
import json, struct, sys
d = open(sys.argv[1], "rb").read()
magic, ver, total = struct.unpack_from("<4sII", d, 0)
ln, typ = struct.unpack_from("<I4s", d, 12)
j = json.loads(d[20:20 + ln])
bin_off = 20 + ln + 8
nodes = j.get("nodes", [])
print("file", sys.argv[1], "bytes", total)
for i, n in enumerate(nodes):
    print(f"  node {i} {n.get('name')!r} mesh={n.get('mesh')} children={n.get('children')} t={n.get('translation')} r={n.get('rotation')} skin={n.get('skin')}")
for m in j.get("meshes", []):
    for p in m["primitives"]:
        print(f"  mesh {m['name']!r} targets={len(p.get('targets', []))} attrs={list(p['attributes'])} weights={m.get('weights')} extras={m.get('extras')}")
acc = j["accessors"]; bvs = j["bufferViews"]
def read(ai):
    a = acc[ai]; bv = bvs[a["bufferView"]]
    comp = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
    off = bin_off + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    vals = struct.unpack_from("<%df" % (a["count"] * comp), d, off)
    return [tuple(round(v, 4) for v in vals[k * comp:(k + 1) * comp]) for k in range(a["count"])]
for an in j.get("animations", []):
    print(f"  CLIP {an['name']!r}")
    for ch in an["channels"]:
        s = an["samplers"][ch["sampler"]]
        t = ch["target"]
        times = [x[0] for x in read(s["input"])]
        print(f"    channel -> node {t['node']} ({nodes[t['node']].get('name')!r}).{t['path']}  interp={s.get('interpolation','LINEAR')}")
        print(f"      times={times}")
        print(f"      values={read(s['output'])}")
