# Brief: one BROSKIS 3D weapon (shared by every weapon agent)

Quality bar: premium stylized mobile prop (Brawl Stars / Supercell): chunky, exaggerated shapes, a readable silhouette, chunky bevels, lighting painted into the texture. Not a primitive assembly. A stranger must name the object in 1 second.

## Tools and constraints
- Blender 5.0, HEADLESS only: `"C:\Program Files\Blender Foundation\Blender 5.0\blender.exe" --background --python <script>`. Never use the live Blender session or the Blender MCP (other agents use it).
- Your own folder under `C:\Users\Adem\Broskis-essai-3d\out\pipeline-3d\<object>\`, holding a re-runnable script `<object>.py`.
- Proven template: `C:\Users\Adem\Broskis-essai-3d\out\pipeline-3d\duck\duck.py` (the duck was accepted). Read it first and reuse its structure: modelling, normals check, UV, bake, export.
- Identity reference (our own art): `C:\Users\Adem\Broskis\public\assets\armes\<object>.jpg`. The weapon name and category are in `C:\Users\Adem\Broskis\src\gameplay\catalogue\armes.ts`.
- Don't touch the game repo, don't commit, don't install anything, no paid services.

## Recipe
1. Modelling: smooth well-proportioned forms (subdivided/remeshed, then reduced), Bevel modifier (`limit_method='ANGLE'`, `harden_normals=True`, `use_clamp_overlap=True`), `shade_smooth_by_angle()`. Exaggerate what makes the object recognisable.
2. Every island's normals must face OUTWARD (`bmesh.ops.recalc_face_normals`, then a signed-volume check per island). Inverted normals make it render black in game. Report the check.
3. Budget: ≤ 6,000 triangles. One mesh, one UV map (delete extra UV layers), Smart UV Project (60°, margin 0.006).
4. Painted albedo, 1024, Cycles EMIT bake. One material per part during the bake, each an Emission of:
   - AO^1.3 mixing shadow → base;
   - a top light from normal Z (MapRange 0.35 → 1, ×0.40) toward the highlight;
   - a gloss streak (dot(N, (-0.62,-0.55,0.56)) smoothstep 0.80 → 0.93, ×0.55);
   - a Bevel-node edge highlight;
   - a noise multiply of 0.94-1.06.

   Shadows hue-shifted (cooler), highlights warmer. After the bake, use one final Principled material with the image.
5. Colours: LIGHT, mid-value and saturated. The game's toon ramp + ACES crush dark albedos to black. Use the palette from `src/art/tokens.js` where it fits (ink `#2B1D14` instead of black, P1 red `#E0452B`, alert yellow `#F7C325`, paper `#F3E3C3`); steel shadow `#6C7680` / base `#9CA6AE` / high `#D2D8D8`.
6. Orientation: glTF is +Y up (`export_yup=True`). For a blaster: muzzle along Blender +X, grip down, so it becomes glTF +X muzzle / +Y up. For a shield: its "face" toward Blender -Y, i.e. glTF +Z. For grenades and throwables: the object upright, its face toward Blender -Y.
7. Add an Empty named exactly `grip`, parented to the mesh, at the point the fist holds (handle, grip, base…).
8. Export: `bpy.ops.export_scene.gltf(filepath=..., export_format='GLB', use_selection=True, use_active_scene=True, export_yup=True, export_apply=True, export_image_format='AUTO', export_materials='EXPORT', export_extras=True)`, with the mesh and `grip` selected. Strip vertex colour attributes before export: they would multiply into the texture. Output `<folder>\raw\<object>.glb` and save the .blend.
9. Look at your work: render previews (front, 3/4 above, side, back) with the baked texture plus a small black-silhouette render, and LOOK at them. Iterate until it passes the 1-second test and looks premium. At most 6 iterations. Previews go in `<folder>\previews\`.

## Report
The glb, .blend, script and previews paths; tris; normals check; grip position; the iterations; an honest self-critique.
