# Assets — Millbrook High School Gym (Blender model)

Everything is **procedural** (built by `gym.py` from Blender primitives). No external downloads were needed for this pass.

- KayKit fighter GLBs (`public/assets/characters/*.glb`) were considered for scale but are meshopt-compressed → not importable by Blender 5.0 headless. Replaced by procedural chibi stand-ins (~1.1 m) purely for scale in the renders.
- Colours: `src/art/tokens.js` palette (ink #2B1D14, kraft #C49A6C, paper #F3E3C3, red #E0452B, blue #2F7DE1, yellow #F7C325).
- Naming: `static_*` fixed, `phys_*` dynamic (mass + collider custom props), `break_*` destructible, `move_*` kinematic (bleacher rows).
