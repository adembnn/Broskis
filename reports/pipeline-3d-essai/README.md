# 3D pipeline trial — scripted Blender weapons (issue #23, feeds #24)

Goal: measure whether an agent scripting Blender headless can produce v1 weapons
(≤ 1,500 tris, chunky cartoon look) cheaply enough to make ~30 objects.

## Method

- One shared helper `tools/pipeline-3d/common.py` (palette materials from
  `src/art/tokens.js` only, primitives + bevels, glb export, Workbench preview render),
  and one script per weapon: `frying_pan.py`, `stapler.py`, `rubber_duck.py`.
  Re-runnable: `blender.exe --background --python tools/pipeline-3d/<name>.py`.
- **Colour approach: flat-colour materials** (one Principled BSDF per colour, roughness
  0.9, no textures) — chosen over the shared palette-atlas texture because it is simpler
  and the toon look wants flat fills anyway; materials dedup/join fine in optimize.
- Convention: face = +Z, grip = −Y in the exported glb (matches the shield fallback).
- Optimised with `@gltf-transform/cli@4.5.1` via npx (published 2026-09-28, >7 days):
  `optimize in.glb out.glb --compress false|meshopt --texture-compress false`.
- In-game: temporary hook in `src/scene/weapons/visual.ts` maps the three preset
  `stickerUrl`s to `/assets/pipeline-3d/*.glb` via `loadGltf` (shared GLTFLoader +
  MeshoptDecoder). Both players' loadouts set to the three weapons through
  `startMatch({ weapons })` (`tools/pipeline-3d/capture.mjs`).

## Versions

Blender 5.0.1 · gltf-transform 4.5.1 · three 0.186 · Windows, headless `--background`.

## Measurements (from `gltf-transform inspect`, stat bytes)

| Object | Tris (all variants) | Meshes raw→opt | Materials | Raw bytes | Optimized | Meshopt |
|---|---|---|---|---|---|---|
| frying-pan | 616 | 4→2 | 2 | 43 296 | 33 424 | 10 692 |
| stapler | 476 | 5→3 | 3 | 36 436 | 28 144 | 10 556 |
| rubber-duck | 1 204 | 7→3 | 3 | 40 360 | 30 088 | 12 984 |

No textures. `optimize` joins same-material parts (fewer draw calls) and strips
unused TEXCOORDs. Meshopt = −68 % bytes vs raw.

| Object | Authoring (agent wall-clock, script → accepted render) | Blender run |
|---|---|---|
| frying-pan | ~12 min (incl. orientation fix + shared helper) | ~7 s |
| stapler | ~6 min | ~5 s |
| rubber-duck | ~18 min (one extra iteration: beak/tail) | ~6 s |

In-game glb load (`performance.now` around `loadGltf`, dev server):
cold ~270–470 ms per file (first fetch+decode), warm/cache hits ~2–90 ms.
Each glb is fetched once and shared via `gltf-cache`.

## Visual verdict

See `*-preview.png` (Workbench render) and `*-held.png` / `*-flight.png` (real fight).

- **Frying pan: good.** Reads instantly — dark disc + pale handle, racket-like. The
  shield category turns it into a huge dark disc wall when fired; correct behaviour,
  looks right.
- **Stapler: acceptable.** Clear stapler silhouette; the P1 red renders salmon-pink
  under the scene lighting (flat colours lose saturation — known look, the 2D stickers
  cheat with printed shading). Small at fight distance.
- **Rubber duck: mediocre but usable.** Clearly "yellow bath bird" in silhouette
  (round body, tail fin, eyes) but the beak is weak — reads edge-on; honestly closer
  to a chick than the classic duck. With ~1 more iteration (beak wider/lower, head
  tilt) it would pass. This is the realistic ceiling of primitives-only modelling.

Problems hit: Blender 5.0 localised node names (`nodes['Principled BSDF']` fails —
use `bl_idname`); orientation needed an explicit bake step (`rotate_all`) because the
game expects face=+Z; palette has no orange so the beak uses P1 red and the duck body
uses ALERTE (only yellow) — both wash out paler under the toon lighting.

## Cost to script all ~30 weapons this way

Hard objects: **5–10 min of agent time each** once `common.py` exists (stapler
proved it). Organic: **15–25 min** each with a revision loop. Estimate: 30 objects ≈
3–5 agent-hours + a human eyeball pass on previews. €0, all ours, re-runnable when
the palette changes — palette edits rebuild everything for free.

Recommendation for #24: route A (scripts) covers most of the catalogue; keep
generators (route C) only for the handful of organic shapes where the duck's "chick"
result isn't good enough (gnome face, banana).
