// Millbrook High School Gym (fiche #13, chapitre 1 « soirée officielle ») : un ring de catch bon marché
// monté sur palettes au milieu d'un gymnase loué. Autour du ring, les planches du parquet ont été
// arrachées : un vide sanitaire noir (zone de chute PROVISOIRE, en attendant la fiche #32) sépare le
// ring du reste du sol de gym. Gradins télescopiques au fond (dans le champ de la caméra), fans en
// carton imprimés par Nigel, table des juges, paniers à chaque bout, marqueur suspendu.
// Éléments vivants : le gradin-pont (danger 'bridge', ~25 s) et le panneau de basket cassable.
// Données pures : engine.ts interprète.
import type { Vec3 } from '../../core/types';
import type { BackdropSpec, GroundPiece, MapDef, PropSpec } from './types';
import { gymTokens } from './tokens';

const TK = gymTokens().palette;

// ---------------------------------------------------------------------------
// Réglages de la map (dimensions de l'aire de jeu, zone de chute temporaire et éléments vivants).
// Fiche #32 : retirer PIT et ressouder le sol au ring quand les K.O. se feront aux coups.
// ---------------------------------------------------------------------------
const TUNING = {
  ringHalf: 3.5,        // ring 7 x 7 m, dessus à ringY
  ringY: 0.9,
  pit: { inner: 3.5, outer: 5.5, visualY: -3.4 },  // vide sanitaire ~2 m (fiche #32 : à retirer)
  floorHalf: 13,
  wallH: 7.5,
  wallDist: 13.6,
  bleacherZ: -10.2,
  bridge: { width: 8, depth: 7.6, y: 0.9, fromZ: -9.2, toZ: -4.0, extendS: 1.4, holdS: 8, retractS: 1.4 },
  postH: 1.15, postR: 0.1,
  voidY: -6,
};
const RING = TUNING.ringHalf, FY = TUNING.floorHalf, P = TUNING.pit, TOP = TUNING.ringY;

function slab(size: Vec3, color?: string) { return { kind: 'procedural' as const, shape: 'slab' as const, size, color }; }
function boxC(hx: number, hy: number, hz: number, offY = 0) { return { type: 'box' as const, hx, hy, hz, offset: [0, offY, 0] as Vec3 }; }

// ---------------------------------------------------------------------------
// Sol de gym (parquet verni) : 4 bandes autour du vide sanitaire + ring au milieu + bords arrachés.
// ---------------------------------------------------------------------------
function sol(): GroundPiece[] {
  const o = P.outer, span = o + (FY - o) / 2, w = FY - o;
  const ground: GroundPiece[] = [
    { id: 'floor_n', pos: [0, 0, -span], build: slab([FY * 2, 0.4, w], TK.sol), collider: boxC(FY, 0.2, w / 2, -0.2) },
    { id: 'floor_s', pos: [0, 0, span], build: slab([FY * 2, 0.4, w], TK.sol), collider: boxC(FY, 0.2, w / 2, -0.2) },
    { id: 'floor_e', pos: [span, 0, 0], build: slab([w, 0.4, o * 2], TK.sol), collider: boxC(w / 2, 0.2, o, -0.2) },
    { id: 'floor_w', pos: [-span, 0, 0], build: slab([w, 0.4, o * 2], TK.sol), collider: boxC(w / 2, 0.2, o, -0.2) },
    { id: 'pit_void', pos: [0, P.visualY, 0], build: slab([o * 2 + 0.4, 0.2, o * 2 + 0.4], TK.fond), collider: null },
    { id: 'pit_face', pos: [0, P.visualY / 2, 0], build: slab([P.inner * 2, -P.visualY, P.inner * 2], TK.fond), collider: null },
    // Ring : matelas en toile écrue, bande de bord plus sombre, tablier imprimé kraft, palettes
    { id: 'ring_deck', pos: [0, TOP, 0], build: slab([RING * 2, 0.5, RING * 2], TK.vinyle), collider: boxC(RING, 0.25, RING, -0.25) },
    { id: 'ring_edge', pos: [0, TOP + 0.012, 0], build: slab([RING * 2 - 0.25, 0.03, RING * 2 - 0.25], TK.sol), collider: null, castShadow: false },
    { id: 'ring_mat', pos: [0, TOP + 0.02, 0], build: slab([RING * 2 - 0.75, 0.03, RING * 2 - 0.75], TK.vinyle), collider: null, castShadow: false },
    { id: 'apron', pos: [0, TOP - 0.36, 0], build: slab([RING * 2 + 0.3, 0.55, RING * 2 + 0.3], TK.accent), collider: null },
    { id: 'pallets', pos: [0, TOP - 0.55, 0], build: slab([RING * 2 - 0.6, TOP - 0.55, RING * 2 - 0.6], TK.matiere), collider: null },
    // Marchepied à un coin (coin P1 : -x/+z)
    { id: 'steps_1', pos: [-RING - 0.55, 0.5, RING - 0.4], build: slab([0.9, 0.25, 0.9], TK.matiere), collider: null },
    { id: 'steps_2', pos: [-RING - 0.35, 0.25, RING + 0.25], build: slab([0.7, 0.25, 0.7], TK.matiere), collider: null },
  ];
  // Planches arrachées : bouts de planche en saillie irrégulière sur le bord du trou (visuel)
  let s = 31;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let i = 0; i < 28; i++) {
    const side = i % 4, a = -o + 0.4 + rnd() * (o * 2 - 0.8), len = 0.15 + rnd() * 0.45, wid = 0.18 + rnd() * 0.14;
    const off = -o - len / 2 + 0.02;
    const [x, z, sx, sz] = side === 0 ? [a, -off, wid, len] : side === 1 ? [a, off, wid, len] : side === 2 ? [off, a, len, wid] : [-off, a, len, wid];
    ground.push({ id: `splinter_${i}`, pos: [x, 0.01, z], yaw: (rnd() - 0.5) * 0.35, build: slab([sx, 0.16, sz], TK.sol), collider: null });
  }
  // Lignes du terrain
  const line = (x: number, z: number, sx: number, sz: number) => ground.push({ id: `line${ground.length}`, pos: [x, 0.005, z], build: slab([sx, 0.02, sz], TK.vinyle), collider: null });
  line(0, -8.5, FY * 2 - 2, 0.15); line(0, 8.5, FY * 2 - 2, 0.15);
  line(-8.5, 0, 0.15, 17); line(8.5, 0, 0.15, 17);
  return ground;
}

// ---------------------------------------------------------------------------
// Ring : poteaux rembourrés (couleur par coin) + 3 cordes fines par côté.
// ---------------------------------------------------------------------------
function ringProps(): PropSpec[] {
  const out: PropSpec[] = [];
  // Coussins : rouge coin P1 (-x,-z vers la caméra), bleu coin opposé, neutre ailleurs
  const colors = [TK.joueur, TK.adversaire, TK.matiere, TK.matiere];
  [[-RING, -RING], [RING, RING], [RING, -RING], [-RING, RING]].forEach(([x, z], i) => {
    out.push({
      id: `post_${i}`, kind: 'decor', pos: [x, TOP, z],
      build: { kind: 'procedural', shape: 'post', color: colors[i] },
      collider: { type: 'cylinder', radius: TUNING.postR, halfHeight: TUNING.postH, offset: [0, TUNING.postH, 0] },
    });
  });
  // Panier cassable suspendu au-dessus du bord -x du ring (debris -> couverture dans le ring)
  out.push({
    id: 'backboard', kind: 'knockable', pos: [-RING + 0.9, 3.6, 0], yaw: Math.PI / 2,
    build: { kind: 'procedural', shape: 'hoop' },
    collider: { type: 'box', hx: 0.9, hy: 0.55, hz: 0.3, offset: [0, -0.1, 0] },
    triggerRadius: 1.7, impulse: 1.2,
  });
  return out;
}

// Cordes rondes (0,45 / 0,80 / 1,15 m au-dessus du matelas) + jupe imprimée.
function ringDressing(): GroundPiece[] {
  const g: GroundPiece[] = [];
  [TOP + 0.45, TOP + 0.8, TOP + 1.15].forEach((y, i) => {
    const color = i === 0 ? TK.matiere : TK.joueur; // corde du bas plus sombre
    for (const [axis, off] of [['x', -RING], ['x', RING], ['z', -RING], ['z', RING]] as const) {
      g.push({
        id: `rope_${axis}_${off}_${y}`, pos: axis === 'x' ? [0, y, off] : [off, y, 0],
        yaw: axis === 'x' ? 0 : Math.PI / 2,
        build: { kind: 'procedural', shape: 'rope', size: [RING * 2, 0, 0.07], color },
        collider: null, castShadow: false,
      });
    }
  });
  // Bras qui tient le panier cassable (visuel)
  g.push({ id: 'bb_arm', pos: [-RING + 0.35, 4.2, 0], build: slab([0.12, 1.1, 0.12], TK.matiere), collider: null });
  return g;
}

// ---------------------------------------------------------------------------
// Murs chauds (brique), fenêtres hautes bleues de nuit, lampes suspendues, gradins au fond,
// paniers des bouts, table des juges, marqueur.
// ---------------------------------------------------------------------------
function murs(): GroundPiece[] {
  const W = TUNING.wallDist, H = TUNING.wallH;
  const g: GroundPiece[] = [
    { id: 'wall_n', pos: [0, H, -W], build: { kind: 'procedural', shape: 'brick', size: [FY * 2 + 2, H, 0.5] }, collider: boxC(FY + 1, H / 2, 0.25, -H / 2) },
    { id: 'wall_e', pos: [W, H, 0], yaw: Math.PI / 2, build: { kind: 'procedural', shape: 'brick', size: [FY * 2 + 2, H, 0.5] }, collider: boxC(0.25, H / 2, FY + 1, -H / 2) },
    { id: 'wall_w', pos: [-W, H, 0], yaw: Math.PI / 2, build: { kind: 'procedural', shape: 'brick', size: [FY * 2 + 2, H, 0.5] }, collider: boxC(0.25, H / 2, FY + 1, -H / 2) },
    { id: 'wall_s', pos: [0, 0.7, W], build: slab([FY * 2 + 2, 1.4, 0.5], TK.fond), collider: boxC(FY + 1, 0.7, 0.25) },
    { id: 'scoreboard', pos: [0, H - 0.8, -W + 0.4], build: { kind: 'procedural', shape: 'scoreboard' }, collider: null },
  ];
  // Fenêtres hautes (verre bleu de nuit) sur les 3 murs hauts
  for (const sx of [-1, 1]) for (let i = -2; i <= 2; i++) {
    g.push({ id: `win_${sx}_${i}`, pos: [sx * (W - 0.28), H - 1.4, i * 4.5], yaw: sx * Math.PI / 2, build: slab([3.2, 1.5, 0.08], TK.lumiere), collider: null, castShadow: false });
  }
  for (let i = -2; i <= 2; i++) {
    g.push({ id: `winn_${i}`, pos: [i * 5, H - 1.4, -W + 0.28], build: slab([3.2, 1.5, 0.08], TK.lumiere), collider: null, castShadow: false });
  }
  // Lampes de gym suspendues (tige + disque émissif) sous la charpente
  for (const [x, z] of [[-8, 4], [8, 4], [-8, -6], [8, -6]] as const) {
    g.push({ id: `lamp_${x}_${z}`, pos: [x, H - 1.2, z], build: { kind: 'procedural', shape: 'lamp' }, collider: null, castShadow: false });
  }
  // Gradins télescopiques : 5 rangées (contremarches plus sombres + garde-corps aux extrémités)
  for (let r = 0; r < 5; r++) {
    const z = TUNING.bleacherZ - 0.8 - r * 0.8, y = 0.45 * r + 0.45;
    g.push({ id: `bleacher_${r}`, pos: [0, y, z], build: slab([16, 0.18, 0.8], TK.accent), collider: boxC(8, 0.09, 0.4, -0.09) });
    g.push({ id: `bleacher_r${r}`, pos: [0, y - 0.25, z - 0.38], build: slab([16, 0.5, 0.08], TK.matiere), collider: null });
  }
  for (const sx of [-1, 1]) {
    g.push({ id: `rail_${sx}`, pos: [sx * 8.1, 1.4, TUNING.bleacherZ - 2.4], build: slab([0.08, 0.9, 4.2], TK.matiere), collider: null });
  }
  return g;
}

// Fans en carton de Nigel (plans imprimés, certains bras levés) + quelques vrais spectateurs KayKit.
function fans(): BackdropSpec[] {
  const fansA: BackdropSpec['items'] = [], fansB: BackdropSpec['items'] = [];
  let s = 17;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  const rows = [1, 2, 3, 4];
  for (const r of rows) for (let i = 0; i < 4; i++) {
    if (rnd() < 0.35) continue;
    const x = -7 + rnd() * 14, z = TUNING.bleacherZ - 0.8 - r * 0.8, y = 0.45 * r + 0.45 + 0.09;
    (rnd() < 0.4 ? fansB : fansA).push({ pos: [x, y, z] as Vec3, yaw: (rnd() - 0.5) * 0.3 });
  }
  return [
    { build: { kind: 'procedural', shape: 'fan' }, items: fansA },
    { build: { kind: 'procedural', shape: 'fanUp' }, items: fansB },
    // 3 vrais spectateurs (persos KayKit, statiques, gradés)
    { build: { kind: 'model', url: '/assets/characters/skeleton_warrior.glb' }, items: [{ pos: [-5.5, 1.35, TUNING.bleacherZ - 2.4] as Vec3, scale: 0.55 }] },
    { build: { kind: 'model', url: '/assets/characters/skeleton_mage.glb' }, items: [{ pos: [4.2, 0.9, TUNING.bleacherZ - 1.6] as Vec3, scale: 0.55 }] },
    { build: { kind: 'model', url: '/assets/characters/rogue_hooded.glb' }, items: [{ pos: [1.5, 1.8, TUNING.bleacherZ - 3.2] as Vec3, scale: 0.55 }] },
  ];
}

// Paniers aux extrémités est/ouest (décor ; celui au-dessus du ring est le cassable, cf ringProps).
function paniers(): GroundPiece[] {
  const out: GroundPiece[] = [];
  for (const sx of [1, -1] as const) {
    const x = sx * (TUNING.wallDist - 1.1);
    out.push(
      { id: `hoop_${sx}`, pos: [x, 3.6, 0], yaw: sx > 0 ? -Math.PI / 2 : Math.PI / 2, build: { kind: 'procedural', shape: 'hoop' }, collider: boxC(0.1, 0.6, 0.9) },
    );
  }
  return out;
}

function mobilier(): PropSpec[] {
  const tableZ = 7.2;
  const chaise = (id: string, x: number, z: number, yaw: number, knockable: boolean): PropSpec => ({
    id, kind: knockable ? 'knockable' : 'decor', pos: [x, 0, z], yaw,
    build: { kind: 'procedural', shape: 'chair' },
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
    ground: [...sol(), ...murs(), ...ringDressing(), ...paniers()],
    extraColliders: [],
    platforms: [],
    props: [...ringProps(), ...mobilier()],
    backdrop: [...fans()],
    periodicEvent: { kind: 'bridge', everyTurns: 25, firstTurn: 8, leadTurns: 1 },
    gymBridge: { ...TUNING.bridge },
  };
}
