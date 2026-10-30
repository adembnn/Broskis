# R13 · Premium 3D pipeline for BROSKIS v1: animating objects, custom heroes, arena kits

Date: 2026-10-26 · Decision it unblocks: the v1 3D asset pipeline spec (#24).
Repo grounding: `tools/blender/arena_kit.py` (headless Blender, kit pieces, per-vertex AO baked into `COLOR_0`), `tools/vedettes/rig.py` (parents a mesh to a KayKit armature), `tools/assets/optimise.mjs` (gltf-transform meshopt + WebP), weapon trial on #23 (pan, stapler, duck with a `grip` node).

## 1. Animating objects

| Option | Agent-authorable | glTF export | three.js playback | Mobile cost |
|---|---|---|---|---|
| Armature bones in the prop (hinged jaw, spring) | yes: bones, parent mesh to bone, keyframes, NLA | `export_skins`/`export_animations`; one armature per file; no bendy bones | `AnimationMixer.clipAction` | trivial for 1-2 bones |
| Shape keys / morph targets (squash, blink) | yes: `shape_key_add` + keyframed values | `export_morph`; apply modifiers before creating keys (export "apply" drops them) | `morphTargetInfluences` or clip | each key = full vertex copy, few active |
| Rigid node clips (spin, pop, bob) | easiest: keyframe TRS | actions → glTF animations | same mixer | free |
| Procedural spring squash in code (impact juice) | pure TS | n/a | spring on scale | cheapest, reacts to impact speed |

**Recommendation:** rigid node clips baked in the GLB for authored motion (windup, pop, reload) + procedural spring squash-and-stretch in TS for impact juice; bones only for true hinges (stapler jaw); morphs only when the silhouette must deform.
Sources: https://github.com/funwithtriangles/blender-to-threejs-export-guide · https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html · https://threejs.org/manual/pages/animation-system.html · https://www.gamedeveloper.com/game-platforms/instant-game-feel---springs-explained

## 2. Playable characters on the KayKit Rig_Medium skeleton

KayKit packs are CC0 (https://kaylousberg.com/game-assets/character-animations).
1. Import a KayKit character GLB: its armature is Rig_Medium (bone names match `pack.ts`).
2. Model the new hero mesh to KayKit proportions (big head ~1/3 height, chunky body, stub limbs) so all existing clips work without retargeting. Never touch the rest pose.
3. Skin by Data Transfer of vertex groups from a KayKit body (nearest face interpolated) rather than automatic weights (heat weighting fails on separated parts). Normalise, max 4 influences.
4. Remove the KayKit mesh; export skin + armature only, no animations.
5. Runtime: `SkeletonUtils.clone` per instance; pack clips apply directly.
Pitfalls: edited rest pose breaks every clip; bone-name typos silently unbind; mask and hood must be weighted rigidly.
Sources: https://docs.blender.org/manual/en/latest/modeling/modifiers/modify/data_transfer.html · https://threejs.org/docs/pages/module-SkeletonUtils.html

## 3. Arena set pieces

- Modular kit on a fixed grid, pivots at snap points (already the `arena_kit.py` rule); uniform texel density (~128-256 px/m on mobile).
- Read from the chase camera through edge/value contrast, not interior detail.
- Breakables: pre-fracture in Blender (Cell Fracture), clean shards by script, swap intact → fractured on break.
- Lighting: bake (vertex colour AO or albedo); at most one real-time shadow light. glTF has no lightmaps.
Sources: https://aniwala.com/case-studies/ferrous-modular-kit/ · https://jss6088.github.io/projects/agd/destruction-pipeline.html · https://developer.android.com/games/optimize/lighting-for-mobile-games-with-unity

## 4. Quality gate (verifiable from renders)

1. Black silhouette readable at game-camera distance. 2. One dominant shape language per asset. 3. Grayscale: 2-3 value groups. 4. Same bevel class across assets. 5. Readable at real on-screen size over 3 backgrounds. 6. Motion strip at game speed. 7. In-match `tools/capture.mjs` proof.
Sources: https://www.creatuneagency.com/en/blog/character-silhouette-and-readability/ · https://80.lv/articles/001agt-002mrs-hand-painted-overwatch-junkrats-rv-production

## 5. Upgrades to the weapon recipe

- Hue-shifted ramp (warm highlights, cool shadows), not only brightness.
- Shared atlas: 30 weapons in 1-2 shared 2048 atlases, one material.
- KTX2 (ETC1S) instead of WebP: stays compressed on the GPU (4-8× less memory); needs KTX-Software and `KTX2Loader`. Can ship after WebP.
- Texel density target (~256 px/m) measured, not eyeballed.
- Baked top rim in the albedo (MeshToonMaterial has no rim light).
- Keep: `grip` empty, `--flatten false --join false --prune false`, mid-value albedos, outward normals check.

## Recommended pipeline

1. Per-asset spec (silhouette refs, palette tokens, animation list, budget). 2. Headless Blender scripts are the canonical build; the live MCP is for exploration. 3. Model with consistent bevels. 4. Bones only for hinges; otherwise rigid clips. 5. Characters on the KayKit skeleton via weight transfer. 6. Shared atlas. 7. EMIT bake (AO + top light + hue ramp + edge). 8. Kit pieces with vertex AO. 9. Scripted checks (normals, budget, bone names, weights). 10. Export GLB. 11. gltf-transform meshopt (+ KTX2 later). 12. Loader: SkeletonUtils + MeshoptDecoder (+ KTX2Loader). 13. Weapons attach by `grip` → `handslot.l/r`. 14. Gate: turntable, silhouette, grayscale, in-match capture, perf probe. 15. Register in the catalogue; never hand-edit a GLB, fix the script.

## Risks

1. Skinning quality without an artist (artefacts only show in motion): strict KayKit proportions, per-clip motion captures, rigid accessories.
2. "Generic AI asset" ceiling: the quality gate blocks merges; Adem picks A/B/C on real renders.
3. Toolchain fragility (Blender API churn, MCP socket, KTX2 native tools): pin Blender, keep headless scripts canonical, KTX2 as a later step.
