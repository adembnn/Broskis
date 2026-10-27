"""Aperçus d'un boss : tour de table en T-pose + poses de vrais clips du jeu (preuve d'animation)."""
import bpy, os, math
import lib


def _hidden(o, prefixes):
    return any(o.name.startswith(p) for p in prefixes)


def run(name, arm, variants, target, dist, clips):
    out = os.path.join(lib.BLENDER_PREVIEW, name)
    os.makedirs(out, exist_ok=True)
    cam = lib.setup_render(760, 760)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("_")]
    for tag, hide in variants:
        for o in meshes:
            o.hide_render = _hidden(o, hide)
        # tour de table en pose de repos (T-pose)
        arm.animation_data.action = None
        bpy.context.scene.frame_set(1)
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.location = (0, 0, 0)
        for az, lab in ((0, "front"), (40, "three4"), (90, "side"), (180, "back")):
            lib.aim(cam, target, az, 8, dist)
            lib.render(os.path.join(out, f"{tag}_turn_{lab}.png"))
        # poses de clips réels
        for i, (clip, frac, az, el) in enumerate(clips):
            act = bpy.data.actions[clip]
            arm.animation_data.action = act
            f0, f1 = act.frame_range
            bpy.context.scene.frame_set(int(f0 + (f1 - f0) * frac))
            bpy.context.view_layer.update()
            lib.aim(cam, target, az, el, dist)
            lib.render(os.path.join(out, f"{tag}_clip_{i}_{clip}.png"))
    print("[render] ->", out)
