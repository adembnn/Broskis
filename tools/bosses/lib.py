"""Bibliothèque Blender commune des boss (fiche #16).

Un boss = des pièces de mesh, chacune attachée à 100 % à UN os du squelette KayKit Rig_Medium du jeu
(mêmes noms d'os), donc tous les clips du pack (idle, run, throw, hit, death, 100+ clips) le font bouger sans
retargeting. Pose de repos = T-pose, face vers -Y, pieds à z = 0 (comme les persos KayKit).

Lancer :  blender --background --python tools/bosses/<boss>.py
"""
import bpy, bmesh, math, os, sys, subprocess, mathutils
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(HERE, "_cache")          # non commité : GLB KayKit décompressé
OUT = os.path.join(REPO, "assets-src", "bosses")
BLENDER_PREVIEW = os.path.join(REPO, "reports", "bosses", "3d")


def _ensure_rig_glb():
    """Le GLB KayKit du jeu est compressé meshopt (illisible par Blender) : on le décompresse une fois."""
    os.makedirs(CACHE, exist_ok=True)
    dst = os.path.join(CACHE, "barbarian.glb")
    if not os.path.exists(dst):
        src = os.path.join(REPO, "public", "assets", "characters", "barbarian.glb")
        subprocess.run(f'npx -y @gltf-transform/cli@4 copy "{src}" "{dst}"', shell=True, check=True)
    return dst


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def load_rig():
    """Importe le squelette Rig_Medium + ses 13 clips, supprime tous les meshes KayKit. Renvoie l'armature."""
    bpy.ops.import_scene.gltf(filepath=_ensure_rig_glb())
    arm = None
    for o in list(bpy.context.scene.objects):
        if o.type == "ARMATURE":
            arm = o
    for o in list(bpy.context.scene.objects):
        if o.type != "ARMATURE":
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = "Rig"
    arm.animation_data_create()
    for a in bpy.data.actions:
        a.use_fake_user = True
    arm.animation_data.action = None
    return arm


# ---------------------------------------------------------------- matériaux
_mats = {}


def mat(name, rgb, rough=0.75, metal=0.0, emit=None):
    """Matériau Principled simple (le glTF l'exporte tel quel). rgb = '#RRGGBB'."""
    key = (name, rgb, rough, metal, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    outn = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])
    c = hex_to_lin(rgb)
    bsdf.inputs["Base Color"].default_value = (*c, 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit:
        bsdf.inputs["Emission Color"].default_value = (*hex_to_lin(emit), 1)
        bsdf.inputs["Emission Strength"].default_value = 1.0
    m["base_hex"] = rgb
    _mats[key] = m
    return m


def hex_to_lin(h):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in srgb]


# ---------------------------------------------------------------- primitives arrondies
def _finish(o, material, bevel=0.0, smooth=True, subsurf=0):
    o.data.materials.clear()
    o.data.materials.append(material)
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    if subsurf:
        mod = o.modifiers.new("subsurf", "SUBSURF")
        mod.levels = subsurf
        mod.render_levels = subsurf
    return o


def sphere(name, loc, scale, material, seg=None, rings=None, rot=(0, 0, 0)):
    big = max(scale) if hasattr(scale, "__len__") else scale
    if seg is None:   # budget : plus de facettes seulement là où la silhouette est grande
        seg, rings = (28, 16) if big > 0.45 else (18, 10) if big > 0.2 else (12, 7) if big > 0.08 else (8, 5)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3
    return _finish(o, material)


def box(name, loc, size, material, bevel=0.03, rot=(0, 0, 0)):
    """Boîte aux arêtes biseautées (size = dimensions totales)."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return _finish(o, material, bevel=bevel, smooth=True)


def cyl(name, loc, radius, depth, material, rot=(0, 0, 0), seg=14, bevel=0.0, taper=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if taper is not None:
        # taper = rayon du dessus relatif (cône tronqué)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        for v in bm.verts:
            if v.co.z > 0:
                v.co.x *= taper
                v.co.y *= taper
        bm.to_mesh(o.data)
        bm.free()
    return _finish(o, material, bevel=bevel)


def cone(name, loc, r1, r2, depth, material, rot=(0, 0, 0), seg=16):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return _finish(o, material)


def torus(name, loc, major, minor, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=22, minor_segments=7)
    o = bpy.context.active_object
    o.name = name
    return _finish(o, material)


def join(name, objs, material=None):
    """Fusionne plusieurs objets (modificateurs appliqués) en un seul mesh, un seul matériau."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    for o in objs:
        for m in list(o.modifiers):
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    o.name = name
    if material:
        o.data.materials.clear()
        o.data.materials.append(material)
    return o


def text_mesh(name, text, loc, size, material, rot=(math.pi / 2, 0, 0), extrude=0.01):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.body = text
    o.data.size = size
    o.data.extrude = extrude
    o.data.align_x = "CENTER"
    o.data.align_y = "CENTER"
    o.name = name
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    o.data.materials.append(material)
    return o


# ---------------------------------------------------------------- liaison au squelette
def bind(obj, arm, bone, name=None):
    """Attache `obj` à 100 % à l'os `bone` (mesh skinné, un seul groupe de sommets, poids 1)."""
    if name:
        obj.name = name
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    for m in list(obj.modifiers):  # applique biseaux et subsurf avant le skin
        if m.type in ("BEVEL", "SUBSURF", "MIRROR"):
            bpy.ops.object.modifier_apply(modifier=m.name)
    obj.vertex_groups.clear()
    vg = obj.vertex_groups.new(name=bone)
    vg.add([v.index for v in obj.data.vertices], 1.0, "REPLACE")
    obj.parent = arm
    obj.parent_type = "OBJECT"
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    mod = obj.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    return obj


def mirror_x(obj, name):
    """Copie miroir en X (gauche -> droite) : renvoie la copie."""
    c = obj.copy()
    c.data = obj.data.copy()
    c.name = name
    bpy.context.collection.objects.link(c)
    c.scale.x *= -1
    bpy.context.view_layer.objects.active = c
    bpy.ops.object.select_all(action="DESELECT")
    c.select_set(True)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.flip_normals()
    bpy.ops.object.mode_set(mode="OBJECT")
    return c


# ---------------------------------------------------------------- clips personnalisés
def new_action(arm, name):
    a = bpy.data.actions.new(name)
    a.use_fake_user = True
    arm.animation_data.action = a
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return a


def key_rot(arm, bone, frame, euler_deg):
    pb = arm.pose.bones[bone]
    pb.rotation_quaternion = Euler([math.radians(x) for x in euler_deg], "XYZ").to_quaternion()
    pb.keyframe_insert("rotation_quaternion", frame=frame)


def key_loc(arm, bone, frame, loc):
    pb = arm.pose.bones[bone]
    pb.location = loc
    pb.keyframe_insert("location", frame=frame)


# ---------------------------------------------------------------- vérifications automatiques
def check(arm, max_tris=14000):
    """Garde-fous : poids, noms d'os, budget. Lève une erreur (bloque la fusion)."""
    bones = {b.name for b in arm.data.bones}
    tris = 0
    errs = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH":
            continue
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
        if o.parent != arm:
            errs.append(f"{o.name}: pas attaché à l'armature")
        names = {g.name for g in o.vertex_groups}
        if not names or not names <= bones:
            errs.append(f"{o.name}: groupes de sommets invalides {names - bones}")
        if len(o.data.materials) != 1:
            errs.append(f"{o.name}: {len(o.data.materials)} matériaux (1 attendu)")
    if tris > max_tris:
        errs.append(f"{tris} triangles > budget {max_tris}")
    print(f"[check] {tris} triangles, {len([o for o in bpy.context.scene.objects if o.type=='MESH'])} meshes")
    if errs:
        raise SystemExit("CHECK ÉCHEC:\n" + "\n".join(errs))
    return tris


def export_glb(path, with_actions=True):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", export_apply=False, export_animations=with_actions,
        export_animation_mode="ACTIONS", export_yup=True, export_skins=True, export_def_bones=False,
        export_extras=True,
    )


# ---------------------------------------------------------------- rendu d'aperçu (toon + contour)
def _toonify_for_render():
    """Remplace chaque matériau par une version toon 3 tons (rendu d'aperçu seulement, jamais exporté)."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not o.data.materials:
            continue
        src = o.data.materials[0]
        hexv = src.get("base_hex", "#cccccc")
        m = bpy.data.materials.new(src.name + "_toon")
        m.use_nodes = True
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        emit = nt.nodes.new("ShaderNodeEmission")
        diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
        s2r = nt.nodes.new("ShaderNodeShaderToRGB")
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.62, 0.55, 0.72, 1)   # ombre froide
        e = ramp.color_ramp.elements.new(0.30)
        e.color = (0.88, 0.84, 0.9, 1)
        e2 = ramp.color_ramp.elements.new(0.62)
        e2.color = (1.0, 0.98, 0.94, 1)
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        mixc.blend_type = "MULTIPLY"
        mixc.inputs["Factor"].default_value = 1.0
        mixc.inputs["B"].default_value = (*hex_to_lin(hexv), 1)
        nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
        nt.links.new(s2r.outputs["Color"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mixc.inputs["A"])
        nt.links.new(mixc.outputs["Result"], emit.inputs["Color"])
        nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
        o.data.materials[0] = m
        o.display_type = "TEXTURED"


def setup_render(w=900, h=900):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w") if not sc.world else sc.world
    sc.world.use_nodes = True
    wn = sc.world.node_tree
    for n in list(wn.nodes):
        wn.nodes.remove(n)
    bg = wn.nodes.new("ShaderNodeBackground")
    wo = wn.nodes.new("ShaderNodeOutputWorld")
    wn.links.new(bg.outputs["Background"], wo.inputs["Surface"])
    bg.inputs["Color"].default_value = (0.93, 0.86, 0.72, 1)
    bg.inputs["Strength"].default_value = 1.0
    # contour (Freestyle) : le contour épais du style du jeu
    sc.render.use_freestyle = True
    sc.render.line_thickness = 1.6
    vl = sc.view_layers[0]
    vl.use_freestyle = True
    fs = vl.freestyle_settings
    for ls in list(fs.linesets):
        fs.linesets.remove(ls)
    ls = fs.linesets.new("outline")
    ls.select_silhouette = True
    ls.select_border = True
    ls.select_crease = True
    fcol = bpy.data.collections.new("_floorcol")
    bpy.context.scene.collection.children.link(fcol)
    ls.select_by_collection = True
    ls.collection = fcol
    ls.collection_negation = 'EXCLUSIVE'
    ls.linestyle.color = (0.17, 0.11, 0.08)
    ls.linestyle.thickness = 3.0
    # sol qui reçoit l'ombre
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, -0.001))
    fl = bpy.context.active_object
    fl.name = "_floor"
    for c in fl.users_collection:
        c.objects.unlink(fl)
    bpy.data.collections["_floorcol"].objects.link(fl)
    fm = bpy.data.materials.new("floor")
    fm["base_hex"] = "#EDDCB8"
    fl.data.materials.append(fm)
    # lumière : clé chaude, remplissage froid
    bpy.ops.object.light_add(type="SUN", location=(3, -4, 6), rotation=(math.radians(50), 0, math.radians(30)))
    bpy.context.active_object.data.energy = 3.0
    bpy.context.active_object.name = "_sun"
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "_cam"
    sc.camera = cam
    cam.data.lens = 60
    _toonify_for_render()   # après création du sol
    return cam


def aim(cam, target, azimuth_deg, elev_deg, dist):
    az, el = math.radians(azimuth_deg), math.radians(elev_deg)
    # azimut 0 = vue de face (la caméra est du côté -Y, le perso regarde -Y)
    cam.location = (target[0] + dist * math.sin(az) * math.cos(el),
                    target[1] - dist * math.cos(az) * math.cos(el),
                    target[2] + dist * math.sin(el))
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def play_action(arm, name, frame):
    a = bpy.data.actions[name]
    arm.animation_data.action = a
    bpy.context.scene.frame_set(frame)
    bpy.context.view_layer.update()


# ---------------------------------------------------------------- palette (le jeu éclaircit les couleurs de matériau :
# il faut une TEXTURE d'albédo, comme les persos KayKit, sinon tout vire au pastel) + fusion par os
def bake_palette(name, outdir, swatch=16, boost=1.6):
    """Remplace tous les matériaux par UN matériau à texture « palette » (un carré par couleur)."""
    import math as _m
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("_")]
    colors = []
    for o in meshes:
        h = o.data.materials[0]["base_hex"]
        if h not in colors:
            colors.append(h)
    cols = max(2, _m.ceil(_m.sqrt(len(colors))))
    size = cols * swatch
    img = bpy.data.images.new(f"{name}_palette", size, size, alpha=False)
    px = [0.0] * (size * size * 4)
    for i, h in enumerate(colors):
        cx, cy = i % cols, i // cols
        # le grade du jeu (ACES + rampe toon) écrase les tons sombres : on éclaircit l'albédo (R13)
        lin = [min(1.0, c * boost) for c in hex_to_lin(h)]
        for y in range(swatch):
            for x in range(swatch):
                k = ((cy * swatch + y) * size + cx * swatch + x) * 4
                px[k:k + 4] = [lin[0], lin[1], lin[2], 1.0]
    img.pixels = px
    os.makedirs(outdir, exist_ok=True)
    img.filepath_raw = os.path.join(outdir, f"{name}_palette.png")
    img.file_format = "PNG"
    img.save()
    pm = bpy.data.materials.new(f"{name}_palette")
    pm.use_nodes = True
    nt = pm.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    for o in meshes:
        i = colors.index(o.data.materials[0]["base_hex"])
        cx, cy = i % cols, i // cols
        u, v = (cx * swatch + swatch / 2) / size, (cy * swatch + swatch / 2) / size
        me = o.data
        uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
        for d in uv.data:
            d.uv = (u, v)
        me.materials.clear()
        me.materials.append(pm)
    return pm, colors


def merge_by_bone_group(boss):
    """Fusionne les pièces d'un même os ET d'un même groupe de visibilité (propriété `grp`) : moins d'appels de
    dessin. Nom final : <Boss>_<grp>_<os> (le jeu masque par préfixe, ex. Gary_mascot)."""
    buckets = {}
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and not o.name.startswith("_"):
            bone = o.vertex_groups[0].name
            buckets.setdefault((o.get("grp", "body"), bone), []).append(o)
    for (grp, bone), objs in buckets.items():
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        if len(objs) > 1:
            bpy.ops.object.join()
        o = bpy.context.active_object
        o.name = f"{boss}_{grp}_{bone.replace('.', '_')}"
        o.data.name = o.name
    return len(buckets)
