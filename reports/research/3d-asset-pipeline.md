# Research: 3D asset pipeline for BROSKIS v1 (issue #6)

Date: 2026-10-25 · Parent map: #1 · Prices and terms were read on this date and change often.

**Decision this unblocks:** how v1 content gets made (≈30 object weapons, 1 player fighter, gang bots,
2 bosses, 2 arenas), and whether we pay for a 3D generator. That is a supplier and money choice, so Adem decides.

**Budget it has to fit:** mid-range Android through Capacitor, 50-100 draw calls, 100-200k visible
triangles. In a fight: 1 player + 3 bots (or 1 boss) + weapons in hand + flying projectiles + the arena.
Rough split: arena ≤ 60k tris and ≤ 30 draw calls, each fighter ≤ 8-12k tris, each weapon ≤ 1.5k tris.
All of it in the existing cartoon toon look (`MeshToonMaterial`, flat colours).

---

## 1. What we already have

| Where | What | Licence | Useful for v1? |
|---|---|---|---|
| `public/assets/packs/animations/` | KayKit *Character Animations 1.1*: 8 `Rig_Medium_*.glb` (melee, ranged, movement, general…) | CC0 (`License.txt`, Kay Lousberg) | **Yes**: one shared humanoid skeleton and its clips for every fighter |
| `public/assets/characters/` | KayKit `barbarian.glb`, `knight.glb` | CC0 | Bodies to re-skin and kitbash |
| `public/assets/packs/{hexagon,pirate,restaurant,furniture}` | Kenney / KayKit props (barrel, bottle, crates, kitchen…) | CC0 | Arena dressing, a few weapons (bottle, barrel) |
| `public/assets/arena-kit/` | ~35 home-made `.glb` pieces (platforms, rafts, rocks, cup, sugar…) | ours | Proof that kit-based arenas already work in the engine |
| `public/assets/armes/` | 8 weapons as **flat `.jpg` pictures** + `.wav` (baguette, banana, frying pan, gnome, office chair, rubber duck, smartphone, stapler) | ours | The list is a seed; there is no 3D weapon model yet |
| `C:\Users\Adem\Desktop\Rendus 3D` (34 MB) | 3 personal Blender scenes: *Donut*, *Maison*, *Singe* (`.blend` + renders) | Adem's | Learning scenes, realistic style; not game assets |
| `C:\Users\Adem\Poliigon` (255 MB) | Poliigon realistic PBR texture sets at 2K (ceramic glaze, coffee, strawberry glaze, donut pastry, bronze, rust, quartzite) + one model, a ceramic cup (`.blend`) | Poliigon licence (royalty-free; check before shipping) | Little: photo-real PBR clashes with the toon look and is heavy on mobile |
| Machine | **Blender 5.0 installed** (`C:\Program Files\Blender Foundation\Blender 5.0\blender.exe`) | GPL | An agent can drive it headless from the command line |

---

## 2. The four ways to make the assets

### A. Blender driven by agents through Python (procedural modelling)

- **How:** an agent writes a Python script, runs `blender.exe --background --python make_frying_pan.py`,
  the script builds the object from primitives (cylinder, bevel, boolean, array, curve) and exports
  `.glb` with `bpy.ops.export_scene.gltf`. Blender runs without a window through its command-line
  arguments (`--background`, `--python`): https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html.
  The community add-on *blender-mcp* (MIT, 32k stars) also lets an agent drive a live Blender
  session: https://github.com/ahujasid/blender-mcp.
- **Cost:** €0.
- **Quality:** very good for **hard, simple, everyday objects**: frying pan, stapler, phone, chair,
  mug, bottle, plunger, umbrella, traffic cone, baseball bat… These are cylinders, boxes and bevels,
  and the chunky toy look of BROSKIS rewards simple shapes. Weak for **organic shapes** (faces, a
  gnome, a rubber duck, a banana): doable with metaballs and sculpted spheres, but they look rough.
- **Licence:** 100% ours.
- **Mobile readiness:** the best of the four. We pick the triangle count (300-1,500 per weapon), every
  object samples **one shared palette texture** (a 256 px grid of the art tokens' colours, like the
  Quaternius and Kenney atlases), so all weapons can share a single material.
- **Agent autonomy:** high. The script is code: it lives in git, can be edited and re-run, and changing
  a colour token rebuilds all 30 objects. The agent checks its work with a render or an in-game
  capture (`node tools/capture.mjs`). The human eye is still needed for the "is it charming" call.
- **Limit:** rigging and animating characters by script is possible but fragile. Use it for props,
  weapons and arena pieces, not for bodies.

### B. Kitbashing CC0 packs (Kenney, KayKit, Quaternius, Poly Pizza)

- **Licences (primary sources):**
  - Kenney: all assets CC0, commercial use OK, attribution optional (https://kenney.nl/support).
  - Quaternius: all models CC0, commercial use OK, no attribution, modification allowed; most packs
    use a single atlas texture (https://quaternius.com/faq.html).
  - KayKit (Kay Lousberg): CC0, stated in the licence file already in our repo
    (`public/assets/packs/animations/License.txt`).
  - Poly Pizza: **licence varies per model** (CC0 or CC-BY). Its terms only say "adhere to the
    Creative Commons license that applies at the time of download" (https://poly.pizza/docs/tos), and
    they forbid scraping outside the official API. Take Quaternius/Kenney files from their own sites
    instead, and log the author of every CC-BY model.
- **Cost:** €0.
- **Quality:** clean low-poly with a consistent style inside a pack, but **generic**: other games use
  the same models. A pack alone will not give a recognisable BROSKIS identity.
- **Mobile readiness:** excellent. These packs are built for games: a few hundred to a few thousand
  triangles, atlas textures, glTF/FBX provided.
- **Agent autonomy:** high for finding, importing, recolouring and assembling (Blender script, or
  directly in Three.js). Low for "does this fit our style": the human decides.
- **Best use:** **fighter and bot bodies** on the KayKit skeleton we already animate (one rig, all
  clips shared, so a new bot costs a re-colour and an accessory, not a new animation). Arena dressing.
  A few weapons that already exist in packs.

### C. Image-to-3D / text-to-3D generators

| | Meshy | Tripo | Rodin (Hyper3D) |
|---|---|---|---|
| Free plan | 100 credits/mo, ≈10 assets; **CC BY 4.0** (commercial use with attribution) | 200 credits/mo; **IP belongs to Tripo** (unusable for a commercial game) | Free generation, pay per result at $1.5/credit; 10 private assets |
| Cheapest paid plan | Pro **€19/mo**: 1,000 credits ≈ 100 assets, "private & customer owned" licence | Professional **$20/mo** ($13 annual): 3,000 credits; full commercial use once the model is private | Creator **$30/mo** ($24 annual): ≈60 models, "unlimited export and any use" |
| Low-poly control | `smart-topology` models with a target of 100-30,000 faces, or remesh 100-300,000 | "Smart Mesh / Smart Low-poly" add-on, retopology | "Smart Low-Poly", baked normals |
| Rigging | API auto-rig: **humanoid bipeds only**, model ≤ 320k faces, facing +Z | Auto-rig, 20 credits | Not on the plans page |
| Sources | https://www.meshy.ai/pricing · https://docs.meshy.ai/en/api/image-to-3d · https://docs.meshy.ai/en/api/rigging · https://docs.meshy.ai/en/api/pricing | https://www.tripo3d.ai/product-doc/getting-started/pricing-credits · https://www.tripo3d.ai/help/privacy-policy/how-to-use-tripo-models-commercially · https://developers.tripo3d.ai/en/pricing | https://hyper3d.ai/pricing |

- **Cost for v1:** about **€19-40 total** (one or two months of Meshy Pro or Tripo Professional cover
  50-100 attempts). API calls need prepaid credits (Meshy API: 15-30 credits per image-to-3D).
- **Quality:** the shape is impressive and fast (minutes per object), especially for organic shapes
  (gnome, duck, banana, a boss's head). Three recurring problems for us:
  1. **Baked texture, not a toon look.** The output is a painted PBR texture with fake lighting.
     Under our toon shading it looks "AI-ish" next to clean, flat-coloured assets. Fix: throw the
     texture away and recolour in Blender with the shared palette (agent-scriptable, but the result has
     to be checked by eye).
  2. **Messy topology** even when low-poly: fine for a static weapon, risky for a deforming character.
  3. **Inconsistent style** between generations: 30 weapons from 30 prompts do not look like one family
     unless we feed them the same reference images (which first need our art direction sheets).
- **Licence:** OK on **paid** plans. Meshy free = attribution required; Tripo free = unusable. The
  input image must be ours (Tripo's help page warns about this explicitly).
- **Mobile readiness:** medium. Every file needs a pass: decimate, recolour, re-pivot, rescale,
  compress.
- **Agent autonomy:** high **if** Adem provides an API key (Meshy also offers an MCP server and a CLI).
  The agent can then batch-generate, remesh and post-process. Paid calls need Adem's go each time
  (repo rule).

### D. Procedural generation in Three.js code

- Build shapes at runtime from `LatheGeometry`, `ExtrudeGeometry`, boxes and cylinders (the repo already
  builds its FX this way, e.g. `src/scene/weapons/blast.ts`, `flight.ts`).
- **Cost** €0, **licence** ours, **mobile** excellent (tiny download, no files to load).
- **Quality:** fine for FX, projectiles, simple props, arena platforms. Poor for anything that needs
  modelled detail; also harder to preview and tune than a `.glb`, and mixes art with game code.
- **Agent autonomy:** total, but approach A gives the same freedom with a better toolbox (bevels,
  booleans, UV, export) and keeps assets out of the game code.

---

## 3. Summary grid

| | Cost | Cartoon quality | Commercial licence | glTF / mobile | Agent alone |
|---|---|---|---|---|---|
| A. Blender + Python | €0 | Good (hard objects) · weak (organic) | Ours | Excellent | High |
| B. CC0 kitbash | €0 | Good but generic | CC0 (Poly Pizza: check per model) | Excellent | High (style: human) |
| C. Generators | €19-40 | Strong shapes, off-style textures | Paid plan required | Medium: cleanup pass | High with a key, every call paid |
| D. Code procedural | €0 | Basic | Ours | Excellent | Total |

---

## 4. Recommendation: a hybrid with one shared look

| Asset | Main route | Backup |
|---|---|---|
| ~30 object weapons | **A** (Blender scripts, one palette texture, ≤ 1.5k tris) | **C** only for the 5-8 organic ones (gnome, duck, banana…), recoloured with the palette |
| Player fighter + gang bots | **B**: KayKit bodies on the skeleton we already animate, recoloured, plus accessories made in A | C plus Meshy auto-rig if KayKit proportions don't match the art direction |
| 2 bosses | **B + A**: a scaled KayKit body with big, specific parts (helmet, arms, a prop) made in A | C for a one-off head or silhouette, cleaned up in Blender |
| 2 arenas | **A + B**: modular pieces (like the current `arena-kit/`) plus Kenney/KayKit dressing | D for moving or collapsing parts |

**Shared pipeline (whatever the route):** source (script, pack or generator) → Blender pass (palette
recolour, pivot, real-world scale) → export `.glb` → `gltf-transform optimize` (meshopt compression,
dedup, join, WebP/KTX2 textures; https://gltf-transform.dev/cli) → **a budget-check script that blocks
the merge** (triangles, draw calls, texture size per asset, read with `gltf-transform inspect`) →
in-game capture. Every asset gets a line in an `ASSETS.md` licence log (source, licence, author).

**Why:** A and B cost nothing, stay 100% ours or CC0, are mobile-ready by construction, and agents can
redo them in bulk when the art direction changes. The bible says everything is still to be reinvented,
so re-running is the main need. Generators are fast at shapes but fight our toon look and add a monthly
cost; keep them as a targeted tool for organic shapes.

**Proof before committing (a small spike, ~1 h of agent time, €0):** an agent builds 3 weapons with
Blender scripts (frying pan, stapler, rubber duck: two easy, one organic), runs them through the
pipeline and shows them in hand in a real fight capture. If the duck looks bad, that measures exactly
how much C we need.

## 5. Open points for Adem

1. Approve the hybrid (A + B, C as a backup)? Default if no answer: yes, start with the €0 spike.
2. Generator: if the spike shows we need one, Meshy Pro (€19, one month, already has MCP/CLI) or none?
   Default: none until the spike is done.
3. Can an agent install `@gltf-transform/cli` as a project dev dependency (only one person installs npm
   packages)? Default: yes, in the lot that builds the pipeline.
4. Weapon art direction (reference sheet, palette) comes from the bible: the weapon scripts wait for it,
   the pipeline and the spike do not.

## 6. Not verified

- Rodin's rigging, polycount limits and free-plan licence details (the pricing page does not state them).
- Real triangle counts of generator outputs at a given target; no generation was run (no paid API, no
  account).
- Quality of agent-written Blender scripts on organic shapes: an estimate until the spike runs.
- The Poliigon licence terms were not re-read; that content is unlikely to be used anyway.
