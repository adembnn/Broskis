// La piscine municipale vidée (chapitre 2, fiche #13). Les COTES viennent de reports/arenes-v1/recherche/R-H-plan-piscine.md
// (repère du jeu : x est = côté grand bain, z nord = côté gradins, y = 0 sur la plage). Le décor visible est le .glb exporté de Blender
// (tools/maps-blender/pool_export.py) ; le SOL et les limites jouables sont ici, en données, pour exister dès le premier tour
// (la physique se construit en synchrone, le .glb arrive après). Pas de vide : la limite jouable est le grillage, jamais un trou.
import type { MapDef, SpawnSpec, StaticCollider } from './types';
import { maps } from '../../art/tokens.js';

// ---- Fond 360 (lot 4, décision d'Adem 2026-10-28) ------------------------------------------------------------------
// Plus aucun décor lointain en objets 3D : ciel, lune, skyline, maisons, tours, collines, arbres et grande roue sont dans
// un panorama peint sur le cylindre de ./sky.ts (3 appels de dessin). sky.ts lit `maps.<id>.panorama` dans les tokens ; ce lot
// n'a pas le droit de toucher src/art/tokens.js, donc la ligne est posée ici, AVANT le premier loadMap (effet de bord du module).
// À DÉPLACER telle quelle dans `maps.pool` de src/art/tokens.js à l'intégration (puis supprimer ce bloc).
// Image PROVISOIRE (rendu Blender du décor retiré, proto/ar-fond360, `rotation` à régler) ; l'image finale, générée par Adem avec
// ChatGPT puis passée dans tools/maps-blender/fond360_post.py (proto/ar-fond360), prend le même chemin avec ses propres réglages.
const poolTokens = (maps as unknown as Record<string, Record<string, unknown>>).pool;
if (poolTokens && !poolTokens.panorama) {
  poolTokens.panorama = { image: '/assets/sky/piscine.webp', rotation: 0, intensite: 1.0, chroma: 1.0, brume: 0, repetitions: 1, horizon: 0.7576, haut: '#17317C', bas: '#525B65' };
}

// ---- Cotes (m) -------------------------------------------------------------------------------------------------
const BEACH_X = 17.5;            // plage : x -17,5 à 17,5
const BEACH_Z = 11;              //         z -11 à 11 (grillage de 2 m)
const BASIN_X0 = -12.5;          // bassin 25 x 15 m
const BASIN_X1 = 12.5;
const BASIN_Z = 7.5;
const SMALL_Y = -0.6;            // petit bain : x -12,5 à -5
const SLOPE_X0 = -5;             // pente : x -5 à 3, de -0,6 à -1,2 (4,3°)
const SLOPE_X1 = 3;
const DEEP_Y = -1.2;             // grand bain : x 3 à 12,5
const BOTTOM = -1.7;             // dessous des dalles de sol (épaisseur : aucune fuite sous le bord du bassin)
const OUT = 0.8;                 // les dalles et les murs invisibles dépassent le grillage de cette marge

const box = (id: string, x0: number, x1: number, z0: number, z1: number, top: number, bottom = BOTTOM): StaticCollider => ({
  id,
  pos: [(x0 + x1) / 2, (top + bottom) / 2, (z0 + z1) / 2],
  collider: { type: 'box', hx: (x1 - x0) / 2, hy: (top - bottom) / 2, hz: (z1 - z0) / 2 },
});

function colliders(): StaticCollider[] {
  const bx = BEACH_X + OUT, bz = BEACH_Z + OUT;
  return [
    // plage : 4 rectangles autour du bassin (leurs tranches sont les murs du bassin)
    box('plage-sud', -bx, bx, -bz, -BASIN_Z, 0),
    box('plage-nord', -bx, bx, BASIN_Z, bz, 0),
    box('plage-ouest', -bx, BASIN_X0, -BASIN_Z, BASIN_Z, 0),
    box('plage-est', BASIN_X1, bx, -BASIN_Z, BASIN_Z, 0),
    // fonds du bassin
    box('petit-bain', BASIN_X0, SLOPE_X0, -BASIN_Z, BASIN_Z, SMALL_Y),
    box('grand-bain', SLOPE_X1, BASIN_X1, -BASIN_Z, BASIN_Z, DEEP_Y),
    {
      id: 'pente', pos: [0, 0, 0],
      collider: { type: 'hull', points: [
        [SLOPE_X0, SMALL_Y, -BASIN_Z], [SLOPE_X1, DEEP_Y, -BASIN_Z], [SLOPE_X0, SMALL_Y, BASIN_Z], [SLOPE_X1, DEEP_Y, BASIN_Z],
        [SLOPE_X0, BOTTOM, -BASIN_Z], [SLOPE_X1, BOTTOM, -BASIN_Z], [SLOPE_X0, BOTTOM, BASIN_Z], [SLOPE_X1, BOTTOM, BASIN_Z],
      ] },
    },
    // marches (6 m de large, contre le mur ouest) : 2 marches de 0,2 m
    box('marche-1', BASIN_X0, BASIN_X0 + 0.55, -3, 3, -0.2, SMALL_Y),
    box('marche-2', BASIN_X0 + 0.55, BASIN_X0 + 1.1, -3, 3, -0.4, SMALL_Y),
    // limite jouable : le grillage (murs invisibles de 6 m, hors de portée d'un double saut de 2,6 m)
    box('grillage-sud', -bx, bx, -BEACH_Z - 0.6, -BEACH_Z, 6, -0.2),
    box('grillage-nord', -bx, bx, BEACH_Z, BEACH_Z + 0.6, 6, -0.2),
    box('grillage-ouest', -BEACH_X - 0.6, -BEACH_X, -bz, bz, 6, -0.2),
    box('grillage-est', BEACH_X, BEACH_X + 0.6, -bz, bz, 6, -0.2),
  ];
}

const sp = (x: number, y: number, z: number, yawDeg: number): SpawnSpec => ({ pos: [x, y, z], yawDeg });

/** Développement : `?decor=3d` charge l'ancienne piscine AVEC son décor lointain en 3D (pool-decor3d.glb), pour comparer aux fonds 360. Sans effet en production. */
function decor3d(): boolean {
  return import.meta.env.DEV && new URLSearchParams(location.search).get('decor') === '3d';
}

export function buildPoolDef(): MapDef {
  return {
    id: 'pool',
    voidY: -6,
    // Diagonale de la plage (35 x 22 m) : couvre tout le sol jouable, même aux coins.
    arena: { center: [0, 0, 0], radius: 21 },
    respawn: [-9, SMALL_Y, 0],
    // Plein air : pas de plafond, mais la caméra reste dans le grillage (jamais derrière le décor lointain).
    cameraBounds: { min: [-BEACH_X + 0.3, -0.6, -BEACH_Z + 0.3], max: [BEACH_X - 0.3, 8.5, BEACH_Z - 0.3] },
    // Duel (R-H) : joueur au petit bain face à l'est, adversaire (boss) au grand bain.
    spawns: [sp(-9, SMALL_Y, 0, 90), sp(9, DEEP_Y, 0, -90)],
    // Bande (R-H) : Charger (9; -1,2; -5), Heavy (11; -1,2; 3), Shooter (15; 0; 5) sur la plage est. Aucun tir avant 2,5 s.
    bandSpawns: [sp(9, DEEP_Y, -5, -90), sp(11, DEEP_Y, 3, -90), sp(15, 0, 5, -90)],
    glbArena: { url: decor3d() ? '/assets/arenas/pool-decor3d.glb' : '/assets/arenas/pool.glb', playBounds: { minX: -BEACH_X, maxX: BEACH_X, minZ: -BEACH_Z, maxZ: BEACH_Z }, shadowRadius: 24 },
    crateSpots: [[-3, -0.9, 3], [3, DEEP_Y, -4], [0, -0.9, -2]],
    tiles: [],
    ground: [],
    extraColliders: colliders(),
    platforms: [],
    props: [],
    backdrop: [], // fond lointain = panorama 360 (bloc ci-dessus), plus d'objets 3D
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}
