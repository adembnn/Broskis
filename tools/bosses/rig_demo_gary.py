"""Démonstration de bout en bout (fiche #16) : Gary V1 (corps rigide de test) + rig complet + animations cuites.

Ajoute à Gary : queue (5 os), oreilles (2 × 3 os), cape (nappe 3×3), mâchoire, paupières, sourcils, shape keys du visage,
mouvement secondaire cuit dans tous les clips du jeu, 2 clips signature, échelle de boss. Ne modifie PAS gary.py : on
l'exécute tel quel, en interceptant `lib.merge_by_bone_group` (juste avant la fusion des pièces) pour poser le rig.

    blender --background --python tools/bosses/rig_demo_gary.py -- [--scale 2.2] [--out public/assets/bosses/gary_rig.glb] [--quick]

--quick : ne cuit que idle/run/hit/cheer (itération rapide).
"""
import bpy, os, sys, math, tempfile, time
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
import rig_full as rf
import anim_bake as ab

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = lambda k, d=None: argv[argv.index(k) + 1] if k in argv else d
SCALE = float(opt("--scale", "1"))
OUT = opt("--out", os.path.join(lib.REPO, "public", "assets", "bosses", "gary_rig.glb"))
QUICK = "--quick" in argv

# ----------------------------------------------------------------------------- 1. on rejoue gary.py sans écrire ses fichiers
TMP = tempfile.mkdtemp(prefix="gary_rig_")
lib.OUT = TMP                                     # palette et .blend de gary.py vont dans un dossier temporaire
lib.export_glb = lambda *a, **k: None             # son GLB n'est pas régénéré
orig_merge = lib.merge_by_bone_group
STATE = {}


def paint_like(obj, like):
    """Applique le matériau palette et l'UV (un carré de couleur) d'un objet existant."""
    obj.data.materials.clear()
    obj.data.materials.append(like.data.materials[0])
    uv = obj.data.uv_layers[0] if obj.data.uv_layers else obj.data.uv_layers.new(name="UVMap")
    c = like.data.uv_layers[0].data[0].uv.copy()
    for d in uv.data:
        d.uv = c


def surgery():
    arm = bpy.data.objects["Rig"]
    STATE["arm"] = arm
    STATE["snap"] = rf.snapshot_base(arm)
    objs = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
    print("[demo] objets avant fusion :", sorted(objs))
    like = lambda n: next(o for k, o in objs.items() if k.startswith(n))
    fur, fur_d, blue = like("Gary_Shorts"), like("Gary_UpperLeg_l"), like("Gary_Belly")
    # ---- os
    rf.add_face_rig(arm, center=(0, 0, 1.66), radius=0.5, front=-0.5, eye_dx=0.43, eye_dz=0.24, brow_dz=0.62, mouth_dz=-0.32)
    rf.add_chain(arm, "tail", "hips", start=(0, 0.22, 0.42), direction=(0, 1, -0.12), length=0.95, n=5, bend_deg=-3, freq=2.2, zeta=0.22)
    rf.add_chain(arm, "ear", "head", start=(0.36, 0.05, 2.02), direction=(0.45, 0, 1), length=0.5, n=3, mirror=True, freq=3.6, zeta=0.25, gravity=4)
    rf.add_cloth(arm, "cape", "chest", top_left=(0.30, 0.31, 1.24), top_right=(-0.30, 0.31, 1.24), drop=(0, 0.18, -1), length=0.9, cols=3, rows=3)
    # ---- on retire la queue plate rigide et les oreilles fusionnées dans les pièces de la tête
    bpy.data.objects.remove(objs["Gary_Tail"], do_unlink=True)
    for k in [k for k in objs if k.startswith("Gary_MascotHead_")]:
        o = objs[k]
        parts = rf.separate_islands(o)
        for p in parts:
            c = rf.island_center(p)
            tag = "?"
            if abs(c.x) > 0.33 and c.z > 1.85:
                tag = "oreille"
            elif 1.82 < c.z < 1.92 and 0.15 < abs(c.x) < 0.3 and c.y < -0.3 and "fur" == k.split("_")[-1]:
                tag = "paupière"
            elif 1.93 < c.z < 2.02 and 0.1 < abs(c.x) < 0.32 and c.y < -0.3 and k.endswith("fur_dark"):
                tag = "sourcil"
            print(f"[demo]   {p.name:34s} centre=({c.x:+.2f},{c.y:+.2f},{c.z:+.2f}) -> {tag}")
            side = "l" if c.x > 0 else "r"
            if tag == "oreille":
                bpy.data.objects.remove(p, do_unlink=True)
            elif tag == "paupière":
                rf.weights_single(p, f"face_lid_up_{side}", arm)
                p["grp"] = "mascot"
            elif tag == "sourcil":
                rf.weights_single(p, f"face_brow_{side}", arm)
                p["grp"] = "mascot"
    # ---- nouvelles pièces
    tail = rf.make_tube("Gary_Tail", [arm.data.bones[b].head_local for b in rf.meta(arm)["chains"]["tail"]["bones"]]
                        + [arm.data.bones[rf.meta(arm)["chains"]["tail"]["bones"][-1]].tail_local], (0.11, 0.10), (0.04, 0.03), sub=3)
    paint_like(tail, fur_d)
    rf.weights_for_chain(tail, "tail", arm, root_bone="hips", root_len=0.12)
    tail["grp"] = "tail"
    for s in ("l", "r"):
        ch = rf.meta(arm)["chains"][f"ear_{s}"]["bones"]
        pts = [arm.data.bones[b].head_local for b in ch] + [arm.data.bones[ch[-1]].tail_local]
        ear = rf.make_tube(f"Gary_Ear_{s}", pts, (0.14, 0.09), (0.045, 0.03), sub=3)
        paint_like(ear, fur)
        rf.weights_for_chain(ear, f"ear_{s}", arm, root_bone="head", root_len=0.1)
        ear["grp"] = "ears"
    cape = rf.make_cloth_grid("Gary_Cape", (0.30, 0.31, 1.24), (-0.30, 0.31, 1.24), (0, 0.18, -1), 0.9, nx=8, ny=8)
    paint_like(cape, blue)
    rf.weights_for_cloth(cape, "cape", arm)
    cape["grp"] = "cape"
    # mâchoire : un menton qui s'ouvre sous le museau
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=9, radius=1, location=(0, -0.36, 1.36))
    jaw = bpy.context.active_object
    jaw.name = "Gary_Jaw"
    jaw.scale = (0.21, 0.17, 0.085)
    bpy.ops.object.transform_apply(scale=True, location=True)
    paint_like(jaw, fur_d)
    for p in jaw.data.polygons:
        p.use_smooth = True
    rf.weights_single(jaw, "face_jaw", arm)
    jaw["grp"] = "mascot"
    # la tête (sphère de fourrure) et le museau : un seul mesh « visage » qui porte les shape keys
    head = objs["Gary_MascotHead"]
    head["grp"] = "mascotface"
    for k in objs:
        if k.startswith("Gary_MascotHead_cream"):
            for p in rf.separate_islands(objs[k]) if False else [objs[k]]:
                p["grp"] = "mascotface"


def patched_merge(boss):
    surgery()
    n = orig_merge(boss)
    arm = STATE["arm"]
    face = next(o for o in bpy.context.scene.objects if o.name.startswith("Gary_mascotface"))
    print("[demo] mesh visage :", face.name, len(face.data.vertices), "sommets")
    lm = {"eye_l": (0.215, -0.50, 1.78), "eye_r": (-0.215, -0.50, 1.78), "mouth": (0, -0.58, 1.42),
          "brow_l": (0.215, -0.47, 1.97), "brow_r": (-0.215, -0.47, 1.97), "r": 0.5}
    rf.add_face_shapes(face, rf.landmarks_to_local(face, lm), arm=arm)
    STATE["face"] = face
    return n


lib.merge_by_bone_group = patched_merge
src = open(os.path.join(HERE, "gary.py"), encoding="utf8").read()
exec(compile(src, os.path.join(HERE, "gary.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "gary.py")})

# ----------------------------------------------------------------------------- 2. suite : cuisson et export
arm = STATE["arm"]
rf.verify_base_untouched(arm, STATE["snap"])
print("[demo] os :", len(arm.data.bones), "dont", len(arm.data.bones) - 41, "ajoutés")
t0 = time.time()
rep = ab.bake_game_clips(arm, only=({"idle", "run", "hit", "cheer"} if QUICK else None))
ab.bake_face_clips(arm)
print(f"[demo] {len(rep)} clips cuits en {time.time() - t0:.0f} s")

if "--debug" in argv:
    a = bpy.data.actions["hit"]
    print("[debug] slots", [(sl.identifier, sl.target_id_type) for sl in a.slots])
    for sl in a.slots:
        cb = a.layers[0].strips[0].channelbag(sl)
        print("[debug]  ", sl.identifier, len(cb.fcurves) if cb else None)
    face = STATE["face"]
    print("[debug] key anim", face.data.shape_keys.animation_data, face.data.shape_keys.name, [k.name for k in face.data.shape_keys.key_blocks])
    print("[debug] meta shapes", ab.rf.meta(arm)["shapes"])

# clips signature
base = "idle"
s = ab.Signature(arm, "boss_slam", base=base)
s.key(0, {})
s.key(10, {"upperarm.l": dict(p=-165), "upperarm.r": dict(p=-165), "chest": dict(p=-14), "spine": dict(p=-8), "head": dict(p=-8),
           "hips": dict(p=-6, loc=(0, 0.05, -0.08))}, ease="out", mark="armé")
s.key(14, {"upperarm.l": dict(p=-40), "upperarm.r": dict(p=-40), "chest": dict(p=22), "spine": dict(p=10), "head": dict(p=10),
           "hips": dict(p=10, loc=(0, -0.16, -0.14))}, ease="snap", mark="impact")
s.key(22, {}, ease="linear")                                  # tenu (les valeurs de la clé précédente reportées ne sont pas répétées : voir ci-dessous)
s.key(36, {"upperarm.l": dict(p=0), "upperarm.r": dict(p=0), "chest": dict(p=0), "spine": dict(p=0), "head": dict(p=0),
           "hips": dict(p=0, loc=(0, 0, 0))}, ease="inout", mark="fin")
s.expression(0, "effort", 0.6).expression(9, "angry", 1.0).expression(14, "shout", 1.0).expression(24, "angry", 0.5).expression(36, "neutral")
s.bake()

r = ab.Signature(arm, "boss_roar", base=base)
r.key(0, {})
r.key(8, {"head": dict(p=-26), "chest": dict(p=-14), "spine": dict(p=-10), "upperarm.l": dict(r=-55, y=-20), "upperarm.r": dict(r=55, y=20)}, ease="back")
r.key(14, {"head": dict(p=-30), "chest": dict(p=-18), "upperarm.l": dict(r=-70, y=-30), "upperarm.r": dict(r=70, y=30)}, ease="inout", mark="rugit")
r.key(30, {"head": dict(p=-30), "chest": dict(p=-18), "upperarm.l": dict(r=-70, y=-30), "upperarm.r": dict(r=70, y=30)}, ease="linear")
r.key(44, {"head": dict(p=0), "chest": dict(p=0), "spine": dict(p=0), "upperarm.l": dict(r=0, y=0), "upperarm.r": dict(r=0, y=0)}, ease="inout")
r.expression(0, "neutral").expression(6, "angry", 0.8).expression(11, "shout", 1.0).expression(32, "shout", 1.0).expression(44, "neutral")
r.bake()

ab.export_boss(OUT, arm, scale=SCALE if SCALE != 1 else None)
blend = os.path.join(lib.REPO, "assets-src", "bosses", "gary", "gary_rig.blend")
print("[demo] fini ->", OUT)
