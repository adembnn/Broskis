# R14 · Will 3D assets make BROSKIS lag? Per-asset budget for the Galaxy A55

Date: 2026-10-26 · Decision it unblocks: the per-asset budget in the v1 3D pipeline spec (#24).

## What limits a three.js game on a mid-range Android GPU (ranked)

1. Fill rate / resolution: the A55 screen is 2.53 Mpx per full-screen pass; rendering near devicePixelRatio 2.8 is the real killer. Already capped by the quality tiers (`src/core/quality.ts`). https://developer.mozilla.org/en-US/docs/Web/API/WebGL_API/WebGL_best_practices
2. Draw calls: ARM advises < 500 per frame on GLES; our budget is 300 p95. https://armkeil.blob.core.windows.net/developer/Arm%20Developer%20Community/PDF/Arm%20Mali%20GPU%20Best%20Practices.pdf
3. Shader compiles mid-fight (~50 ms hitch each): our "0 links after 2 s" gate covers it; warm up with `compileAsync`. https://github.com/mrdoob/three.js/pull/19752
4. Texture memory: a 512 WebP decodes to 1 MiB on the GPU; KTX2 ETC1S stays ~175 KB. https://github.com/KhronosGroup/3D-Formats-Guidelines/blob/main/KTXArtistGuide.md
5. Triangles: the weakest constraint at our scale (low-end ballpark ~2M per frame).
6. JS/GC: already tracked by the perf tool.

## Estimated full 3D fight vs budget (arithmetic, not a measurement)

| Load | Estimate | Budget (`tools/perf/telephone.mjs`) |
|---|---|---|
| Triangles | ~250-340k (4 fighters × 10k, 8 weapons × 5k, arena ≤ 60k, outlines) | 450k p95 |
| Draw calls | ~100-180 (worst ~250) | 300 p95 |
| Pixels | ≤ 4.5 Mpx | 7.6 Mpx |
| Shader links in combat | 0 if every material is pre-compiled | 0 |

## Measured (simulated Galaxy A55, 2026-10-26, 2 runs per branch)

| Build | fps mean | 1% low | worst frame | draw calls p95 | tris p95 | 1st fight |
|---|---|---|---|---|---|---|
| main (sticker weapons) | 141-143 | 53-76 | 83-153 ms | 96-126 | 33-70k | 5.6-5.8 s |
| trial with the 3 glb weapons | 142-143 | 56-75 | 97-104 ms | 96-132 | 34-72k | 5.5-5.8 s |

Caveats: the tool starts its match with a default loadout, so the 3 glbs were loaded and compiled but not held in that fight; inferred in-fight cost of the 3 glbs ≈ +12 draw calls, +5-8k tris. This PC is not faster than the A55, so no CPU throttle was applied. Raw outputs: `reports/perf/3d-weapons/`.

## Per-asset budget (A55, ~2× margin)

| Asset | Tris | Materials | Texture | Draw calls |
|---|---|---|---|---|
| Weapon | ≤ 6k | 1 toon + shared outline | 512 KTX2 ETC1S | 2 |
| Hero / character | ≤ 15k skinned | ≤ 2 | 1024 KTX2 | ≤ 6 |
| Boss | ≤ 25k | ≤ 3 | 1024-2048 KTX2 | ≤ 8 |
| Set piece | ≤ 8k | shared atlas | shared 1024 atlas | merged ≤ 3 per zone |
| Whole arena | ≤ 80k | ≤ 8 | ≤ 2 × 2048 atlas | ≤ 60 |
| Whole fight | ≤ 350k | ≤ 15 programs | ≤ 15 MB VRAM | ≤ 250 |

Download for v1 (30 weapons, 1-2 heroes, 2 arenas): ~10-15 MB, bundled in the APK; lazy-load per chapter.

## Verdict

No lag from the number of objects: a full 3D fight sits inside the 450k / 300 budget with margin. The three things that can cause lag: rendering at full pixel ratio (already capped), a shader compiling mid-fight (gate exists, needs warm-up for every new material), and 30 uncompressed textures resident (fix: KTX2 + per-chapter loading). Inverted-hull outlines stay the cheap option on this GPU (https://blog.mozvr.com/cartoon-outline-effect/).
