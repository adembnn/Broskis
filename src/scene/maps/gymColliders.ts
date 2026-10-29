// GENERE par tools/maps-blender/gym3_export.py : ne pas editer a la main (relancer l'export).
// Collisions statiques du gymnase de Millbrook (cotes du plan R-I, verifiees contre la scene Blender a chaque export). Repere du jeu, y = 0 sur le parquet.
import type { StaticCollider } from './types';

export const GYM_HALF_X = 18.8;
export const GYM_HALF_Z = 16;
export const GYM_CEILING_Y = 9;
export const GYM_RING_Y = 1.13;
export const GYM_STAGE_Y = 1.2;

export const GYM_COLLIDERS: StaticCollider[] = [
  { id: 'sol', pos: [0, -0.25, 0], collider: { type: 'box', hx: 19.4, hy: 0.25, hz: 16.6 } },
  { id: 'mur-nord', pos: [0, 6.75, -16.3], collider: { type: 'box', hx: 19.4, hy: 7.25, hz: 0.3 } },
  { id: 'mur-sud', pos: [0, 6.75, 16.3], collider: { type: 'box', hx: 19.4, hy: 7.25, hz: 0.3 } },
  { id: 'mur-ouest', pos: [-19.1, 6.75, 0], collider: { type: 'box', hx: 0.3, hy: 7.25, hz: 16.6 } },
  { id: 'mur-est', pos: [19.1, 6.75, 0], collider: { type: 'box', hx: 0.3, hy: 7.25, hz: 16.6 } },
  { id: 'plafond', pos: [0, 9.375, 0], collider: { type: 'box', hx: 19.4, hy: 0.625, hz: 16.6 } },
  { id: 'ring', pos: [0, 0.565, 0], collider: { type: 'box', hx: 8, hy: 0.565, hz: 8 } },
  { id: 'ring-palier--1-1', pos: [-8.35, 0.565, -6.2], collider: { type: 'box', hx: 0.35, hy: 0.565, hz: 0.7 } },
  { id: 'ring-marche--1-1', pos: [-9.05, 0.28, -6.2], collider: { type: 'box', hx: 0.35, hy: 0.28, hz: 0.7 } },
  { id: 'poteau--1-1', pos: [-7.7, 1.98, -7.7], collider: { type: 'cylinder', radius: 0.2, halfHeight: 0.85 } },
  { id: 'ring-palier--11', pos: [-8.35, 0.565, 6.2], collider: { type: 'box', hx: 0.35, hy: 0.565, hz: 0.7 } },
  { id: 'ring-marche--11', pos: [-9.05, 0.28, 6.2], collider: { type: 'box', hx: 0.35, hy: 0.28, hz: 0.7 } },
  { id: 'poteau--11', pos: [-7.7, 1.98, 7.7], collider: { type: 'cylinder', radius: 0.2, halfHeight: 0.85 } },
  { id: 'ring-palier-1-1', pos: [8.35, 0.565, -6.2], collider: { type: 'box', hx: 0.35, hy: 0.565, hz: 0.7 } },
  { id: 'ring-marche-1-1', pos: [9.05, 0.28, -6.2], collider: { type: 'box', hx: 0.35, hy: 0.28, hz: 0.7 } },
  { id: 'poteau-1-1', pos: [7.7, 1.98, -7.7], collider: { type: 'cylinder', radius: 0.2, halfHeight: 0.85 } },
  { id: 'ring-palier-11', pos: [8.35, 0.565, 6.2], collider: { type: 'box', hx: 0.35, hy: 0.565, hz: 0.7 } },
  { id: 'ring-marche-11', pos: [9.05, 0.28, 6.2], collider: { type: 'box', hx: 0.35, hy: 0.28, hz: 0.7 } },
  { id: 'poteau-11', pos: [7.7, 1.98, 7.7], collider: { type: 'cylinder', radius: 0.2, halfHeight: 0.85 } },
  { id: 'scene', pos: [0, 0.6, 14.45], collider: { type: 'box', hx: 10, hy: 0.6, hz: 1.45 } },
  { id: 'scene-marche--1-0.4', pos: [-11, 0.2, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.2, hz: 1.1 } },
  { id: 'scene-marche--1-0.8', pos: [-10.6, 0.4, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.4, hz: 1.1 } },
  { id: 'scene-marche--1-1.2', pos: [-10.2, 0.6, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.6, hz: 1.1 } },
  { id: 'scene-marche-1-0.4', pos: [11, 0.2, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.2, hz: 1.1 } },
  { id: 'scene-marche-1-0.8', pos: [10.6, 0.4, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.4, hz: 1.1 } },
  { id: 'scene-marche-1-1.2', pos: [10.2, 0.6, 14.1], collider: { type: 'box', hx: 0.2, hy: 0.6, hz: 1.1 } },
  { id: 'gradin-0', pos: [0, 0.225, -11.05], collider: { type: 'box', hx: 16, hy: 0.225, hz: 0.45 } },
  { id: 'gradin-1', pos: [0, 0.45, -11.95], collider: { type: 'box', hx: 16, hy: 0.45, hz: 0.45 } },
  { id: 'gradin-2', pos: [0, 0.675, -12.85], collider: { type: 'box', hx: 16, hy: 0.675, hz: 0.45 } },
  { id: 'gradin-3', pos: [0, 0.9, -13.75], collider: { type: 'box', hx: 16, hy: 0.9, hz: 0.45 } },
  { id: 'gradin-4', pos: [0, 1.125, -14.65], collider: { type: 'box', hx: 16, hy: 1.125, hz: 0.45 } },
];
