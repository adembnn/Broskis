// Millbrook High School Gym (fiche #13) — modélisée dans Blender (tools/maps-blender/gym.blend,
// export : export_gym.py), un seul draw call statique (static_world, couleurs en COLOR_0).
// Le moteur charge gym.glb, applique les box-colliders des nœuds phys_/break_/move_ (milestone A :
// fixes ; dynamique en milestone B). Le ring fait 16 m de côté, dessus à ~1,13 m ; pas de vide
// sanitaire : tomber du ring atterrit sur le parquet (fiche #32 décidera des K.O.).
import type { MapDef } from './types';
import { gymTokens } from './tokens';

export function buildGymDef(): MapDef {
  return {
    id: 'gym',
    voidY: -6,
    arena: { center: [0, 0, 0], radius: 14 },
    respawn: [0, 4, 0],
    spawns: [
      { pos: [-3, 1.4, 0], yawDeg: 90 },
      { pos: [3, 1.4, 0], yawDeg: -90 },
    ],
    crateSpots: [[-5, 1.3, 4], [5, 1.3, -4], [0, 1.3, 5.5]],
    tiles: [],
    ground: [
      { id: 'arena', build: { kind: 'model', url: '/assets/arenas/gym.glb', graded: false }, pos: [0, 0, 0], collider: null },
    ],
    extraColliders: [
      // parquet : dalle pleine de la salle
      { id: 'floor', pos: [0, -0.15, 0], collider: { type: 'box', hx: 33, hy: 0.15, hz: 16 } },
      // ring : dessus ~1,13 m
      { id: 'ring', pos: [0, 0.85, 0], collider: { type: 'box', hx: 8, hy: 0.28, hz: 8 } },
      // murs de la salle (épais, invisibles côté joueur)
      { id: 'wallN', pos: [0, 5, -16.2], collider: { type: 'box', hx: 33, hy: 6, hz: 0.4 } },
      { id: 'wallS', pos: [0, 5, 16.2], collider: { type: 'box', hx: 33, hy: 6, hz: 0.4 } },
      { id: 'wallE', pos: [33, 5, 0], collider: { type: 'box', hx: 0.4, hy: 6, hz: 16.5 } },
      { id: 'wallW', pos: [-33, 5, 0], collider: { type: 'box', hx: 0.4, hy: 6, hz: 16.5 } },
    ],
    platforms: [],
    props: [],
    backdrop: [],
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}

export { gymTokens };
