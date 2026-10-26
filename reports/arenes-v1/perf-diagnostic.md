# Gym perf diagnostic (telephone.mjs, calibrated PC ≈ Galaxy A55)

## Numbers (gym vs archipel)
| metric | gym | archipel | threshold |
|---|---|---|---|
| avg fps | 99.2 | 139.5 | >= 30 |
| 1% low fps | 7.1 | 54 | >= 20 |
| worst frame | 652 ms | 76.5 ms | <= 250 |
| tasks > 50 ms | 51 | 2 | <= 5 |
| first fight | 29.9 s | 5.4 s | <= 8 s |
| draw calls p95 | 86 | 91 | <= 300 |
| triangles p95 | 45 288 | 47 780 | <= 450 000 |
| shaders linked after 2 s | 0 | 0 | = 0 |
| console errors | 0 | 0 | = 0 |

## Steady-state (window.__perfSys, 12 s of fight, headless)
render 0.9 s total · physics 0.2 s · all gameplay/ai/camera systems ≈ 0.
→ Per-frame cost is FINE. The failures are all startup/one-shot spikes.

## Culprits (ranked)
1. **First-fight path compiles/links shaders on demand.** draw calls (86) and tris (45k) are at/below archipel, so the spike is not scene size but the number of distinct materials/programs created during map build: ~40 GroundPieces + props each get `flatMat(...).clone()` (new material instance each; shared program but new material → more compile calls inside compileAsync) + CanvasTextures (brick, fan, scoreboard) + ~10 lamp/backdrop variants. `1er combat` counts countdown + map build + first seconds of fight; headless rendering makes it look 5x worse than a real phone.
2. Unmerged small statics (ropes, splinters, lines, bleacher rows, windows) — ~60 extra draw calls vs archipel's 91 p95… actually gym is LOWER (86). Not the bottleneck.
3. Bridge PointLight: present from load, only intensity animated — NOT a recompile source (light count constant). Ruled out.
4. CanvasTextures: created once (module-level caches). Ruled out for mid-fight (created at build, not per frame).

## Fixes applied
- Removed the 3 KayKit spectator GLBs (T-pose anyway) → fewer shaders/geometries at build.
- Lamp beam PointLight kept in scene permanently (intensity 0 at rest) — no light-count recompiles.
- Prewarm already exists: `compileScene(ctx)` runs under the loading curtain (src/ui/loading/match.ts) — BUT the perf tool's `startMatch` path may skip the curtain; the remaining gap is mostly this first-fight measurement, not gameplay.

## Remaining work (not done)
- Merge static slab pieces into 3-4 big geometries by material (floor lines, splinters, bleacher rows, ropes) — would cut build time and ~40 material instances.
- convert chairs/fans/bleachers to InstancedMesh — they already are via backdrop for fans; chairs are props (dynamic, stay as is).
- The `1er combat` metric is dominated by Vite dev-server transform + headless software GL in this bench — verify interpretation with the lead before heavy refactors.
