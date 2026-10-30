# Ticket #13 — Blender arena sources and exports

## Millbrook High Gym — Chapter 1

- Blender source: `tools/maps-blender/gym-mcp-copy-2026-10-27.blend` (working copy; original `gym.blend` kept intact).
- Game asset: `public/assets/arenas/gym.glb`.
- Style: stylized school sports hall, official wrestling night, ring centered on continuous basketball court. Added entrance drape and title, check-in, exit signs, match notices, broadcast console, speaker stacks, line markings, road cases, and pushable aisle barriers.
- `phys_*`, `break_*`, and `move_*` nodes retain `mass` and `collider` extras. Road cases and barriers are grouped into single physical pieces. Static geometry is merged before export.
- Colors stay within the confirmed ink/kraft/paper/red/blue/yellow palette; no school mascot or unique school color was invented.

## Basement fight room — Chapter 2

- Blender source: `tools/maps-blender/underground.blend`.
- Game asset: `public/assets/arenas/underground.glb`.
- 22 × 16 m room, 6 m walls, no ring. Includes exposed service pipes, work lights, service door and hand-painted notices, benches, chalked combat boundary, cable reels, drums, tires, movable chairs, and stackable/interactive crates.
- Six gameplay nodes keep their `mass` and `collider` extras; static geometry is grouped for export.

Everything in both scenes is built from Blender geometry; no external models or image textures are required. `finish_ticket13_scenes.py` regenerates the working scenes and `export_gym.py` / `export_underground.py` produce their GLBs.

## Checks

- `tsc --noEmit` passed.
- Vite production build passed and copied both arena GLBs into `dist/assets/arenas/`.
- GLB inspection confirmed 78 tagged Gym pieces and 6 tagged underground pieces, all with physics metadata.
- A play session in the game is still needed to validate combat flow, camera visibility, and round reset behavior.
