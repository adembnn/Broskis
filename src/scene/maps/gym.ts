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
      // --- Décor fixe solide (lot collisions, #13). Cotes lues dans le .blend : y monde = z Blender, z monde = -y Blender.
      // Gradins : 5 marches pleines, x ±13. La marche 0 (z -11,4 -> -10,6, dessus 0,45) est le gradin mobile
      // move_bleach_row0_c00..c12 du glb (13 tronçons, un corps chacun) ; les marches 1 à 4 sont fixes.
      { id: 'bleach1', pos: [0, 0.45, -11.8], collider: { type: 'box', hx: 13, hy: 0.45, hz: 0.4 } },
      { id: 'bleach2', pos: [0, 0.675, -12.6], collider: { type: 'box', hx: 13, hy: 0.675, hz: 0.4 } },
      { id: 'bleach3', pos: [0, 0.9, -13.4], collider: { type: 'box', hx: 13, hy: 0.9, hz: 0.4 } },
      { id: 'bleach4', pos: [0, 1.125, -14.2], collider: { type: 'box', hx: 13, hy: 1.125, hz: 0.4 } },
      // Scène (x ±7,03, z 12,37 -> 15,03) : dessus à 1,13 comme le ring (la lèvre du devant monte à 1,23, non marchable).
      { id: 'stage', pos: [0, 0.565, 13.7], collider: { type: 'box', hx: 7.03, hy: 0.565, hz: 1.33 } },
      // Poteaux d'angle du ring : rayon 0,18, de 1,13 (dessus du ring) à 2,73. Les cordes restent sans collision.
      { id: 'ringPostNW', pos: [-7.85, 1.93, -7.85], collider: { type: 'cylinder', radius: 0.18, halfHeight: 0.8 } },
      { id: 'ringPostNE', pos: [7.85, 1.93, -7.85], collider: { type: 'cylinder', radius: 0.18, halfHeight: 0.8 } },
      { id: 'ringPostSW', pos: [-7.85, 1.93, 7.85], collider: { type: 'cylinder', radius: 0.18, halfHeight: 0.8 } },
      { id: 'ringPostSE', pos: [7.85, 1.93, 7.85], collider: { type: 'cylinder', radius: 0.18, halfHeight: 0.8 } },
      // Enceintes (1,2 x 3,6 x 0,8), console de régie (1,4 x 1,1 x 0,85), matelas muraux (0,43 m, y 0 -> 2,2).
      { id: 'speakerW', pos: [-11, 1.8, 8.2], collider: { type: 'box', hx: 0.6, hy: 1.8, hz: 0.4 } },
      { id: 'speakerE', pos: [11, 1.8, 8.2], collider: { type: 'box', hx: 0.6, hy: 1.8, hz: 0.4 } },
      { id: 'broadcastCase', pos: [-5.2, 0.55, 9.55], collider: { type: 'box', hx: 0.7, hy: 0.55, hz: 0.425 } },
      { id: 'wallPadW', pos: [-17.79, 1.1, 0], collider: { type: 'box', hx: 0.21, hy: 1.1, hz: 3.52 } },
      { id: 'wallPadE', pos: [17.79, 1.1, 0], collider: { type: 'box', hx: 0.21, hy: 1.1, hz: 3.52 } },
      // Fans en carton, cordes, rails, lampes : volontairement sans collision (ils ne bloquent ni les pas ni les tirs).
    ],
    platforms: [],
    props: [],
    backdrop: [],
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}

export { gymTokens };
