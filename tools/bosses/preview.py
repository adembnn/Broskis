"""Aperçus rapides (Eevee) pour le kit de modélisation : argile ou texturé, planches de contact (numpy, sans PIL)."""
import bpy, math, os
import numpy as np
from mathutils import Vector


def _scene(w=700, h=900, bg=(0.93, 0.86, 0.72)):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    sc.render.use_freestyle = False
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    nt = sc.world.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    b = nt.nodes.new("ShaderNodeBackground")
    o = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(b.outputs[0], o.inputs[0])
    b.inputs[0].default_value = (*bg, 1)
    b.inputs[1].default_value = 0.8
    for ob in list(sc.objects):
        if ob.name.startswith("_pv"):
            bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(30)))
    s = bpy.context.active_object
    s.name = "_pv_sun"
    s.data.energy = 3.0
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(60), 0, math.radians(-140)))
    s2 = bpy.context.active_object
    s2.name = "_pv_fill"
    s2.data.energy = 1.2
    bpy.ops.object.camera_add()
    cam = bpy.context.active_object
    cam.name = "_pv_cam"
    cam.data.lens = 60
    sc.camera = cam
    return cam


def aim(cam, target, az, el, dist):
    a, e = math.radians(az), math.radians(el)
    cam.location = (target[0] + dist * math.sin(a) * math.cos(e), target[1] - dist * math.cos(a) * math.cos(e), target[2] + dist * math.sin(e))
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def clay(kit, outprefix, obj=None, views=((0, 8), (40, 8), (90, 8), (180, 8)), target=(0, 0, 1.0), dist=6.0):
    """Rendu argile (matériau gris, ombrage lisse) de l'objet : vérifie volumes, plis, silhouette."""
    obj = obj or kit.L
    cam = _scene(560, 700)
    m = bpy.data.materials.new("_clay")
    m.use_nodes = True
    nt = m.node_tree
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bs.inputs["Base Color"].default_value = (0.7, 0.62, 0.55, 1)
    bs.inputs["Roughness"].default_value = 0.8
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.hide_render = o is not obj and not o.name.startswith("_det")
    prev = list(obj.data.materials)
    obj.data.materials.clear()
    obj.data.materials.append(m)
    paths = []
    for i, (az, el) in enumerate(views):
        aim(cam, target, az, el, dist)
        p = f"{outprefix}_{i}.png"
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    obj.data.materials.clear()
    for pm in prev:
        obj.data.materials.append(pm)
    return paths


def sheet(paths, out, cols=4):
    """Planche de contact : assemble des PNG (même taille) en grille."""
    imgs = []
    for p in paths:
        im = bpy.data.images.load(p)
        w, h = im.size
        a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
        imgs.append(a)
        bpy.data.images.remove(im)
    h, w = imgs[0].shape[:2]
    rows = (len(imgs) + cols - 1) // cols
    canvas = np.ones((rows * h, cols * w, 4), dtype=np.float32)
    for i, a in enumerate(imgs):
        r, c = divmod(i, cols)
        canvas[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = a
    im = bpy.data.images.new("_sheet", cols * w, rows * h, alpha=True)
    im.pixels = canvas.ravel()
    im.filepath_raw = out
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def pose_sheet(arm, objs, poses, out, cols=4, clay_mat=True, target=(0, 0, 1.15), dist=7.5, az=25, el=8, size=(420, 520), ground=True):
    """Planche de poses : poses = [(clip, image)]. Rend chaque pose (camera fixe) et assemble une planche de contact."""
    import model_kit as mk
    cam = _scene(*size)
    if ground:
        bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.002))
        g = bpy.context.active_object
        g.name = "_pv_floor"
        gm = bpy.data.materials.new("_pv_floor")
        gm.use_nodes = True
        for n in list(gm.node_tree.nodes):
            gm.node_tree.nodes.remove(n)
        d = gm.node_tree.nodes.new("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (0.8, 0.7, 0.5, 1)
        o = gm.node_tree.nodes.new("ShaderNodeOutputMaterial")
        gm.node_tree.links.new(d.outputs[0], o.inputs[0])
        g.data.materials.append(gm)
    prev = {}
    if clay_mat:
        m = bpy.data.materials.new("_clay")
        m.use_nodes = True
        bs = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = (0.75, 0.65, 0.58, 1)
        for o in objs:
            prev[o] = list(o.data.materials)
            o.data.materials.clear()
            o.data.materials.append(m)
    paths = []
    for i, (clip, frame) in enumerate(poses):
        mk.pose_to(arm, clip, frame)
        aim(cam, target, az, el, dist)
        p = f"{out}_p{i}.png"
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
    mk.reset_pose(arm)
    for o, ms in prev.items():
        o.data.materials.clear()
        for m in ms:
            o.data.materials.append(m)
    sheet(paths, out + "_sheet.png", cols)
    for p in paths:
        os.remove(p)
    return out + "_sheet.png"
