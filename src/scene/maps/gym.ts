// Gymnase de Millbrook (chapitre 1, fiche #13), v3 : le décor visible est gym.glb, exporté de Blender par
// tools/maps-blender/gym3_export.py (rejouable : une relance met le .glb ET src/scene/maps/gymColliders.ts à jour).
// Repère du jeu : x est, y haut, z SUD (les gradins sont au nord, z < 0 ; la scène au sud) ; y = 0 sur le parquet.
// Le sol, les murs, le ring (tablier 16 x 16 m à 1,13 m), la scène (1,2 m) et les marches des gradins sont ICI, en données
// (gymColliders.ts, généré) : la physique se construit en synchrone et le .glb arrive après. Les accessoires phys_ / break_ / move_
// du .glb reçoivent leur corps dans glbArena.ts. Le décor fusionné est découpé autour de la ligne de visée (camera/cutaway.ts).
import type { MapDef, SpawnSpec } from './types';
import { gymTokens } from './tokens';
import { GYM_COLLIDERS, GYM_HALF_X, GYM_HALF_Z, GYM_RING_Y, GYM_STAGE_Y } from './gymColliders';

const sp = (x: number, y: number, z: number, yawDeg: number): SpawnSpec => ({ pos: [x, y, z], yawDeg });

export function buildGymDef(): MapDef {
  return {
    id: 'gym',
    voidY: -6,
    // Diagonale du parquet 37,6 x 32 m : couvre toute la surface, même aux coins.
    arena: { center: [0, 0, 0], radius: 25 },
    respawn: [0, GYM_RING_Y + 3, 0],
    // La caméra reste dans la salle : murs, gradins (z > -10,3) et scène (z < 12,8) exclus, sous la rampe d'éclairage du ring (bas à 4,95 m : la caméra ne monte pas au-dessus de 4,8 m).
    cameraBounds: { min: [-GYM_HALF_X + 0.6, 0.6, -10.3], max: [GYM_HALF_X - 0.6, 4.8, 12.8] },
    // Duel : sur le ring, face à face (plan R-I : joueur (0 ; 1,13 ; -4)).
    spawns: [sp(0, GYM_RING_Y, -3.5, 0), sp(0, GYM_RING_Y, 3.5, 180)],
    // Bande (plan R-I) : Charger (-5 ; 10,5), Heavy (5 ; 10,5), Shooter sur la scène (0 ; 13,5), tous à plus de 12 m du joueur. Aucun tir avant 2,5 s.
    bandSpawns: [sp(-5, 0, 10.5, 180), sp(5, 0, 10.5, 180), sp(0, GYM_STAGE_Y, 13.5, 180)],
    glbArena: {
      url: '/assets/arenas/gym.glb',
      playBounds: { minX: -GYM_HALF_X, maxX: GYM_HALF_X, minZ: -GYM_HALF_Z, maxZ: GYM_HALF_Z },
      shadowRadius: 24,
      cutaway: true,
      shadowOnlyTagged: true,
      batchPieces: true,
    },
    crateSpots: [[-12, 0.3, -3], [12, 0.3, 3], [0, GYM_RING_Y + 0.3, 0]],
    tiles: [],
    ground: [],
    extraColliders: GYM_COLLIDERS,
    platforms: [],
    props: [],
    backdrop: [],
    periodicEvent: { kind: 'ring', everyTurns: 0, firstTurn: 0, leadTurns: 0, maxEvents: 0 },
  };
}

export { gymTokens };
