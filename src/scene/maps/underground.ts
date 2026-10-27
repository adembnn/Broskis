// Salle de combat clandestine du chapitre 2 : sous-sol étroit, bricolé par l'équipe de Nigel.
// Pas de ring : tout le parquet est praticable, avec des chaises pliantes qui peuvent être renversées.
import type { MapDef } from './types';

const ROOM_X = 22;
const ROOM_Z = 16;
const WALL_H = 6;
const WALL_T = 0.5;

export function buildUndergroundDef(): MapDef {
  return {
    id: 'underground',
    voidY: -6,
    // La diagonale du sol fermé détermine cadrage et limites d'éjection.
    arena: { center: [0, 0, 0], radius: Math.hypot(ROOM_X / 2, ROOM_Z / 2) },
    respawn: [0, 4, 0],
    spawns: [
      { pos: [-3.5, 0.1, 0], yawDeg: 90 },
      { pos: [3.5, 0.1, 0], yawDeg: -90 },
    ],
    crateSpots: [[0, 0.5, -4.5], [-6.5, 0.5, 4.8], [6.5, 0.5, 4.8]],
    tiles: [],
    ground: [
      // Scène Blender complète : murs, tribunes bricolées, portes, câbles, accessoires et lumière.
      { id: 'arena', build: { kind: 'model', url: '/assets/arenas/underground.glb', graded: false }, pos: [0, 0, 0], collider: null },
    ],
    extraColliders: [
      { id: 'floor', pos: [0, -0.175, 0], collider: { type: 'box', hx: ROOM_X / 2, hy: 0.175, hz: ROOM_Z / 2 } },
      { id: 'wallN', pos: [0, WALL_H / 2, ROOM_Z / 2 + WALL_T / 2], collider: { type: 'box', hx: ROOM_X / 2 + WALL_T / 2, hy: WALL_H / 2, hz: WALL_T / 2 } },
      { id: 'wallS', pos: [0, WALL_H / 2, -ROOM_Z / 2 - WALL_T / 2], collider: { type: 'box', hx: ROOM_X / 2 + WALL_T / 2, hy: WALL_H / 2, hz: WALL_T / 2 } },
      { id: 'wallE', pos: [ROOM_X / 2 + WALL_T / 2, WALL_H / 2, 0], collider: { type: 'box', hx: WALL_T / 2, hy: WALL_H / 2, hz: ROOM_Z / 2 } },
      { id: 'wallW', pos: [-ROOM_X / 2 - WALL_T / 2, WALL_H / 2, 0], collider: { type: 'box', hx: WALL_T / 2, hy: WALL_H / 2, hz: ROOM_Z / 2 } },
    ],
    platforms: [],
    props: [],
    backdrop: [],
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}
