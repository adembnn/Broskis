# Style D weapon redo (#34)

Procedural Blender scripts for the 8 weapons in the "patched-up touring" style (#15).
Board validated by Adem on 2026-10-27 (`reports/armes-catalogue/style-d/planche-8-armes.png`); the glbs in `public/assets/armes3d/` are now these models (same file names, so `src/` is unchanged).

Replay one weapon (Blender 5.0, Cycles CPU, ~40 s), then the images and the board:

    blender -b -P assets-src/armes/<dir>/<script>.py -- <workdir>
    python assets-src/armes/style-d/compose.py images <workdir> reports/armes-catalogue/style-d <name>
    python assets-src/armes/style-d/compose.py board reports/armes-catalogue/style-d

| name | dir / script | rarity |
|---|---|---|
| duck | duck/duck_D.py | Common |
| pan | frying-pan/pan.py | Common |
| banana | banana/banana_D.py | Common |
| stapler | stapler/stapler_D.py | Rare |
| baguette | baguette/baguette_D.py | Rare |
| chair | office-chair/chair_D.py | Rare |
| gnome | gnome/gnome_D.py | Rare |
| phone | smartphone/phone_D.py | Epic |

`common.py` holds the shared helpers (lathe, sweep, prism, camera fit, 3 passes at 3072 px then
downsampled). Budget: <= 3000 triangles per weapon (the in-game outline draws the mesh twice).
Each model carries a `grip` empty. The .blend files are written to the workdir and not committed.

## glb export

`bash assets-src/armes/style-d/export-all.sh` re-exports the 8 glbs: each script ends with `finish(..., glb=<pose matrix>)`,
which bakes the pose the game expects (blaster muzzle +X; shield bowl or back toward +Z with the grip at the handle;
grenade and throwable upright, face +Z), swaps all materials for ONE palette texture (4x4 swatches, flat colours: the game's
toon material only reads a `map`), keeps the empty `grip` node and drops the outline hull (the game draws its own).
Then `gltf-transform optimize` (meshopt + WebP, `--prune false`). Sizes: 7 to 17 KB each.
