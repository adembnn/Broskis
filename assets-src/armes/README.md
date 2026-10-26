# 3D weapon sources

Sources for the optimized glbs shipped in `public/assets/armes3d/` (issue #23).
Each model carries an empty `grip` node at the hold point (frying pan: handle end;
stapler: pistol grip; duck: low belly). The game parents the model to the hand slot
at that node — keep the node in future exports.

## Sources

- `frying-pan-v2-final.blend` — frying pan (Pan of Steel). Procedural hard-surface
  model (Blender Python), bowl + wrapped handle + hang ring. Baked 1024 albedo
  (mid-value blue-grey interior, steel rim, brown wrap, red fist emblem).
- `weapons-v2.blend` — stapler + pan working scene. The stapler (Crimson Clincher)
  is modelled here; orientation: muzzle +X, up +Y, side faces glTF +Z.
- `duck/raw/rubber-duck.blend` — rubber duck (Quack Attack); `duck/duck.py` is the
  generator script, `duck/sheet.py` renders the review contact sheet.
  Orientation: up +Y, face +Z.

## Export (per model)

Blender glTF export, defaults: +Y up, apply modifiers, one UV set (no lightmap UV2).
Normals outward — an inverted face floods the baked albedo under the toon ramp.

## Optimisation (gltf-transform 4.5.1)

    npx @gltf-transform/cli@4 optimize in.glb out-512.glb \
      --compress meshopt --simplify false --palette false --instance false \
      --join-named false --flatten false --join false --prune false \
      --texture-size 512 --texture-compress webp

`--prune false` is required: it would delete the empty `grip` node.
Result: pan 65 Ko, stapler 85 Ko, duck 95 Ko (~4k–6k tris, one 512 WebP map).

## Checks before committing a new model

- `grip` node present in the exported glb (inspect: `nodes[].name`).
- Normals outward (no black-disc interior), baked albedo mid-value or lighter —
  the game's ACES grade + toon ramp crushes dark tones ~3x.
- Orientation matches the slot convention (see `WEAPON_FX.slotPose`/`orient`).
