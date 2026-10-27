// Millbrook High School Gym (fiche #13) — source Blender de travail :
// tools/maps-blender/gym-mcp-copy-2026-10-27.blend (export via export_gym.py --source),
// un seul draw call statique (static_world, couleurs en COLOR_0).
// Les nœuds phys_/break_/move_ du GLB sont interactifs (physique côté moteur). Le ring fait 16 m de
// côté, dessus à ~1,13 m. Le parquet reste continu autour du ring : le show se joue dans toute la salle.
import type { MapDef } from './types';
import { gymTokens } from './tokens';

export function buildGymDef(): MapDef {
  return {
    id: 'gym',
    voidY: -6,
    // Diagonale du parquet 36 x 30 m : couvre toute la surface, même aux coins.
    arena: { center: [0, 0, 0], radius: 23.5 },
    respawn: [0, 4, 0],
    cameraBounds: { min: [-17.2, 0.6, -14], max: [17.2, 8.5, 12.2] },
    spawns: [
      { pos: [-4.5, 1.4, 0], yawDeg: 90 },
      { pos: [4.5, 1.4, 0], yawDeg: -90 },
    ],
    crateSpots: [[-5, 1.3, 4], [5, 1.3, -4], [0, 1.3, 5.5]],
    tiles: [],
    ground: [
      { id: 'arena', build: { kind: 'model', url: '/assets/arenas/gym.glb', graded: false }, pos: [0, 0, 0], collider: null },
    ],
    extraColliders: [
      // Parquet 36 x 30 m : collider aligné au mesh (top à y=0).
      { id: 'floor', pos: [0, -0.15, 0], collider: { type: 'box', hx: 18, hy: 0.15, hz: 15 } },
      // ring : dessus ~1,13 m
      { id: 'ring', pos: [0, 0.85, 0], collider: { type: 'box', hx: 8, hy: 0.28, hz: 8 } },
      // Murs visibles : centre à x=±18.25 / z=±15.25, épaisseur 0.5 m, hauteur 11 m.
      { id: 'wallN', pos: [0, 5.5, -15.25], collider: { type: 'box', hx: 18.3, hy: 5.5, hz: 0.25 } },
      { id: 'wallS', pos: [0, 5.5, 15.25], collider: { type: 'box', hx: 18.3, hy: 5.5, hz: 0.25 } },
      { id: 'wallE', pos: [18.25, 5.5, 0], collider: { type: 'box', hx: 0.25, hy: 5.5, hz: 15.3 } },
      { id: 'wallW', pos: [-18.25, 5.5, 0], collider: { type: 'box', hx: 0.25, hy: 5.5, hz: 15.3 } },
    ],
    platforms: [],
    props: [],
    backdrop: [],
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}

export { gymTokens };
