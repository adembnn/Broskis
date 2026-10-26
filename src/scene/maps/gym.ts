// Millbrook High School Gym (fiche #13, chapitre 1 « soirée officielle ») : un ring de catch bon marché
// monté sur palettes au milieu d'un gymnase loué. Autour du ring, les planches du parquet ont été
// arrachées : un vide sanitaire noir (zone de chute PROVISOIRE, en attendant la fiche #32) sépare le
// ring du reste du sol de gym. Gradins télescopiques contre le mur du fond, fans en carton imprimés
// par Nigel, table des juges, paniers à chaque bout, marqueur suspendu. Données pures : engine.ts
// interprète. Les éléments vivants (gradins-pont, panneau cassable) arrivent au lot suivant.
import type { Vec3 } from '../../core/types';
import type { BackdropSpec, GroundPiece, MapDef, PropSpec } from './types';
import { gymTokens } from './tokens';

const TK = gymTokens().palette;

// ---------------------------------------------------------------------------
// Réglages de la map (dimensions de l'aire de jeu ET de la zone de chute temporaire).
// Fiche #32 : retirer PIT et ressouder le sol au ring quand les K.O. se feront aux coups.
// ---------------------------------------------------------------------------
const TUNING = {
  ringHalf: 3.5,        // ring 7 x 7 m, dessus à RING_Y
  ringY: 0.9,           // ring sur palettes, ~1 m au-dessus du parquet
  pit: { inner: 3.5, outer: 5.5, visualY: -3.4 },  // vide sanitaire ~2 m (fiche #32 : à retirer)
  floorHalf: 13,        // parquet jouable jusqu'aux murs (aire ≈ archipel/cuisine)
  wallH: 7.5,
  wallDist: 13.6,
  bleacherZ: -10.2,     // gradins adossés au mur du fond (z négatif)
  postH: 1.25, postR: 0.09,
  voidY: -6,
};
const RING = TUNING.ringHalf, FY = TUNING.floorHalf, P = TUNING.pit;
const TOP = TUNING.ringY;

// ---------------------------------------------------------------------------
// Sol de gym (parquet verni) : 4 dalles autour du vide sanitaire + ring au milieu.
// ---------------------------------------------------------------------------
function slab(size: Vec3, color?: string): { kind: 'procedural'; shape: 'slab'; size: Vec3; color?: string } {
  return { kind: 'procedural', shape: 'slab', size, color };
}
function box(_: Vec3, hx: number, hy: number, hz: number, offY = 0): { type: 'box'; hx: number; hy: number; hz: number; offset?: Vec3 } {
  return { type: 'box', hx, hy, hz, offset: [0, offY, 0] };
}

function sol(): { ground: GroundPiece[]; extra: MapDef['extraColliders'] } {
  const o = P.outer, span = o + (FY - o) / 2, w = FY - o; // bandes de parquet du bord du trou au mur
  const ground: GroundPiece[] = [
    // 4 bandes de parquet autour du vide sanitaire (nord, sud, est, ouest)
    { id: 'floor_n', pos: [0, 0, -span], build: slab([FY * 2, 0.4, w], TK.sol), collider: box([0, 0, 0], FY, 0.2, w / 2, -0.2) },
    { id: 'floor_s', pos: [0, 0, span], build: slab([FY * 2, 0.4, w], TK.sol), collider: box([0, 0, 0], FY, 0.2, w / 2, -0.2) },
    { id: 'floor_e', pos: [span, 0, 0], build: slab([w, 0.4, o * 2], TK.sol), collider: box([0, 0, 0], w / 2, 0.2, o, -0.2) },
    { id: 'floor_w', pos: [-span, 0, 0], build: slab([w, 0.4, o * 2], TK.sol), collider: box([0, 0, 0], w / 2, 0.2, o, -0.2) },
    // Fond noir du vide sanitaire (visuel seul : on n'y atterrit pas, on tombe)
    { id: 'pit_void', pos: [0, P.visualY, 0], build: slab([o * 2 + 0.4, 0.2, o * 2 + 0.4], TK.fond), collider: null },
    // Paroi intérieure du trou (ombre d'encre des planches arrachées, visuelle)
    { id: 'pit_face', pos: [0, P.visualY / 2, 0], build: slab([P.inner * 2, -P.visualY, P.inner * 2], TK.fond), collider: null },
    // Ring : plateau de palettes + matelas, dessus à ringY
    { id: 'ring_deck', pos: [0, TOP, 0], build: slab([RING * 2, 0.5, RING * 2], TK.matiere), collider: box([0, 0, 0], RING, 0.25, RING, -0.25) },
    // Palettes sous le ring (visuel)
    { id: 'pallets', pos: [0, TOP - 0.5, 0], build: slab([RING * 2 - 0.6, TOP - 0.5, RING * 2 - 0.6], TK.accent), collider: null },
  ];
  // Lignes du terrain peintes sur le parquet (fines dalles, visuelles)
  const line = (x: number, z: number, sx: number, sz: number) => ground.push({ id: `line${ground.length}`, pos: [x, 0.005, z], build: slab([sx, 0.02, sz], TK.vinyle), collider: null });
  line(0, -8.5, FY * 2 - 2, 0.15); line(0, 8.5, FY * 2 - 2, 0.15);
  line(-8.5, 0, 0.15, 17); line(8.5, 0, 0.15, 17);
  return { ground, extra: [] };
}

// ---------------------------------------------------------------------------
// Ring : 4 poteaux de coin (2 rouges / 2 bleus, colliders) + cordes visuelles.
// ---------------------------------------------------------------------------
function ringProps(): PropSpec[] {
  const out: PropSpec[] = [];
  const colors = [TK.joueur, TK.adversaire, TK.adversaire, TK.joueur];
  [[-RING, -RING], [RING, -RING], [RING, RING], [-RING, RING]].forEach(([x, z], i) => {
    out.push({
      id: `post_${i}`, kind: 'decor', pos: [x, TOP, z],
      build: { kind: 'procedural', shape: 'slab', size: [0.18, TUNING.postH * 2, 0.18], color: colors[i] },
      collider: { type: 'cylinder', radius: TUNING.postR, halfHeight: TUNING.postH, offset: [0, TUNING.postH, 0] },
    });
  });
  return out;
}

// Cordes (visuelles, sans collider : les éjectés passent par-dessus)
function ropes(): GroundPiece[] {
  const g: GroundPiece[] = [];
  for (const [y, sag] of [[TOP + 0.55, 0], [TOP + 0.95, 0], [TOP + 1.35, 0]] as const) {
    for (const [axis, off] of [['x', -RING], ['x', RING], ['z', -RING], ['z', RING]] as const) {
      g.push({
        id: `rope_${axis}_${off}_${y}`, pos: axis === 'x' ? [0, y - sag, off] : [off, y - sag, 0],
        yaw: axis === 'x' ? 0 : Math.PI / 2,
        build: { kind: 'procedural', shape: 'slab', size: [RING * 2, 0.05, 0.05], color: TK.joueur },
        collider: null,
      });
    }
  }
  return g;
}

// ---------------------------------------------------------------------------
// Murs du gymnase (le mur côté caméra, z+, reste bas : il ne masque jamais le combat) +
// gradins télescopiques au fond, fans en carton, paniers, table des juges, marqueur.
// ---------------------------------------------------------------------------
function murs(): GroundPiece[] {
  const W = TUNING.wallDist, H = TUNING.wallH;
  return [
    { id: 'wall_n', pos: [0, H / 2, -W], build: slab([FY * 2 + 2, H, 0.5], TK.fond), collider: box([0, 0, 0], FY + 1, H / 2, 0.25, 0) },
    { id: 'wall_e', pos: [W, H / 2, 0], yaw: Math.PI / 2, build: slab([FY * 2 + 2, H, 0.5], TK.fond), collider: box([0, 0, 0], 0.25, H / 2, FY + 1, 0) },
    { id: 'wall_w', pos: [-W, H / 2, 0], yaw: Math.PI / 2, build: slab([FY * 2 + 2, H, 0.5], TK.fond), collider: box([0, 0, 0], 0.25, H / 2, FY + 1, 0) },
    { id: 'wall_s', pos: [0, 0.7, W], build: slab([FY * 2 + 2, 1.4, 0.5], TK.fond), collider: box([0, 0, 0], FY + 1, 0.7, 0.25, 0) },
    // Marqueur suspendu au-dessus du centre du mur du fond (chiffres seuls, pas de marque)
    { id: 'scoreboard', pos: [0, H - 0.8, -W + 0.4], build: slab([3.4, 1.5, 0.35], TK.fond), collider: null },
    // Gradins télescopiques fermés à moitié, adossés au mur du fond (statiques pour l'instant)
    { id: 'bleacher_1', pos: [0, 0.7, TUNING.bleacherZ - 1.4], build: slab([16, 0.35, 2.2], TK.accent), collider: box([0, 0, 0], 8, 0.18, 1.1, -0.17) },
    { id: 'bleacher_2', pos: [0, 1.5, TUNING.bleacherZ - 2.6], build: slab([16, 0.35, 2.2], TK.accent), collider: box([0, 0, 0], 8, 0.18, 1.1, -0.17) },
    { id: 'bleacher_3', pos: [0, 2.3, TUNING.bleacherZ - 3.8], build: slab([16, 0.35, 2.2], TK.accent), collider: box([0, 0, 0], 8, 0.18, 1.1, -0.17) },
  ];
}

// Fans en carton imprimés par Nigel : découpes plates (encre + kraft), posées sur les gradins.
function fans(): BackdropSpec[] {
  const spots: [number, number, number][] = [];
  const rows = [[TUNING.bleacherZ - 1.4, 0.9], [TUNING.bleacherZ - 2.6, 1.7], [TUNING.bleacherZ - 3.8, 2.5]] as const;
  let s = 17;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (const [z, y] of rows) for (let i = 0; i < 5; i++) {
    if (rnd() < 0.35) continue; // gradins clairsemés : la tournée est fauchée
    spots.push([-7 + rnd() * 14, y, z]);
  }
  return [{
    build: { kind: 'procedural', shape: 'slab', size: [0.55, 0.9, 0.08], color: TK.accent },
    items: spots.map(([x, y, z], i) => ({ pos: [x, y, z] as Vec3, yaw: (i % 5 - 2) * 0.12, scale: [0.8, 1, 1] })),
  }];
}

// Paniers de basket à chaque bout (x ±), fixés haut sur les murs est/ouest.
function paniers(): GroundPiece[] {
  const out: GroundPiece[] = [];
  for (const sx of [1, -1] as const) {
    const x = sx * (TUNING.wallDist - 1.1);
    out.push(
      { id: `backboard_${sx}`, pos: [x, 3.6, 0], yaw: sx * Math.PI / 2, build: slab([1.6, 1.05, 0.1], TK.vinyle), collider: box([0, 0, 0], 0.05, 0.5, 0.8, 0) },
      { id: `rim_${sx}`, pos: [x - sx * 0.45, 3.05, 0], build: { kind: 'procedural', shape: 'slab', size: [0.55, 0.06, 0.55], color: TK.joueur }, collider: null },
    );
  }
  return out;
}

// Table des juges + chaises pliantes près du tablier (côté caméra, décor et knockables)
function mobilier(): PropSpec[] {
  const tableZ = 7.2;
  const chaise = (id: string, x: number, z: number, yaw: number, knockable: boolean): PropSpec => ({
    id, kind: knockable ? 'knockable' : 'decor', pos: [x, 0, z], yaw,
    build: { kind: 'procedural', shape: 'slab', size: [0.5, 0.9, 0.45], color: TK.matiere },
    collider: { type: 'box', hx: 0.25, hy: 0.45, hz: 0.22, offset: [0, 0.45, 0] },
    triggerRadius: 1.2, impulse: 5,
  });
  return [
    {
      id: 'judges_table', kind: 'decor', pos: [0.8, 0, tableZ], yaw: 0.05,
      build: { kind: 'procedural', shape: 'slab', size: [2.4, 0.75, 0.8], color: TK.accent },
      collider: { type: 'box', hx: 1.2, hy: 0.38, hz: 0.4, offset: [0, 0.38, 0] },
    },
    chaise('chair_1', -0.4, tableZ + 0.7, Math.PI, false),
    chaise('chair_2', 2.0, tableZ + 0.7, Math.PI, false),
    chaise('chair_f1', -4.8, 2.5, 0.8, true),
    chaise('chair_f2', 5.2, -1.8, -0.6, true),
    chaise('chair_f3', -5.0, -3.2, 2.2, true),
  ];
}

export function buildGymDef(): MapDef {
  const { ground } = sol();
  return {
    id: 'gym',
    voidY: TUNING.voidY,
    arena: { center: [0, TOP, 0], radius: FY },
    respawn: [0, TOP + 0.05, 0],
    spawns: [
      { pos: [-2.4, TOP + 0.05, 0], yawDeg: -90 },
      { pos: [2.4, TOP + 0.05, 0], yawDeg: 90 },
    ],
    crateSpots: [[0, TOP + 0.4, 0.5], [-8, 0.4, 6], [8, 0.4, -6]],
    tiles: [],
    ground: [...ground, ...murs(), ...ropes(), ...paniers()],
    extraColliders: [],
    platforms: [],
    props: [...ringProps(), ...mobilier()],
    backdrop: [...fans()],
    periodicEvent: { kind: 'ring', everyTurns: 9999, firstTurn: 9999, leadTurns: 1, maxEvents: 0 },
  };
}
