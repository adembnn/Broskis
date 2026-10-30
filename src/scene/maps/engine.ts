// Moteur commun des maps (lots LM puis LMAP2). Charge une MapDef (types.ts) en deux temps :
//  1. la PHYSIQUE, en synchrone dès `match:start` (sinon le sol de secours du gameplay se crée à la place
//     de l'arène et ferme le vide : c'était le « mur invisible » des arènes fermées) ;
//  2. les VISUELS, en asynchrone (modèles glTF, décor lointain instancié).
// Il gère aussi les plateformes traversables (one-way), le danger périodique de chaque map (annoncé par
// une zone d'alerte qui clignote), les accessoires déclenchés par les tirs et la mort subite.
// Lumières, ciel, brouillard et post-traitement : PAS ici (src/scene/render/**, lot LDA2).
import { dressing } from './dressing';
import { applySky } from './sky'; // LSKY : fond panoramique 360°
import { install as installPropAnim } from './prop-anim';
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import type { Ctx, MapId, PlayerId, Vec3 } from '../../core/types';
import { LAUNCH_AIR_DECEL, LAUNCH_END_SPEED, LAUNCH_GRAVITY, LAUNCH_GROUND_DECEL } from '../../gameplay/tuning';
import { excludeFromOcclusion } from '../registry';
import { buildArchipelDef } from './archipel';
import { buildCuisineDef } from './cuisine';
import { buildGalionDef } from './galion';
import { buildGymDef } from './gym';
import { buildUndergroundDef } from './underground';
import { loadGlbArena, type GlbPiece } from './glbArena';
import { buildPoolDef } from './pool';
import { HEX_R } from './hex';
import { shipOutline } from './outline';
import { instantiate } from './loader';
import { flatMat, hazardMaterial, hazardRect, worldStripeUVs, type Grade } from './materials';
import { archipelTokens, cuisineTokens, galionTokens, gymTokens, poolTokens, undergroundTokens, LOCAL_TOKENS, PLATEAU, rendu, type MapPalette } from './tokens';
import { applySurface } from './surfaces';
import type {
  BackdropSpec, ColliderSpec, GroundPiece, MapDef, OneWaySpec, PropBuild, PropKind, PropSpec, VisualPart,
} from './types';

// ---------------------------------------------------------------------------
// Réglages du moteur (algorithmes, pas des valeurs visuelles).
// ---------------------------------------------------------------------------
const MAX_TRIGGERS_PER_SHOT = 3;
const RAY_STEP = 0.05;
const RAY_MAX_TIME = 3;
const GRAVITY = 9.81;
/** Tremplin : vitesse horizontale à l'atterrissage par défaut (m/s) ; la glissade qui suit reste sous 1 m. */
const LAUNCHER_LAND_SPEED = 6.5;
/** Pas fixe du vol d'éjection (launch.ts, STEP). */
const LAUNCH_STEP = 1 / 60;
/** One-way : marge autour de l'empreinte, seuil d'entrée « au-dessus » et hystérésis de sortie (m). */
const ONEWAY_MARGIN = 0.75;
const ONEWAY_ENTER = 0.02;
const ONEWAY_EXIT = 0.35;
/** Clignotement des zones d'alerte (Hz) et plancher d'opacité. */
const BLINK_HZ = 2.5;
const BLINK_MIN = 0.25;

type Vector3Like = { x: number; y: number; z: number };
const v3 = (v: Vec3): Vector3Like => ({ x: v[0], y: v[1], z: v[2] });

/** Effet sur un joueur, appliqué côté gameplay par src/gameplay/map-events (poussée physique ou chute). */
export type PlayerEffect =
  | { kind: 'push'; player: PlayerId; vel: Vec3; /** secondes minimum avant de rendre la main (pont qui gîte) */ hold?: number }
  | { kind: 'drop'; player: PlayerId };
let effectHandler: ((e: PlayerEffect) => void) | null = null;
export function onPlayerEffect(fn: (e: PlayerEffect) => void) { effectHandler = fn; }
function effect(e: PlayerEffect) { effectHandler?.(e); }

interface TileRuntime { index: number; ring: number; fallen: boolean; body: RAPIER.RigidBody; colliderHandle: number; pos: Vec3 }

interface PropRuntime {
  id: string;
  spec: PropSpec;
  kind: PropKind;
  holder: THREE.Group;
  body: RAPIER.RigidBody;
  colliderHandle: number;
  worldPos: THREE.Vector3;
  dead: boolean;
  cooldownUntil: number;
  launchIdx: number;
  /** Arène .glb à pièces groupées : recopie la pose du holder dans les instances (appelée après chaque mise à jour du corps). */
  sync?: () => void;
  /** Racine cassable : appelée au premier coup à la place du réveil en bloc. */
  onBreak?: (dir: THREE.Vector3) => void;
}

interface GymSetPieceRuntime {
  id: string;
  kind: 'phys' | 'break' | 'move';
  holder: THREE.Group;
  body: RAPIER.RigidBody;
  collider: RAPIER.Collider;
  mass: number;
  activated: boolean;
}

interface OneWayRuntime { spec: OneWaySpec; collider: RAPIER.Collider; above: [boolean, boolean] }

interface Transient { mesh: THREE.Object3D; body: RAPIER.RigidBody; expiresAt: number }

interface LoadedMap {
  def: MapDef;
  group: THREE.Group;
  /** Groupe qui gîte (galion) : pont + accessoires posés dessus. */
  deckGroup: THREE.Group;
  deckBody: RAPIER.RigidBody | null;
  mapPalette: MapPalette;
  backGrade: Grade;
  tileMesh: THREE.InstancedMesh | null;
  tiles: TileRuntime[];
  props: Map<string, PropRuntime>;
  gymSetPieces: Map<string, GymSetPieceRuntime>;
  triggerByCollider: Map<number, string>;
  groundColliders: Set<number>;
  platforms: OneWayRuntime[];
  transient: Transient[];
  ringLevel: number;
  hazard: THREE.Mesh | null;
  tilt: number;
  catapult: { root: THREE.Object3D; turret: THREE.Object3D | null; arm: THREE.Object3D | null } | null;
  /** Rocher de la catapulte, construit à la charge et gardé caché (latk-*) : le 1er tir le réutilise sans
   *  reconstruire ni compiler son shader en plein combat (fiche #28). */
  catapultAmmoObj: THREE.Object3D | null;
  sponge: THREE.Object3D | null;
  spongeBand: { z: number; dir: 1 | -1 } | null;
  sea: THREE.Mesh[];
  pendingDropXZ: [number, number] | null;
  /** Gymnase : gradin-pont cinématique (danger 'bridge'), son corps, son visuel et sa lampe d'alerte. */
  bridge: { body: RAPIER.RigidBody; root: THREE.Group; lamp: THREE.Object3D; state: 'idle' | 'warn' | 'extend' | 'hold' | 'retract'; t0: number } | null;
  /** Socles qui rétrécissent quand un anneau tombe (archipel). */
  shrinkers: { obj: THREE.Object3D; spec: NonNullable<GroundPiece['shrinkWithRing']> }[];
  /** Arène .glb : comptes du chargement (décor fusionné, accessoires physiques). */
  glbStats?: { statics: number; merged: number; pieces: number; decorPieces: number; batched?: number };
  glbPieces?: Map<string, GlbPiece>;
  glbBatches?: THREE.BatchedMesh[];
}

let current: LoadedMap | null = null;
let ctxRef: Ctx | null = null;

function tokensFor(mapId: MapId) {
  if (mapId === 'galion') return galionTokens();
  if (mapId === 'cuisine') return cuisineTokens();
  if (mapId === 'gym') return gymTokens();
  if (mapId === 'underground') return undergroundTokens();
  if (mapId === 'pool') return poolTokens();
  return archipelTokens();
}

function pickBuilder(mapId: MapId): () => MapDef {
  if (mapId === 'galion') return buildGalionDef;
  if (mapId === 'cuisine') return buildCuisineDef;
  if (mapId === 'gym') return buildGymDef;
  if (mapId === 'underground') return buildUndergroundDef;
  if (mapId === 'pool') return buildPoolDef;
  return buildArchipelDef;
}

// ---------------------------------------------------------------------------
// Pièces procédurales (en attendant le kit d'arène LKIT) : couleurs = palette de LA map (tokens).
// ---------------------------------------------------------------------------
/** Petit hasard déterministe (les visuels ne consomment jamais le hasard du gameplay). */
function seeded(seed: number) {
  let s = seed >>> 0 || 1;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

/** Dessous rocheux d'une île flottante : cône à 7 pans, bosselé, sommet à y = 0. size = [rayon haut, hauteur, rayon bas]. */
function rockGeometry(size: Vec3, seed = 7): THREE.BufferGeometry {
  const [rTop, h, rBot] = size;
  const geo = new THREE.CylinderGeometry(rTop, rBot, h, 7, 3).translate(0, -h / 2, 0);
  const pos = geo.getAttribute('position');
  const rnd = seeded(seed);
  for (let i = 0; i < pos.count; i++) {
    const y = pos.getY(i);
    if (y > -0.01) continue; // le bord du haut reste net (il épouse le plateau)
    const k = 0.82 + rnd() * 0.36;
    pos.setX(i, pos.getX(i) * k);
    pos.setZ(i, pos.getZ(i) * k);
    pos.setY(i, y + (rnd() - 0.5) * h * 0.08);
  }
  geo.computeVertexNormals();
  return geo;
}

/** Planches (4 m x 2 m par tuile de texture, rangées de 0,5 m, joints décalés), couleur du pont de la map. */
const plankCache = new Map<string, THREE.CanvasTexture>();
function plankTexture(color: string): THREE.CanvasTexture {
  const cached = plankCache.get(color);
  if (cached) return cached;
  const W = 512, H = 256, rows = 4;
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const c = canvas.getContext('2d')!;
  const base = new THREE.Color(color);
  const rnd = seeded(5);
  const rowH = H / rows;
  for (let r = 0; r < rows; r++) {
    let x = -rnd() * W * 0.5;
    while (x < W) {
      const len = W * (0.35 + rnd() * 0.3);
      const k = 0.9 + rnd() * 0.18;
      c.fillStyle = `#${base.clone().multiplyScalar(k).getHexString()}`;
      c.fillRect(x, r * rowH, len, rowH);
      c.fillStyle = `#${base.clone().multiplyScalar(0.55).getHexString()}`;
      c.fillRect(x + len - 2, r * rowH, 3, rowH); // joint
      x += len;
    }
    c.fillStyle = `#${base.clone().multiplyScalar(0.5).getHexString()}`;
    c.fillRect(0, r * rowH, W, 3); // rainure
  }
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(1 / 4, 1 / 2);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  plankCache.set(color, tex);
  return tex;
}

/** Coque de navire : loft entre le contour du pont (shipOutline) et une quille plus étroite, dessus à y = 0. */
function hullGeometry(len: number, depth: number, width: number): THREE.BufferGeometry {
  const topPts = shipOutline(len, width);
  const top = topPts.map(([x, z]) => new THREE.Vector3(x, 0, z));
  const bot = topPts.map(([x, z]) => {
    const t = (x + len / 2) / len;
    return new THREE.Vector3(x * 0.84, -depth + depth * 0.35 * (2 * t - 1) ** 2, z * 0.3);
  });
  const pos: number[] = [];
  const tri = (a: THREE.Vector3, b: THREE.Vector3, c: THREE.Vector3) => pos.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
  const M = top.length;
  for (let i = 0; i < M; i++) {
    const j = (i + 1) % M;
    tri(top[i]!, bot[i]!, top[j]!);
    tri(top[j]!, bot[i]!, bot[j]!);
  }
  const keel = new THREE.Vector3(0, -depth, 0);
  for (let i = 0; i < M; i++) tri(bot[i]!, keel, bot[(i + 1) % M]!);
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.computeVertexNormals();
  return geo;
}

/** Plateau extrudé depuis un contour XZ (dessus à y = 0, chanfrein), texture de planches en mètres. */
function outlineSlab(outline: [number, number][], thickness: number, color: string, grade: Grade): THREE.Mesh {
  const shape = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, z)));
  const bevel = Math.min(0.1, thickness * 0.3);
  const geo = new THREE.ExtrudeGeometry(shape, { depth: thickness - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.6, bevelSegments: 1 });
  geo.rotateX(Math.PI / 2).translate(0, -bevel, 0);
  const mat = flatMat(color, grade, 0.7).clone();
  mat.color.set('#ffffff');
  mat.map = plankTexture(color);
  mat.flatShading = false;
  return new THREE.Mesh(geo, mat);
}

/** Palettes étendues des maps (gym ajoute vinyle/adversaire) sans casser le type MapPalette commun. */
function mpMatiereFallback(mp: MapPalette, key: string): string {
  return (mp as unknown as Record<string, string>)[key] ?? mp.matiere;
}

// ---------------------------------------------------------------------------
// Textures peintes du gymnase (CanvasTexture dessinées une fois — esprit imprimerie de Nigel).
// ---------------------------------------------------------------------------
let fanTex: [THREE.CanvasTexture, THREE.CanvasTexture] | null = null;
function fanTexture(armUp: boolean): THREE.CanvasTexture {
  if (!fanTex) {
    const make = (up: boolean) => {
      const c = document.createElement('canvas');
      c.width = 128; c.height = 192;
      const x = c.getContext('2d')!;
      x.clearRect(0, 0, 128, 192);
      x.fillStyle = '#F3E3C3'; x.fillRect(0, 0, 128, 192); // marge vinyle
      x.fillStyle = '#2B1D14'; x.fillRect(8, 8, 112, 176);  // contour encre
      x.fillStyle = '#C49A6C'; x.fillRect(12, 12, 104, 168); // corps kraft
      x.fillStyle = '#E8C489'; x.beginPath(); x.arc(64, 62, 34, 0, 7); x.fill(); // visage
      x.fillStyle = '#2B1D14';
      for (let dy = 0; dy < 8; dy++) for (let dx = 0; dx < 8; dx++) // demi-teinte
        if ((dx + dy) % 2 === 0) { x.beginPath(); x.arc(34 + dx * 9, 32 + dy * 8, 2.2, 0, 7); x.fill(); }
      x.fillRect(52, 58, 8, 5); x.fillRect(70, 58, 8, 5);   // yeux
      x.fillRect(50, 74, 28, 4);                              // sourire
      x.fillStyle = '#2B1D14';
      if (up) { x.fillRect(14, 30, 14, 8); x.fillRect(100, 30, 14, 8); } // bras levés
      const t = new THREE.CanvasTexture(c);
      t.colorSpace = THREE.SRGBColorSpace;
      return t;
    };
    fanTex = [make(false), make(true)];
  }
  return fanTex[armUp ? 1 : 0];
}

let brickTex: THREE.CanvasTexture | null = null;
function brickTexture(): THREE.CanvasTexture {
  if (!brickTex) {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 128;
    const x = c.getContext('2d')!;
    x.fillStyle = '#7A4A34'; x.fillRect(0, 0, 128, 128);   // joint chaud
    x.fillStyle = '#9C6248';
    for (let r = 0; r < 4; r++) for (let i = -1; i < 3; i++) {
      const off = (r % 2) * 21;
      x.fillRect(i * 42 + off + 2, r * 32 + 2, 38, 28);     // brique rouge-brun
    }
    brickTex = new THREE.CanvasTexture(c);
    brickTex.colorSpace = THREE.SRGBColorSpace;
    brickTex.wrapS = brickTex.wrapT = THREE.RepeatWrapping;
    brickTex.repeat.set(6, 2);
  }
  return brickTex;
}

let scoreTex: THREE.CanvasTexture | null = null;
function scoreTexture(): THREE.CanvasTexture {
  if (!scoreTex) {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 48;
    const x = c.getContext('2d')!;
    x.fillStyle = '#1E1A17'; x.fillRect(0, 0, 128, 48);
    x.fillStyle = '#F7C325'; x.font = 'bold 30px monospace'; x.textAlign = 'center';
    x.fillText('0  0', 64, 36); // chiffres seuls, pas de marque
    scoreTex = new THREE.CanvasTexture(c);
    scoreTex.colorSpace = THREE.SRGBColorSpace;
  }
  return scoreTex;
}

function buildProcedural(build: Extract<PropBuild, { kind: 'procedural' }>, mp: MapPalette, grade: Grade): THREE.Object3D {
  const g = new THREE.Group();
  const size = build.size ?? [1, 1, 1];
  switch (build.shape) {
    case 'rock': {
      const m = new THREE.Mesh(rockGeometry(size, Math.round(size[0] * 97 + size[1] * 13)), flatMat(build.color ?? mp.matiere, grade, 0.95).clone());
      g.add(m);
      break;
    }
    case 'slab': {
      // Dalle à bords chanfreinés, dessus à y = 0.
      const [sx, sy, sz] = size;
      const bevel = Math.min(0.12, sy * 0.3);
      const shape = new THREE.Shape();
      shape.moveTo(-sx / 2 + bevel, -sz / 2);
      shape.lineTo(sx / 2 - bevel, -sz / 2);
      shape.lineTo(sx / 2, -sz / 2 + bevel);
      shape.lineTo(sx / 2, sz / 2 - bevel);
      shape.lineTo(sx / 2 - bevel, sz / 2);
      shape.lineTo(-sx / 2 + bevel, sz / 2);
      shape.lineTo(-sx / 2, sz / 2 - bevel);
      shape.lineTo(-sx / 2, -sz / 2 + bevel);
      const geo = new THREE.ExtrudeGeometry(shape, { depth: sy - bevel * 2, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel * 0.6, bevelSegments: 1 });
      geo.rotateX(Math.PI / 2).translate(0, -bevel, 0);
      g.add(new THREE.Mesh(geo, flatMat(build.color ?? mp.sol, grade, 0.7).clone()));
      break;
    }
    case 'deck': {
      // Pont : dalle chanfreinée + texture de planches (UV en mètres, cf. plankTexture).
      const slab = buildProcedural({ kind: 'procedural', shape: 'slab', size, color: build.color }, mp, grade);
      const mesh = slab.children[0] as THREE.Mesh;
      const base = mesh.material as THREE.MeshStandardMaterial;
      const mat = base.clone();
      mat.color.set('#ffffff');
      mat.map = plankTexture(build.color ?? mp.sol);
      mat.flatShading = false;
      mesh.material = mat;
      g.add(slab);
      break;
    }
    case 'shipDeck': {
      const outline = shipOutline(size[0], size[2]);
      g.add(outlineSlab(outline, size[1], build.color ?? mp.sol, grade));
      // Liseré de plat-bord sombre, à fleur du pont (peint, pas de rebord) : le bord du vide se lit de loin.
      const band = PLATEAU.liserePont;
      const kx = 1 - band / (size[0] / 2), kz = 1 - band / (size[2] / 2);
      const shape = new THREE.Shape(outline.map(([x, z]) => new THREE.Vector2(x, z)));
      shape.holes.push(new THREE.Path(outline.map(([x, z]) => new THREE.Vector2(x * kx, z * kz)).reverse()));
      const trimGeo = new THREE.ShapeGeometry(shape).rotateX(Math.PI / 2).translate(0, 0.004, 0);
      const trimMat = flatMat(mp.matiere, grade, 0.7).clone();
      trimMat.flatShading = false;
      trimMat.side = THREE.DoubleSide;
      trimMat.polygonOffset = true; trimMat.polygonOffsetFactor = -1; trimMat.polygonOffsetUnits = -1;
      const trim = new THREE.Mesh(trimGeo, trimMat);
      applySurface(trim, { detail: 'bois' });
      g.add(trim);
      break;
    }
    case 'hull': {
      const m = new THREE.Mesh(hullGeometry(size[0], size[1], size[2]), flatMat(build.color ?? mp.matiere, grade, 0.85).clone());
      (m.material as THREE.MeshStandardMaterial).side = THREE.DoubleSide;
      g.add(m);
      break;
    }
    case 'toaster': {
      // Grille-pain chromé à coins arrondis sur socle de bakélite, deux tranches de pain de mie qui dépassent,
      // levier rouge et molette : identifiable au premier coup d'oeil (LMAP3).
      const [sx, sy, sz] = size;
      const t = PLATEAU.grillePain;
      const chrome = new THREE.MeshStandardMaterial({ color: t.chrome, metalness: t.metal, roughness: t.rugosite });
      const bake = flatMat(t.bakelite, {}, 0.5);
      const baseH = sy * 0.12;
      const base = new THREE.Mesh(new RoundedBoxGeometry(sx * 1.04, baseH, sz * 1.06, 3, baseH * 0.45), bake);
      base.position.y = baseH / 2;
      const bodyH = sy * 0.8;
      const body = new THREE.Mesh(new RoundedBoxGeometry(sx, bodyH, sz, 5, Math.min(sx, sz) * 0.2), chrome);
      body.position.y = baseH + bodyH / 2;
      g.add(base, body);
      const top = baseH + bodyH;
      const slotMat = flatMat(t.bakelite, {}, 0.9);
      const crust = flatMat(t.croute, {}, 0.85);
      const crumb = flatMat(t.mie, {}, 0.95);
      for (const dx of [-sx * 0.2, sx * 0.2]) {
        const slot = new THREE.Mesh(new RoundedBoxGeometry(sx * 0.2, 0.08, sz * 0.72, 2, 0.03), slotMat);
        slot.position.set(dx, top, 0);
        const sliceH = sy * 0.62, sliceW = sz * 0.6, sliceT = sx * 0.1;
        const c = new THREE.Mesh(new RoundedBoxGeometry(sliceT, sliceH, sliceW, 3, sliceW * 0.16), crust);
        const m = new THREE.Mesh(new RoundedBoxGeometry(sliceT * 1.08, sliceH * 0.86, sliceW * 0.86, 3, sliceW * 0.12), crumb);
        c.position.set(dx, top + sliceH * 0.12, 0);
        m.position.set(dx, top + sliceH * 0.1, 0);
        applySurface(m, { detail: 'herbe', space: 'local' }); // mie alvéolée
        g.add(slot, c, m);
      }
      const lever = new THREE.Mesh(new RoundedBoxGeometry(sx * 0.14, sy * 0.1, sz * 0.22, 2, 0.05), flatMat(t.levier, {}, 0.45));
      lever.position.set(sx / 2 + sx * 0.06, baseH + bodyH * 0.72, 0);
      const knob = new THREE.Mesh(new THREE.CylinderGeometry(sy * 0.07, sy * 0.07, sx * 0.08, 20).rotateZ(Math.PI / 2), bake);
      knob.position.set(sx / 2 + sx * 0.03, baseH + bodyH * 0.3, 0);
      g.add(lever, knob);
      break;
    }
    case 'rollingPin': {
      // Rouleau tourné (profil de révolution) : cylindre bombé, gorges, poignées et boutons (LMAP3).
      const [r, len] = size;
      const L = len / 2;
      const prof: [number, number][] = [
        [0, -L * 1.22], [r * 0.42, -L * 1.22], [r * 0.5, -L * 1.17], [r * 0.3, -L * 1.1], [r * 0.34, -L * 1.03],
        [r * 0.4, -L * 1.0], [r * 0.93, -L * 0.99], [r, -L * 0.94], [r, -L * 0.5], [r * 1.02, 0], [r, L * 0.5],
        [r, L * 0.94], [r * 0.93, L * 0.99], [r * 0.4, L * 1.0], [r * 0.34, L * 1.03], [r * 0.3, L * 1.1],
        [r * 0.5, L * 1.17], [r * 0.42, L * 1.22], [0, L * 1.22],
      ];
      const geo = new THREE.LatheGeometry(prof.map(([x, y]) => new THREE.Vector2(x, y)), 28);
      const m = new THREE.Mesh(geo, flatMat(build.color ?? PLATEAU.rouleau.bois, {}, 0.55).clone());
      (m.material as THREE.MeshStandardMaterial).flatShading = false;
      applySurface(m, { detail: 'bois', space: 'local' });
      g.add(m);
      break;
    }
    case 'rope': { // gymnase : corde ronde horizontale le long de X (size = [longueur, 0, diamètre])
      const m = new THREE.Mesh(new THREE.CylinderGeometry(size[2] / 2, size[2] / 2, size[0], 8).rotateZ(Math.PI / 2),
        flatMat(build.color ?? mpMatiereFallback(mp, "vinyle"), grade, 0.55).clone());
      g.add(m);
      break;
    }
    case 'post': { // gymnase : poteau acier + coussin de coin (color = couleur du coussin)
      const steel = flatMat(mp.matiere, grade, 0.4).clone();
      const pad = flatMat(build.color ?? mp.matiere, grade, 0.8).clone();
      const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 2.7, 10), steel);
      pole.position.y = 1.35;
      const cushion = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.55, 0.24), pad);
      cushion.position.y = 1.1;
      g.add(pole, cushion);
      break;
    }
    case 'fan': case 'fanUp': { // gymnase : fan en carton de Nigel (plan vertical, CanvasTexture imprimée)
      const m = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 1.0), new THREE.MeshBasicMaterial({ map: fanTexture(build.shape === 'fanUp'), transparent: true, side: THREE.DoubleSide }));
      m.position.y = 0.5;
      g.add(m);
      break;
    }
    case 'hoop': { // gymnase : panier complet (panneau blanc + carré rouge + cercle orange + filet + bras)
      const bb = new THREE.Mesh(new THREE.BoxGeometry(1.8, 1.05, 0.05), flatMat(mpMatiereFallback(mp, "vinyle"), grade, 0.6).clone());
      const sq = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.45, 0.02), flatMat(mp.accent, grade, 0.6).clone());
      sq.position.set(0, -0.18, 0.04);
      const rim = new THREE.Mesh(new THREE.TorusGeometry(0.23, 0.02, 6, 14).rotateX(Math.PI / 2), flatMat('#E0452B', grade, 0.5).clone());
      rim.position.set(0, -0.3, 0.35);
      const net = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.4, 7, 1, true), flatMat(mpMatiereFallback(mp, "vinyle"), grade, 0.9).clone());
      net.position.set(0, -0.52, 0.35);
      const arm = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.14, 0.9), flatMat(mp.matiere, grade, 0.5).clone());
      arm.position.set(0, 0.3, -0.4);
      g.add(bb, sq, rim, net, arm);
      break;
    }
    case 'chair': { // gymnase : chaise pliante (pieds acier fins + assise/dossier colorés)
      const steel = flatMat(mp.matiere, grade, 0.35).clone();
      const seat = flatMat(build.color ?? mp.accent, grade, 0.75).clone();
      for (const [dx, dz] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]] as const) {
        const leg = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.45, 6), steel);
        leg.position.set(dx, 0.22, dz);
        g.add(leg);
      }
      const s = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.05, 0.42), seat);
      s.position.y = 0.46;
      const back = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.5, 0.05), seat);
      back.position.set(0, 0.75, -0.2);
      g.add(s, back);
      break;
    }
    case 'brick': { // gymnase : mur de briques chaudes (CanvasTexture répétée)
      const m = new THREE.Mesh(new THREE.BoxGeometry(size[0], size[1], size[2]),
        new THREE.MeshStandardMaterial({ map: brickTexture(), roughness: 0.95 }));
      m.position.y = -size[1] / 2;
      g.add(m);
      break;
    }
    case 'lamp': { // gymnase : suspension + disque émissif
      const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.4, 6), flatMat(mp.matiere, grade, 0.5).clone());
      stem.position.y = 0.7;
      const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.4, 0.5, 0.16, 12), new THREE.MeshBasicMaterial({ color: mp.lumiere }));
      g.add(stem, disc);
      break;
    }
    case 'scoreboard': { // gymnase : marqueur suspendu, chiffres seuls
      const box = new THREE.Mesh(new THREE.BoxGeometry(3.4, 1.5, 0.3), flatMat(mp.fond, grade, 0.8).clone());
      const face = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 1.15), new THREE.MeshBasicMaterial({ map: scoreTexture() }));
      face.position.z = 0.16;
      g.add(box, face);
      break;
    }
    case 'giantFallback': {
      g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(size[0], 0), flatMat(build.color ?? mp.matiere, grade).clone()));
      break;
    }
  }
  return g;
}

async function buildVisual(build: PropBuild, map: LoadedMap, grade: Grade, shadows: boolean): Promise<THREE.Object3D> {
  let obj: THREE.Object3D | null;
  if (build.kind === 'model' && build.graded === false) grade = {};
  if (build.kind === 'model') {
    obj = await instantiate(build.url, build.node, grade, shadows);
    for (const name of build.hide ?? []) { const n = obj?.getObjectByName(name); if (n) n.visible = false; }
  } else obj = buildProcedural(build, map.mapPalette, grade);
  if (!obj) obj = buildProcedural({ kind: 'procedural', shape: 'giantFallback' }, map.mapPalette, grade);
  if (build.surface) applySurface(obj, build.surface);
  obj.traverse((o) => {
    const m = o as THREE.Mesh;
    if (m.isMesh) { m.castShadow = shadows; m.receiveShadow = true; }
  });
  return obj;
}

function applyScale(obj: THREE.Object3D, s: number | Vec3 | undefined) {
  if (s == null) return;
  if (typeof s === 'number') obj.scale.setScalar(s);
  else obj.scale.set(s[0], s[1], s[2]);
}

async function addPart(map: LoadedMap, parent: THREE.Object3D, part: VisualPart, grade: Grade, shadows = true) {
  const obj = await buildVisual(part.build, map, grade, shadows);
  obj.position.set(part.offset[0], part.offset[1], part.offset[2]);
  if (part.yaw) obj.rotation.y = part.yaw;
  applyScale(obj, part.scale);
  parent.add(obj);
  return obj;
}

// ---------------------------------------------------------------------------
// Physique (synchrone)
// ---------------------------------------------------------------------------
function colliderDesc(R: typeof RAPIER, spec: ColliderSpec, scale: number): RAPIER.ColliderDesc {
  const off = spec.offset;
  if (spec.type === 'convex') {
    const pts: number[] = [];
    for (const [x, z] of spec.outline) pts.push(x * scale, 0, z * scale, x * scale, -spec.depth * scale, z * scale);
    const d = R.ColliderDesc.convexHull(new Float32Array(pts)) ?? R.ColliderDesc.cuboid(1, spec.depth / 2, 1);
    if (off) d.setTranslation(off[0] * scale, off[1] * scale, off[2] * scale);
    return d;
  }
  if (spec.type === 'hull') {
    const pts = new Float32Array(spec.points.length * 3);
    spec.points.forEach((p, i) => { pts[i * 3] = p[0] * scale; pts[i * 3 + 1] = p[1] * scale; pts[i * 3 + 2] = p[2] * scale; });
    const d = R.ColliderDesc.convexHull(pts) ?? R.ColliderDesc.cuboid(1, 0.1, 1);
    if (off) d.setTranslation(off[0] * scale, off[1] * scale, off[2] * scale);
    return d;
  }
  const desc = spec.type === 'box'
    ? R.ColliderDesc.cuboid(spec.hx * scale, spec.hy * scale, spec.hz * scale)
    : R.ColliderDesc.cylinder(spec.halfHeight * scale, spec.radius * scale);
  if (off) desc.setTranslation(off[0] * scale, off[1] * scale, off[2] * scale);
  if (spec.type === 'cylinder' && spec.rollAxisZ) desc.setRotation({ x: 0, y: 0, z: Math.SQRT1_2, w: Math.SQRT1_2 });
  return desc;
}

function makeBody(ctx: Ctx, pos: Vec3, yaw = 0, kinematic = false): RAPIER.RigidBody {
  const R = ctx.physics.RAPIER;
  const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
  const desc = (kinematic ? R.RigidBodyDesc.kinematicPositionBased() : R.RigidBodyDesc.fixed())
    .setTranslation(pos[0], pos[1], pos[2]).setRotation({ x: q.x, y: q.y, z: q.z, w: q.w });
  return ctx.physics.world.createRigidBody(desc);
}

/** Prisme hexagonal (pointy-top, rayon circonscrit r) : collider exact des dalles, sans rebord invisible. */
function hexPrismDesc(R: typeof RAPIER, r: number, height: number): RAPIER.ColliderDesc {
  const pts: number[] = [];
  for (let i = 0; i < 6; i++) {
    const a = (Math.PI / 3) * i + Math.PI / 6;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    pts.push(x, 0, z, x, -height, z);
  }
  return R.ColliderDesc.convexHull(new Float32Array(pts)) ?? R.ColliderDesc.cylinder(height / 2, r).setTranslation(0, -height / 2, 0);
}

/** Tremplin : vitesse d'éjection qui finit le vol POSÉ sur `target`, avec la loi du vol réel (launch.ts,
 * formulas.ts) : gravité LAUNCH_GRAVITY, ralentissement horizontal LAUNCH_AIR_DECEL en l'air, puis glissade
 * LAUNCH_GROUND_DECEL jusqu'à LAUNCH_END_SPEED. On atterrit à `landSpeed` m/s, en retrait de la glissade ; la
 * durée du vol en découle. Les termes en `LAUNCH_STEP` compensent l'intégration par pas fixes. */
export function launcherVelocity(from: Vec3, target: Vec3, landSpeed: number): { vel: Vec3; T: number } {
  const dx = target[0] - from[0], dz = target[2] - from[2];
  const d = Math.hypot(dx, dz);
  const ux = d > 1e-6 ? dx / d : 0, uz = d > 1e-6 ? dz / d : 0;
  const vL = Math.max(LAUNCH_END_SPEED, landSpeed);
  const slide = (vL * vL - LAUNCH_END_SPEED * LAUNCH_END_SPEED) / (2 * LAUNCH_GROUND_DECEL);
  const air = Math.max(0.5, d - slide);
  const a = LAUNCH_AIR_DECEL;
  const T = (-vL + Math.sqrt(vL * vL + 2 * a * air)) / a;
  const h = vL + a * T + 0.5 * a * LAUNCH_STEP;
  const vy = (target[1] - from[1]) / T + 0.5 * LAUNCH_GRAVITY * (T + LAUNCH_STEP);
  return { vel: [ux * h, vy, uz * h], T };
}

function buildPhysics(ctx: Ctx, map: LoadedMap) {
  const { def } = map;
  const R = ctx.physics.RAPIER;
  const world = ctx.physics.world;

  if (def.tiles.length && def.tileHalfExtents) {
    const [hx, hy, hz] = def.tileHalfExtents;
    def.tiles.forEach((tile, i) => {
      const body = makeBody(ctx, tile.pos);
      const desc = def.tileShape === 'hex' ? hexPrismDesc(R, hz, hy * 2) : R.ColliderDesc.cuboid(hx, hy, hz).setTranslation(0, -hy, 0);
      const collider = world.createCollider(desc.setFriction(0.9), body);
      map.tiles.push({ index: i, ring: tile.ring, fallen: false, body, colliderHandle: collider.handle, pos: tile.pos });
      map.groundColliders.add(collider.handle);
    });
  }

  for (const piece of def.ground) {
    if (!piece.collider) continue;
    const scale = typeof piece.scale === 'number' ? piece.scale : 1;
    const collider = world.createCollider(colliderDesc(R, piece.collider, scale), makeBody(ctx, piece.pos, piece.yaw ?? 0));
    map.groundColliders.add(collider.handle);
  }

  for (const sc of def.extraColliders) {
    // LMAP4 : pont FIXE (un corps cinématique bloquait le contrôleur de perso : on ne pouvait plus avancer ni
    // reculer sur le galion) ; la gîte le fait pivoter par setRotation seulement quand l'angle change (tick).
    const body = makeBody(ctx, sc.pos, 0);
    if (sc.id === 'deck') map.deckBody = body;
    const collider = world.createCollider(colliderDesc(R, sc.collider, 1).setFriction(0.8), body);
    map.groundColliders.add(collider.handle);
  }

  for (const pf of def.platforms) {
    const desc = R.RigidBodyDesc.fixed().setTranslation(pf.top[0], pf.top[1] - pf.thickness / 2, pf.top[2])
      .setUserData({ kind: 'oneway', oneWay: true, topY: pf.top[1], id: pf.id });
    const body = world.createRigidBody(desc);
    const collider = world.createCollider(R.ColliderDesc.cuboid(pf.halfX, pf.thickness / 2, pf.halfZ).setFriction(0.9), body);
    collider.setEnabled(false); // personne dessus au départ : les tirs et les sauts passent au travers
    map.platforms.push({ spec: pf, collider, above: [false, false] });
    map.groundColliders.add(collider.handle);
  }

  for (const spec of def.props) {
    const body = makeBody(ctx, spec.pos, spec.yaw ?? 0);
    const desc = colliderDesc(R, spec.collider, spec.scale ?? 1);
    if (spec.kind === 'launcher') desc.setSensor(true);
    const collider = world.createCollider(desc, body);
    const holder = new THREE.Group();
    holder.position.set(spec.pos[0], spec.pos[1], spec.pos[2]);
    holder.rotation.y = spec.yaw ?? 0;
    (def.id === 'galion' ? map.deckGroup : map.group).add(holder);
    map.props.set(spec.id, {
      id: spec.id, spec, kind: spec.kind, holder, body, colliderHandle: collider.handle,
      worldPos: new THREE.Vector3(spec.pos[0], spec.pos[1], spec.pos[2]), dead: false, cooldownUntil: 0, launchIdx: 0,
    });
    map.triggerByCollider.set(collider.handle, spec.id);
    if (spec.kind !== 'launcher') map.groundColliders.add(collider.handle);
  }

  // Gymnase : corps cinématique du gradin-pont (rangé sous les gradins, sort sur 'bridge').
  const br = def.gymBridge;
  if (br) {
    const body = makeBody(ctx, [0, br.y - 0.15, br.fromZ], 0, true);
    const collider = world.createCollider(R.ColliderDesc.cuboid(br.width / 2, 0.15, br.depth / 2).setFriction(0.9), body);
    map.groundColliders.add(collider.handle);
    map.bridge = { body, root: null as unknown as THREE.Group, lamp: null as unknown as THREE.Object3D, state: 'idle', t0: 0 };
  }
}

/** Le sol de secours du gameplay (fallback-ground.ts) n'a plus lieu d'être dès qu'une vraie map existe. */
function removeFallbackGround(ctx: Ctx) {
  const doomed: RAPIER.RigidBody[] = [];
  ctx.physics.world.forEachRigidBody((b) => {
    if ((b.userData as { kind?: string } | undefined)?.kind === 'fallback-ground') doomed.push(b);
  });
  for (const b of doomed) ctx.physics.world.removeRigidBody(b);
}

// ---------------------------------------------------------------------------
// Visuels (asynchrone)
// ---------------------------------------------------------------------------
async function buildTileVisuals(map: LoadedMap) {
  const { def } = map;
  if (!def.tiles.length || !def.tileModel) return;
  const tg = def.tileGrade ? { saturation: def.tileGrade.saturation, tint: def.tileGrade.teinte } : map.backGrade;
  const template = await buildVisual(def.tileSurface ? { ...def.tileModel, surface: def.tileSurface } as PropBuild : def.tileModel, map, tg, false);
  let mesh: THREE.Mesh | null = null;
  template.traverse((o) => { if (!mesh && (o as THREE.Mesh).isMesh) mesh = o as THREE.Mesh; });
  if (!mesh) return;
  const src = mesh as THREE.Mesh;
  const im = new THREE.InstancedMesh(src.geometry, src.material as THREE.Material, def.tiles.length);
  im.castShadow = false;
  im.receiveShadow = true;
  const m4 = new THREE.Matrix4();
  // Variation par dalle (luminosité, teinte) : fini le carrelage uniforme ; rotation de 60° au hasard.
  const rnd = seeded(97);
  const col = new THREE.Color();
  const rot = new THREE.Quaternion();
  const one = new THREE.Vector3(1, 1, 1);
  const v = PLATEAU.variation;
  def.tiles.forEach((tile, i) => {
    rot.setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.floor(rnd() * 6) * (Math.PI / 3));
    m4.compose(new THREE.Vector3(tile.pos[0], tile.pos[1], tile.pos[2]), rot, one);
    im.setMatrixAt(i, m4);
    const l = 1 + (rnd() - 0.5) * 2 * v.luminosite;
    col.setRGB(l, l, l).offsetHSL((rnd() - 0.5) * 2 * v.teinte, 0, 0);
    im.setColorAt(i, col);
  });
  if (im.instanceColor) im.instanceColor.needsUpdate = true;
  im.computeBoundingSphere();
  im.name = 'map-tiles';
  map.group.add(im);
  map.tileMesh = im;
  excludeFromOcclusion(im);
}

async function buildGroundVisuals(map: LoadedMap) {
  for (const piece of map.def.ground) {
    const parent = map.def.id === 'galion' ? map.deckGroup : map.group;
    const grade = piece.tint ? { saturation: map.backGrade.saturation, tint: map.mapPalette[piece.tint] } : map.backGrade;
    const obj = await addPart(map, parent, { build: piece.build, offset: piece.pos, yaw: piece.yaw, scale: piece.scale }, grade, piece.castShadow !== false);
    obj.name = piece.id;
    if (piece.shrinkWithRing) map.shrinkers.push({ obj, spec: piece.shrinkWithRing });
    if (piece.id.startsWith('plateau')) excludeFromOcclusion(obj); // le sol ne s'efface jamais ; un mât, si
  }
}

async function buildPlatformVisuals(map: LoadedMap) {
  for (const pf of map.def.platforms) {
    const root = new THREE.Group();
    root.name = `oneway-${pf.id}`;
    root.position.set(pf.top[0], pf.top[1], pf.top[2]);
    map.group.add(root);
    excludeFromOcclusion(root);
    for (const part of pf.parts) await addPart(map, root, part, map.backGrade, true);
  }
}

async function buildPropVisuals(map: LoadedMap) {
  for (const prop of map.props.values()) {
    if (map.def.glbArena) continue; // arène .glb : le visuel des accessoires vient déjà du fichier
    const obj = await buildVisual(prop.spec.build, map, {}, true);
    if (prop.spec.lieOnSide) obj.rotation.z = Math.PI / 2;
    if (prop.spec.scale) obj.scale.setScalar(prop.spec.scale);
    prop.holder.add(obj);
    if (prop.kind === 'cannon' && prop.spec.cannonAxis && prop.spec.cannonRange) {
      const len = prop.spec.cannonRange;
      const stripe = hazardRect(0, 0, 0.4, len, 0.035);
      // Axe peint dans le repère du canon : le holder porte déjà son orientation (yaw).
      stripe.position.set(0, 0, len / 2 + 1.2);
      stripe.material = hazardMaterial();
      (stripe.material as THREE.MeshBasicMaterial).opacity = 0.4;
      prop.holder.add(stripe);
    }
  }
}

/** Décor lointain : un InstancedMesh par mesh du modèle (1 appel de dessin par pièce, quel que soit le nombre). */
async function buildBackdrop(map: LoadedMap, spec: BackdropSpec) {
  const template = await buildVisual(spec.build, map, spec.graded === false ? {} : map.backGrade, false);
  template.updateMatrixWorld(true);
  const meshes: THREE.Mesh[] = [];
  template.traverse((o) => { if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh); });
  const inst = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const s = new THREE.Vector3();
  const p = new THREE.Vector3();
  for (const mesh of meshes) {
    const im = new THREE.InstancedMesh(mesh.geometry, mesh.material as THREE.Material, spec.items.length);
    spec.items.forEach((it, i) => {
      q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), it.yaw ?? 0);
      if (typeof it.scale === 'number') s.setScalar(it.scale); else if (it.scale) s.set(it.scale[0], it.scale[1], it.scale[2]); else s.setScalar(1);
      p.set(it.pos[0], it.pos[1], it.pos[2]);
      inst.compose(p, q, s).multiply(mesh.matrixWorld);
      im.setMatrixAt(i, inst);
    });
    im.castShadow = false;
    im.receiveShadow = false;
    im.computeBoundingSphere();
    im.userData.lointain = true; // perf : caché en palier graphique bas (src/core/quality.ts, lot LPERF)
    map.group.add(im);
    excludeFromOcclusion(im);
  }
}

/** Arène décrite par un .glb (piscine) : décor fusionné + accessoires physiques, branchés sur le mécanisme des accessoires (tir/coup → réveil). */
async function buildGlbArenaVisuals(ctx: Ctx, map: LoadedMap) {
  const spec = map.def.glbArena;
  if (!spec) return;
  const res = await loadGlbArena(ctx, spec, map.group, () => current === map);
  for (const pc of res.pieces) {
    const propSpec: PropSpec = {
      id: pc.id, kind: 'knockable', pos: pc.pos, build: { kind: 'procedural', shape: 'giantFallback' },
      collider: { type: 'box', hx: pc.size / 2, hy: pc.size / 2, hz: pc.size / 2 },
      triggerRadius: Math.max(0.9, pc.size * 0.55), impulse: pc.kind === 'break' ? 3.2 : pc.mass > 30 ? 2.4 : 3.6,
    };
    const runtime: PropRuntime = {
      id: pc.id, spec: propSpec, kind: 'knockable', holder: pc.holder, body: pc.body, colliderHandle: pc.collider.handle,
      worldPos: new THREE.Vector3(pc.pos[0], pc.pos[1], pc.pos[2]), dead: false, cooldownUntil: 0, launchIdx: 0, sync: pc.sync,
    };
    if (pc.breakApart) runtime.onBreak = (dir) => breakGlbPiece(ctx, map, runtime, pc, dir);
    map.props.set(pc.id, runtime);
    map.triggerByCollider.set(pc.collider.handle, pc.id);
    map.groundColliders.add(pc.collider.handle);
    (map.glbPieces ??= new Map()).set(pc.id, pc);
  }
  map.glbBatches = res.batches;
  map.glbStats = res.stats;
}

/** Casse d'une racine `break_` : ses morceaux deviennent des corps dynamiques ; ils restent là où ils tombent jusqu'à la fin du combat (la map est neuve au combat suivant). */
function breakGlbPiece(ctx: Ctx, map: LoadedMap, root: PropRuntime, pc: GlbPiece, dir: THREE.Vector3) {
  const parts = pc.breakApart?.(dir) ?? [];
  map.props.delete(root.id);                           // le corps de la racine n'existe plus (retiré de Rapier) : plus de suivi, plus de retrait au changement de map
  map.triggerByCollider.delete(pc.collider.handle);
  for (const part of parts) {
    const spec: PropSpec = { id: part.id, kind: 'knockable', pos: part.pos, build: { kind: 'procedural', shape: 'giantFallback' }, collider: { type: 'box', hx: 0.1, hy: 0.1, hz: 0.1 } };
    map.props.set(part.id, {
      id: part.id, spec, kind: 'knockable', holder: part.holder, body: part.body, colliderHandle: part.collider.handle,
      worldPos: new THREE.Vector3(part.pos[0], part.pos[1], part.pos[2]), dead: true, cooldownUntil: 0, launchIdx: 0, sync: part.sync,
    });
    map.groundColliders.add(part.collider.handle);
    (map.glbPieces ??= new Map()).set(part.id, part);
    // Un morceau égaré (sous le sol, hors de la salle) retourne à sa pose cassée du fichier.
    if (part.rest) {
      const rest = part.rest;
      ctx.loop.later(4, () => {
        if (current !== map) return;
        const t = part.body.translation();
        if (t.y < -0.5 || Math.hypot(t.x, t.z) > 40) {
          part.body.setTranslation({ x: rest.pos.x, y: rest.pos.y, z: rest.pos.z }, true);
          part.body.setRotation({ x: rest.quat.x, y: rest.quat.y, z: rest.quat.z, w: rest.quat.w }, true);
          part.body.setLinvel({ x: 0, y: 0, z: 0 }, true); part.body.setAngvel({ x: 0, y: 0, z: 0 }, true);
        }
      });
    }
  }
}

async function buildVisuals(ctx: Ctx, map: LoadedMap) {
  await buildGlbArenaVisuals(ctx, map);
  await buildTileVisuals(map);
  await buildGroundVisuals(map);
  await buildPlatformVisuals(map);
  await buildPropVisuals(map);
  for (const b of [...map.def.backdrop, ...dressing(map.def.id)]) await buildBackdrop(map, b); // + habillage LDECOR
  if (map.def.id === 'archipel') await buildCatapult(map);
  else if (map.def.id === 'galion') buildSea(map);
  else if (map.def.id === 'cuisine') buildSponge(map);
  else if (map.def.id === 'underground') addTaggedPropColliders(ctx, map);
  void ctx;
}

// Les accessoires marqués dans les GLB des arènes ont un collider fixe au départ.
// Au premier tir, le corps physique et son visuel bougent ensemble jusqu'à la fin de la manche.
function addTaggedPropColliders(ctx: Ctx, map: LoadedMap) {
  const arena = map.group.getObjectByName('arena');
  if (!arena) return;
  const R = ctx.physics.RAPIER;
  const box = new THREE.Box3(); const c = new THREE.Vector3(); const s = new THREE.Vector3();
  const taggedName = /^(phys|break|move)_/;
  arena.updateMatrixWorld(true);
  const candidates: { object: THREE.Object3D; kind: GymSetPieceRuntime['kind'] }[] = [];
  arena.traverse((o) => {
    const match = taggedName.exec(o.name);
    if (!match) return;
    // Certains exports répètent le tag sur les meshes enfants d'un EMPTY déjà tagué : un seul
    // corps doit couvrir tout le groupe, sinon les colliders se superposent et les pièces se séparent.
    let parent = o.parent;
    while (parent && parent !== arena) {
      if (taggedName.test(parent.name)) return;
      parent = parent.parent;
    }
    candidates.push({ object: o, kind: match[1] as GymSetPieceRuntime['kind'] });
  });
  for (const { object: o, kind } of candidates) {
    box.setFromObject(o, true);
    if (box.isEmpty()) continue;
    box.getCenter(c); box.getSize(s);
    const mass = Math.max(0.1, Number(o.userData.mass) || 10);
    const shape = String(o.userData.collider || 'box').toLowerCase();
    let hull: RAPIER.ColliderDesc | null = null;
    if (shape === 'convex') {
      const points: number[] = [];
      const vertex = new THREE.Vector3();
      o.traverse((child) => {
        const mesh = child as THREE.Mesh;
        if (!mesh.isMesh) return;
        const position = mesh.geometry.getAttribute('position');
        if (!position) return;
        const stride = Math.max(1, Math.ceil(position.count / 256));
        for (let i = 0; i < position.count; i += stride) {
          vertex.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld).sub(c);
          points.push(vertex.x, vertex.y, vertex.z);
        }
      });
      if (points.length >= 12) hull = R.ColliderDesc.convexHull(new Float32Array(points));
    }
    const desc = hull ?? (shape === 'sphere'
      ? R.ColliderDesc.ball(Math.max(0.05, Math.max(s.x, s.y, s.z) / 2))
      : shape === 'cylinder'
        ? R.ColliderDesc.cylinder(Math.max(0.05, s.y / 2), Math.max(0.05, Math.max(s.x, s.z) / 2))
        : R.ColliderDesc.cuboid(Math.max(0.05, s.x / 2), Math.max(0.05, s.y / 2), Math.max(0.05, s.z / 2)));
    const body = makeBody(ctx, [c.x, c.y, c.z]);
    const col = ctx.physics.world.createCollider(desc.setFriction(0.8), body);
    map.groundColliders.add(col.handle);
    const holder = new THREE.Group();
    holder.position.copy(c);
    map.group.attach(holder);
    holder.attach(o);
    const id = `${map.def.id}:${o.name}`;
    map.gymSetPieces.set(id, { id, kind, holder, body, collider: col, mass, activated: false });
    map.triggerByCollider.set(col.handle, id);
  }
}

function activateGymSetPiece(ctx: Ctx, map: LoadedMap, piece: GymSetPieceRuntime, direction: Vector3Like) {
  if (piece.activated) return;
  piece.activated = true;
  map.triggerByCollider.delete(piece.collider.handle);
  piece.body.setBodyType(ctx.physics.RAPIER.RigidBodyType.Dynamic, true);
  piece.body.setLinearDamping(0.35);
  piece.body.setAngularDamping(1.1);
  piece.collider.setMass(piece.mass);
  const kick = piece.kind === 'break' ? 3.2 : 2.4;
  piece.body.setLinvel({ x: direction.x * kick, y: piece.kind === 'break' ? 2.6 : 1.2, z: direction.z * kick }, true);
  piece.body.setAngvel({ x: direction.z * 2, y: direction.x * 1.2, z: -direction.x * 2 }, true);
  ctx.bus.emit('prop:triggered', { propId: piece.id, kind: piece.kind });
}

// ---------------------------------------------------------------------------
// Archipel : la catapulte, hors du plateau, tire sur l'anneau condamné.
// ---------------------------------------------------------------------------
async function buildCatapult(map: LoadedMap) {
  const spot = map.def.catapult;
  if (!spot) return;
  const root = await buildVisual(spot.build, map, map.backGrade, false);
  root.position.set(spot.pos[0], spot.pos[1], spot.pos[2]);
  root.rotation.y = spot.yaw ?? 0;
  applyScale(root, spot.scale);
  map.group.add(root);
  excludeFromOcclusion(root);
  map.catapult = {
    root,
    turret: root.getObjectByName('catapult_turret_blue') ?? null,
    arm: root.getObjectByName('catapult_arm_blue') ?? null,
  };
  // Munition préconstruite, gardée cachée dans la map : la préchauffe compile ses shaders (latk-*, voir
  // core/preload.ts) et le 1er tir la montre telle quelle — avant, elle était jetée puis reconstruite au tir,
  // et son programme se compilait en plein combat (~240 ms de gel au premier anneau, fiche #28).
  if (map.def.catapultAmmo) {
    const ammo = await buildVisual(map.def.catapultAmmo, map, {}, true);
    applyScale(ammo, 7);
    ammo.name = 'latk-munition-catapulte';
    ammo.visible = false;
    excludeFromOcclusion(ammo);
    map.group.add(ammo);
    map.catapultAmmoObj = ammo;
  }
}

function aimCatapultAt(map: LoadedMap, target: THREE.Vector3) {
  const c = map.catapult;
  if (!c) return;
  const from = c.root.getWorldPosition(new THREE.Vector3());
  const yaw = Math.atan2(target.x - from.x, target.z - from.z);
  c.root.rotation.y = yaw;
}

async function fireCatapult(ctx: Ctx, map: LoadedMap, target: THREE.Vector3): Promise<void> {
  const c = map.catapult;
  const from = c ? c.root.getWorldPosition(new THREE.Vector3()).add(new THREE.Vector3(0, 9, 0)) : target.clone().add(new THREE.Vector3(-20, 18, -25));
  const arm = c?.arm;
  if (arm) void ctx.loop.tween(0.25, (k) => { arm.rotation.x = -k * 1.4; }).then(() => ctx.loop.tween(0.8, (k) => { arm.rotation.x = -1.4 * (1 - k); }));
  let boulder = map.catapultAmmoObj;
  if (!boulder) {
    boulder = await buildVisual(map.def.catapultAmmo ?? { kind: 'procedural', shape: 'giantFallback', size: [0.9, 0, 0] }, map, {}, true);
    applyScale(boulder, map.def.catapultAmmo ? 7 : 1);
    map.group.add(boulder);
  }
  boulder.visible = true;
  boulder.rotation.set(0, 0, 0);
  const dur = 1.05;
  const peak = 4;
  await ctx.loop.tween(dur, (k) => {
    boulder.position.set(
      from.x + (target.x - from.x) * k,
      from.y + (target.y - from.y) * k + Math.sin(k * Math.PI) * peak,
      from.z + (target.z - from.z) * k,
    );
    boulder.rotation.x += 0.2;
  });
  boulder.visible = false;
  boulder.position.set(0, 0, 0);
}

// ---------------------------------------------------------------------------
// Galion : mer découpée autour de la coque (rondes d'écume), gîte du pont.
// ---------------------------------------------------------------------------
const seaTime = { value: 0 };
function buildSea(map: LoadedMap) {
  const tk = galionTokens();
  // LMAP3 : mer 3D limitée à un disque autour du navire, bord fondu : au-delà, c'est la mer peinte (LSKY).
  const seaR = PLATEAU.merRayon;
  const geo = new THREE.PlaneGeometry(seaR * 2.2, seaR * 2.2, 56, 56).rotateX(-Math.PI / 2);
  const mat = new THREE.MeshStandardMaterial({ color: tk.palette.accent, roughness: 0.4, metalness: 0, flatShading: true });
  const amp = tk.mer.houle * 4; // houle de tempête (m)
  const foam = new THREE.Color(tk.mer.ecume);
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = seaTime;
    shader.uniforms.uFoam = { value: foam };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
uniform float uTime;
varying float vWave;
varying vec2 vSeaXZ;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        {
          vec3 p = position;
          float h = sin(p.x * 0.16 + uTime * 1.1) * 0.9 + sin(p.z * 0.21 - uTime * 0.8) * 0.7 + sin((p.x + p.z) * 0.09 + uTime * 0.55) * 0.8;
          vWave = h / 2.4;
          vSeaXZ = p.xz;
          transformed.y += h * ${amp.toFixed(3)} * 0.45;
        }`);
    // Crêtes d'écume : plus la vague est haute, plus elle blanchit.
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
uniform vec3 uFoam;
varying float vWave;
varying vec2 vSeaXZ;`)
      .replace('#include <color_fragment>', `#include <color_fragment>
  diffuseColor.rgb = mix(diffuseColor.rgb, uFoam, smoothstep(0.62, 1.0, vWave) * 0.8);
  diffuseColor.a *= 1.0 - smoothstep(${(seaR * 0.7).toFixed(1)}, ${seaR.toFixed(1)}, length(vSeaXZ));`);
  mat.transparent = true;
  mat.depthWrite = false;
  };
  const sea = new THREE.Mesh(geo, mat);
  sea.position.y = map.def.seaY ?? -3;
  sea.receiveShadow = true;
  map.group.add(sea);
  excludeFromOcclusion(sea);
  map.sea.push(sea);
}

// ---------------------------------------------------------------------------
// Cuisine : éponge géante qui balaie une bande annoncée.
// ---------------------------------------------------------------------------
function buildSponge(map: LoadedMap) {
  const tk = cuisineTokens();
  const g = new THREE.Group();
  void tk;
  const foam = new THREE.Mesh(new RoundedBoxGeometry(2.6, 1.3, 3.2, 4, 0.35), flatMat(PLATEAU.eponge.mousse, {}, 0.95).clone());
  (foam.material as THREE.MeshStandardMaterial).flatShading = false;
  foam.position.y = 0.65;
  applySurface(foam, { detail: 'pierre', space: 'local' }); // mousse alvéolée
  const scrub = new THREE.Mesh(new RoundedBoxGeometry(2.6, 0.45, 3.2, 3, 0.12), flatMat(PLATEAU.eponge.grattoir, {}, 0.9).clone());
  (scrub.material as THREE.MeshStandardMaterial).flatShading = false;
  scrub.position.y = 1.5;
  applySurface(scrub, { detail: 'herbe', space: 'local' });
  g.add(foam, scrub);
  g.visible = false;
  map.group.add(g);
  map.sponge = g;
}


function setHazard(map: LoadedMap, mesh: THREE.Mesh | null) {
  if (map.hazard) { map.hazard.removeFromParent(); map.hazard.geometry.dispose(); }
  map.hazard = mesh;
  if (mesh) { map.group.add(mesh); excludeFromOcclusion(mesh); }
}

function ringHazard(map: LoadedMap, ring: number): THREE.Mesh | null {
  const geos: THREE.BufferGeometry[] = [];
  for (const t of map.tiles) {
    if (t.fallen || t.ring !== ring) continue;
    const g = new THREE.CircleGeometry(HEX_R * 0.97, 6).rotateX(-Math.PI / 2).rotateY(Math.PI / 6);
    g.translate(t.pos[0], t.pos[1] + 0.03, t.pos[2]);
    geos.push(g.toNonIndexed());
  }
  if (!geos.length) return null;
  const merged = mergeGeometries(geos);
  if (!merged) return null;
  worldStripeUVs(merged);
  const mesh = new THREE.Mesh(merged, hazardMaterial());
  mesh.renderOrder = 2;
  return mesh;
}

function updateHazardBlink(ctx: Ctx, map: LoadedMap) {
  if (!map.hazard) return;
  const k = 0.5 + 0.5 * Math.sin(ctx.loop.realTime * Math.PI * 2 * BLINK_HZ);
  (map.hazard.material as THREE.MeshBasicMaterial).opacity = BLINK_MIN + (0.9 - BLINK_MIN) * k;
}

// ---------------------------------------------------------------------------
// Tirs : trajectoire simulée -> accessoires déclenchés (au plus 3 par tir).
// ---------------------------------------------------------------------------
function triggerProp(ctx: Ctx, map: LoadedMap, prop: PropRuntime) {
  if (prop.dead || ctx.loop.time < prop.cooldownUntil) return;
  const R = ctx.physics.RAPIER;
  switch (prop.kind) {
    case 'explosive': {
      prop.dead = true;
      map.groundColliders.delete(prop.colliderHandle);
      prop.body.setBodyType(R.RigidBodyType.Dynamic, true);
      prop.body.setLinvel({ x: 0, y: 7, z: 0 }, true);
      prop.body.setAngvel({ x: 3, y: 1, z: 2 }, true);
      const r = prop.spec.blastRadius ?? 3;
      for (const p of ctx.state.players) {
        const dx = p.pos[0] - prop.worldPos.x, dz = p.pos[2] - prop.worldPos.z;
        const d = Math.hypot(dx, dz);
        if (d > r) continue;
        const f = (prop.spec.impulse ?? 8) * (1 - (d / r) * 0.5);
        const n = d > 0.01 ? [dx / d, dz / d] : [1, 0];
        effect({ kind: 'push', player: p.id, vel: [n[0]! * f, 4.5, n[1]! * f] });
      }
      ctx.bus.emit('slowmo', { factor: 0.4, ms: 90 });
      ctx.bus.emit('prop:triggered', { propId: prop.id, kind: 'explosive' });
      break;
    }
    case 'knockable': {
      prop.dead = true;
      map.groundColliders.delete(prop.colliderHandle);
      if (prop.onBreak) {                                  // racine cassable : les morceaux partent, rien ne se réveille en bloc
        const d = new THREE.Vector3(ctx.state.players[0]!.pos[0] - prop.worldPos.x, 0, ctx.state.players[0]!.pos[2] - prop.worldPos.z);
        d.lengthSq() > 1e-4 ? d.normalize().negate() : d.set(1, 0, 0);
        prop.onBreak(d);
        ctx.bus.emit('prop:triggered', { propId: prop.id, kind: 'knockable' });
        break;
      }
      prop.body.setBodyType(R.RigidBodyType.Dynamic, true);
      const a = Math.random() * Math.PI * 2;
      const f = prop.spec.impulse ?? 5;
      prop.body.setLinvel({ x: Math.cos(a) * f, y: prop.spec.lieOnSide ? 0.5 : 2.5, z: Math.sin(a) * f }, true);
      ctx.bus.emit('prop:triggered', { propId: prop.id, kind: 'knockable' });
      break;
    }
    case 'cannon': {
      prop.cooldownUntil = ctx.loop.time + 1.6;
      fireCannon(ctx, map, prop);
      ctx.bus.emit('prop:triggered', { propId: prop.id, kind: 'cannon' });
      break;
    }
    default: break;
  }
}

function fireCannon(ctx: Ctx, map: LoadedMap, prop: PropRuntime) {
  const axis = prop.spec.cannonAxis ?? [1, 0, 0];
  const dir = new THREE.Vector3(axis[0], 0, axis[2]).normalize();
  const speed = 22;
  const start = prop.worldPos.clone().addScaledVector(dir, 1.4).add(new THREE.Vector3(0, 0.7, 0));
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(0.28, 12, 10), flatMat(rendu.contour.encre, {}, 0.4));
  mesh.castShadow = true;
  map.group.add(mesh);
  const R = ctx.physics.RAPIER;
  const body = ctx.physics.world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(start.x, start.y, start.z)
    .setLinvel(dir.x * speed, 0.5, dir.z * speed).setCcdEnabled(true).setGravityScale(0.15));
  ctx.physics.world.createCollider(R.ColliderDesc.ball(0.28).setDensity(3), body);
  map.transient.push({ mesh, body, expiresAt: ctx.loop.time + 2.5 });
  // Le boulet balaie son axe peint : qui s'y trouve est projeté dans le sens du tir.
  const range = prop.spec.cannonRange ?? 14;
  for (const p of ctx.state.players) {
    const rel = new THREE.Vector3(p.pos[0] - start.x, 0, p.pos[2] - start.z);
    const along = rel.dot(dir);
    const side = rel.clone().addScaledVector(dir, -along).length();
    if (along < 0 || along > range || side > 1.3) continue;
    ctx.loop.later(along / speed, () => effect({ kind: 'push', player: p.id, vel: [dir.x * 10, 4, dir.z * 10] }));
  }
}

function simulateProjectile(ctx: Ctx, map: LoadedMap, from: Vec3, vel: Vec3) {
  const R = ctx.physics.RAPIER;
  const world = ctx.physics.world;
  const pos = v3(from);
  const v = v3(vel);
  const already = new Set<string>();
  let triggered = 0;
  for (let t = 0; t < RAY_MAX_TIME && triggered < MAX_TRIGGERS_PER_SHOT; t += RAY_STEP) {
    const next = { x: pos.x + v.x * RAY_STEP, y: pos.y + v.y * RAY_STEP, z: pos.z + v.z * RAY_STEP };
    v.y -= GRAVITY * RAY_STEP;
    const dx = next.x - pos.x, dy = next.y - pos.y, dz = next.z - pos.z;
    const dist = Math.hypot(dx, dy, dz);
    if (dist > 1e-5) {
      const ray = new R.Ray(pos, { x: dx / dist, y: dy / dist, z: dz / dist });
      const hit = world.castRay(ray, dist, true, undefined, undefined, undefined, undefined, (c) => map.triggerByCollider.has(c.handle));
      if (hit) {
        const id = map.triggerByCollider.get(hit.collider.handle);
        const prop = id ? map.props.get(id) : undefined;
        const gymPiece = id ? map.gymSetPieces.get(id) : undefined;
        if (id && !already.has(id)) {
          already.add(id);
          if (prop) triggerProp(ctx, map, prop);
          else if (gymPiece) activateGymSetPiece(ctx, map, gymPiece, { x: dx / dist, y: dy / dist, z: dz / dist });
          triggered++;
        }
      }
    }
    pos.x = next.x; pos.y = next.y; pos.z = next.z;
    if (pos.y < map.def.voidY - 3) break;
  }
}

function proximityTrigger(ctx: Ctx, map: LoadedMap, pos: Vec3) {
  let n = 0;
  for (const prop of map.props.values()) {
    if (n >= MAX_TRIGGERS_PER_SHOT) break;
    if (prop.dead || prop.kind === 'decor' || prop.kind === 'launcher') continue;
    const r = prop.spec.triggerRadius ?? 1.5;
    const dx = prop.worldPos.x - pos[0], dz = prop.worldPos.z - pos[2];
    if (dx * dx + dz * dz <= r * r) { triggerProp(ctx, map, prop); n++; }
  }
}

// ---------------------------------------------------------------------------
// Dangers périodiques (map:warn -> un tour complet -> map:event) + mort subite
// ---------------------------------------------------------------------------
function outerRingTarget(map: LoadedMap, ring: number): THREE.Vector3 {
  // Point d'impact : la dalle de l'anneau la plus proche de la catapulte (on la voit arriver).
  const c = map.catapult?.root.position ?? new THREE.Vector3(0, 0, -30);
  let best: TileRuntime | null = null;
  let bestD = Infinity;
  for (const t of map.tiles) {
    if (t.fallen || t.ring !== ring) continue;
    const d = Math.hypot(t.pos[0] - c.x, t.pos[2] - c.z);
    if (d < bestD) { bestD = d; best = t; }
  }
  return best ? new THREE.Vector3(best.pos[0], best.pos[1], best.pos[2]) : new THREE.Vector3();
}

function handleWarn(ctx: Ctx, map: LoadedMap, kind: string) {
  if (kind === 'ring') {
    if (map.ringLevel < (map.def.minRing ?? 1)) return;
    setHazard(map, ringHazard(map, map.ringLevel));
    aimCatapultAt(map, outerRingTarget(map, map.ringLevel));
  } else if (kind === 'wave') {
    const b = map.def.waveBand;
    if (b) setHazard(map, hazardRect(b.center[0], b.center[2], b.size[0], b.size[1]));
  } else if (kind === 'sponge') {
    const b = map.def.spongeBand;
    if (!b) return;
    const idx = map.spongeBand ? (map.spongeBand.z === b.zs[0] ? 1 : 0) : 0;
    map.spongeBand = { z: b.zs[idx] ?? 0, dir: idx === 0 ? 1 : -1 };
    setHazard(map, hazardRect(b.centerX, map.spongeBand.z, b.length, b.width));
  } else if (kind === 'bridge') {
    const br = map.def.gymBridge;
    if (!br || !map.bridge) return;
    map.bridge.state = 'warn';
    map.bridge.t0 = ctx.loop.realTime;
    (map.bridge.lamp as THREE.PointLight).intensity = 4;
    // Seule la bande du vide sanitaire clignote, à l'intérieur du trou (sous le niveau du parquet).
    setHazard(map, hazardRect(0, -4.55, br.width, 1.9, -0.35));
  } else if (kind === 'suddendeath-drop') {
    spawnDropShadow(ctx, map);
  }
}

function handleEvent(ctx: Ctx, map: LoadedMap, kind: string) {
  if (kind === 'ring') void ringFall(ctx, map);
  else if (kind === 'wave') void waveTilt(ctx, map);
  else if (kind === 'sponge') void spongeSweep(ctx, map);
  else if (kind === 'bridge' && map.bridge && map.bridge.state === 'warn') {
    map.bridge.state = 'extend';
    map.bridge.t0 = ctx.loop.realTime;
    setHazard(map, null);
  }
  else if (kind === 'suddendeath-drop' && map.pendingDropXZ) void dropAt(ctx, map, map.pendingDropXZ[0], map.pendingDropXZ[1]);
}

/** Joueurs dont le sol vient de disparaître : ils tombent (effet « drop » côté gameplay). */
function dropPlayersOverVoid(map: LoadedMap) {
  if (!ctxRef) return;
  for (const p of ctxRef.state.players) {
    if (p.pos[1] > -0.5 && isOverVoid(p.pos)) effect({ kind: 'drop', player: p.id });
  }
  void map;
}

async function ringFall(ctx: Ctx, map: LoadedMap) {
  const ring = map.ringLevel;
  if (ring < (map.def.minRing ?? 1)) return;
  const target = outerRingTarget(map, ring);
  await fireCatapult(ctx, map, target);
  if (current !== map) return;
  setHazard(map, null);
  ctx.bus.emit('slowmo', { factor: 0.5, ms: 220 });
  ctx.bus.emit('prop:triggered', { propId: 'catapult', kind: 'ring' });
  // Cascade depuis le point d'impact : les dalles tombent l'une après l'autre autour de l'anneau.
  const doomed = map.tiles.filter((t) => !t.fallen && t.ring === ring)
    .map((t) => ({ t, d: Math.hypot(t.pos[0] - target.x, t.pos[2] - target.z) }))
    .sort((a, b) => a.d - b.d);
  doomed.forEach(({ t }, i) => ctx.loop.later(i * 0.045, () => { if (current === map) wakeTile(ctx, map, t); }));
  map.ringLevel = ring - 1;
  ctx.loop.later(doomed.length * 0.045 + 0.05, () => { if (current === map) dropPlayersOverVoid(map); });
  // Le socle rocheux suit : il se rétracte sous le nouvel anneau extérieur (aucune corniche sans collider).
  for (const { obj, spec } of map.shrinkers) {
    const from = obj.scale.x;
    const to = (spec.base + spec.perRing * map.ringLevel) / spec.modelApothem;
    void ctx.loop.tween(0.5, (k) => { const sc = from + (to - from) * k; obj.scale.x = sc; obj.scale.z = sc; });
  }
}

function wakeTile(ctx: Ctx, map: LoadedMap, t: TileRuntime) {
  if (t.fallen) return;
  t.fallen = true;
  t.body.setBodyType(ctx.physics.RAPIER.RigidBodyType.Dynamic, true);
  const out = Math.hypot(t.pos[0], t.pos[2]) || 1;
  t.body.setLinvel({ x: (t.pos[0] / out) * 1.2, y: -0.5, z: (t.pos[2] / out) * 1.2 }, true);
  t.body.setAngvel({ x: (Math.random() - 0.5) * 2.5, y: (Math.random() - 0.5) * 1.5, z: (Math.random() - 0.5) * 2.5 }, true);
  map.groundColliders.delete(t.colliderHandle);
}

async function waveTilt(ctx: Ctx, map: LoadedMap) {
  setHazard(map, null);
  const peak = THREE.MathUtils.degToRad(LOCAL_TOKENS.galion.tiltDeg);
  const dur = 2.6;
  let pushed = false;
  ctx.bus.emit('slowmo', { factor: 0.6, ms: 300 });
  await ctx.loop.tween(dur, (k) => {
    map.tilt = peak * Math.sin(k * Math.PI);
    if (!pushed && k > 0.12) {
      pushed = true;
      // Le pont penche vers la caméra (+Z) : tout le monde glisse d'environ 1,5 m vers le bord avant ;
      // seul qui est resté sur la bande qui clignotait passe par-dessus bord.
      for (const p of ctx.state.players) effect({ kind: 'push', player: p.id, vel: [0, 1.5, 2.9], hold: dur * 0.9 });
    }
  });
  map.tilt = 0;
}

async function spongeSweep(ctx: Ctx, map: LoadedMap) {
  const b = map.def.spongeBand;
  const band = map.spongeBand;
  const sponge = map.sponge;
  setHazard(map, null);
  if (!b || !band || !sponge) return;
  const half = b.length / 2 + 3;
  const x0 = b.centerX - band.dir * half;
  const x1 = b.centerX + band.dir * half;
  sponge.visible = true;
  const hit = new Set<PlayerId>();
  await ctx.loop.tween(1.3, (k) => {
    const x = x0 + (x1 - x0) * k;
    sponge.position.set(x, 0, band.z);
    for (const p of ctx.state.players) {
      if (hit.has(p.id)) continue;
      if (Math.abs(p.pos[0] - x) < 1.6 && Math.abs(p.pos[2] - band.z) < b.width / 2 + 0.3 && p.pos[1] > -0.5) {
        hit.add(p.id);
        effect({ kind: 'push', player: p.id, vel: [band.dir * 9, 3.5, (p.pos[2] >= band.z ? 1 : -1) * 1.5] });
      }
    }
  });
  sponge.visible = false;
}

function spawnDropShadow(ctx: Ctx, map: LoadedMap) {
  const r = map.def.arena.radius * 0.5 * Math.random();
  const a = Math.random() * Math.PI * 2;
  const x = map.def.arena.center[0] + Math.cos(a) * r;
  const z = map.def.arena.center[2] + Math.sin(a) * r;
  map.pendingDropXZ = [x, z];
  const shadow = new THREE.Mesh(new THREE.CircleGeometry(1.8, 24).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
    color: rendu.contour.encre, transparent: true, opacity: rendu.ombres.tache, depthWrite: false,
  }));
  shadow.position.set(x, 0.04, z);
  map.group.add(shadow);
  ctx.loop.later(1.7, () => shadow.removeFromParent());
}

async function dropAt(ctx: Ctx, map: LoadedMap, x: number, z: number) {
  let url: string | undefined;
  for (const p of ctx.state.players) for (const w of p.weapons) if (!url && w.stickerUrl) url = w.stickerUrl;
  let obj: THREE.Object3D;
  if (url) {
    const mod = await import('../sticker');
    obj = await mod.makeSticker(url, { height: 3 });
  } else {
    obj = buildProcedural({ kind: 'procedural', shape: 'giantFallback', size: [1.4, 0, 0] }, map.mapPalette, {});
  }
  obj.position.set(x, 14, z);
  map.group.add(obj);
  const R = ctx.physics.RAPIER;
  const body = ctx.physics.world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(x, 14, z).setCcdEnabled(true));
  ctx.physics.world.createCollider(R.ColliderDesc.ball(1.4).setDensity(4), body);
  map.transient.push({ mesh: obj, body, expiresAt: ctx.loop.time + 6 });
  await ctx.loop.wait(1.2);
  for (const p of ctx.state.players) {
    const dx = p.pos[0] - x, dz = p.pos[2] - z;
    const d = Math.hypot(dx, dz);
    if (d < 3.2) effect({ kind: 'push', player: p.id, vel: [(d > 0.01 ? dx / d : 1) * 8, 5, (d > 0.01 ? dz / d : 0) * 8] });
  }
  ctx.bus.emit('prop:triggered', { propId: 'suddendeath-drop', kind: 'suddendeath-drop' });
  ctx.bus.emit('slowmo', { factor: 0.35, ms: 260 });
}

// ---------------------------------------------------------------------------
// Chargement / déchargement
// ---------------------------------------------------------------------------
function unloadMap(ctx: Ctx) {
  if (!current) return;
  const world = ctx.physics.world;
  const bodies = new Set<RAPIER.RigidBody>();
  for (const t of current.tiles) bodies.add(t.body);
  for (const p of current.props.values()) bodies.add(p.body);
  for (const tr of current.transient) bodies.add(tr.body);
  for (const pf of current.platforms) { const b = pf.collider.parent(); if (b) bodies.add(b); }
  world.forEachCollider((c) => { if (current!.groundColliders.has(c.handle)) { const b = c.parent(); if (b) bodies.add(b); } });
  if (current.deckBody) bodies.add(current.deckBody);
  for (const b of bodies) world.removeRigidBody(b);
  if (current.def.glbArena) current.group.traverse((o) => { (o as THREE.Mesh).geometry?.dispose?.(); });
  ctx.three.scene.remove(current.group);
  current = null;
}

// LPERF3 : promesse de la construction (async) la plus récente, exposée pour que le rideau de chargement
// (src/ui/loading/match.ts) attende la fin RÉELLE (catapulte de l'archipel, décor tardif) avant de compiler les
// shaders. `waitSceneStable` seul (comptage de meshes) pouvait déclarer la scène stable entre deux étapes de
// `buildVisuals`, pendant un plateau de 100-200 ms où la pièce suivante n'avait pas encore commencé à charger :
// compileScene tournait alors sur une scène incomplète, et la pièce manquante compilait son shader en plein combat.
let mapLoaded: Promise<void> = Promise.resolve();

/** Résolue (jamais rejetée) quand `buildVisuals` de la map la plus récemment demandée est terminée. */
export function whenMapLoaded(): Promise<void> {
  return mapLoaded;
}

function loadMap(ctx: Ctx, mapId: MapId) {
  unloadMap(ctx);
  applySky(ctx.three.scene, mapId); // LSKY : panorama de la map (libère le précédent)
  const def = pickBuilder(mapId)();
  const tk = tokensFor(mapId);
  const group = new THREE.Group();
  group.name = `map-${mapId}`;
  const deckGroup = new THREE.Group();
  deckGroup.name = 'map-deck';
  group.add(deckGroup);
  ctx.three.scene.add(group);
  const map: LoadedMap = {
    def, group, deckGroup, deckBody: null, mapPalette: tk.palette,
    backGrade: { saturation: tk.decor.saturation, tint: tk.decor.teinte },
    tileMesh: null, tiles: [], props: new Map(), gymSetPieces: new Map(), triggerByCollider: new Map(), groundColliders: new Set(),
    platforms: [], transient: [], ringLevel: Math.max(0, ...def.tiles.map((t) => t.ring)), hazard: null, tilt: 0,
    catapult: null, catapultAmmoObj: null, sponge: null, spongeBand: null, sea: [], pendingDropXZ: null, shrinkers: [], bridge: null,
  };
  current = map;
  buildPhysics(ctx, map);        // 1. synchrone : le vide est ouvert dès le premier tour
  removeFallbackGround(ctx);
  ctx.loop.later(0.05, () => removeFallbackGround(ctx));
  const spawns = getSpawnPoints();
  if (spawns) { ctx.state.players[0].pos = [...spawns[0]]; ctx.state.players[1].pos = [...spawns[1]]; }
  const built = buildVisuals(ctx, map); // 2. asynchrone
  mapLoaded = built.catch((e) => { console.warn('[maps] buildVisuals', e); });
  return built;
}

// ---------------------------------------------------------------------------
// Boucle par image
// ---------------------------------------------------------------------------
const m4 = new THREE.Matrix4();
const quat = new THREE.Quaternion();
const vec = new THREE.Vector3();
const ONE = new THREE.Vector3(1, 1, 1);

function updateOneWay(ctx: Ctx, map: LoadedMap) {
  for (const pf of map.platforms) {
    const { top, halfX, halfZ } = pf.spec;
    let support = false;
    for (const p of ctx.state.players) {
      const [x, y, z] = p.pos;
      const inside = Math.abs(x - top[0]) <= halfX + ONEWAY_MARGIN && Math.abs(z - top[2]) <= halfZ + ONEWAY_MARGIN;
      const above = pf.above[p.id] ? y >= top[1] - ONEWAY_EXIT : y >= top[1] + ONEWAY_ENTER;
      pf.above[p.id] = above;
      if (inside && above) support = true;
    }
    if (pf.collider.isEnabled() !== support) pf.collider.setEnabled(support);
  }
}

function tick(ctx: Ctx, dt: number) {
  const map = current;
  if (!map) return;

  if (map.tileMesh) {
    let dirty = false;
    for (const t of map.tiles) {
      if (!t.fallen) continue;
      const tr = t.body.translation();
      const rot = t.body.rotation();
      vec.set(tr.x, tr.y, tr.z);
      quat.set(rot.x, rot.y, rot.z, rot.w);
      m4.compose(vec, quat, ONE);
      map.tileMesh.setMatrixAt(t.index, m4);
      dirty = true;
    }
    if (dirty) map.tileMesh.instanceMatrix.needsUpdate = true;
  }

  for (const prop of map.props.values()) {
    if (prop.body.isDynamic()) {
      const tr = prop.body.translation();
      const rot = prop.body.rotation();
      prop.holder.position.set(tr.x, tr.y, tr.z);
      prop.holder.quaternion.set(rot.x, rot.y, rot.z, rot.w);
      prop.worldPos.set(tr.x, tr.y, tr.z);
      if (prop.holder.parent !== map.group) map.group.attach(prop.holder);
      prop.sync?.();
    }
    if (prop.kind === 'launcher' && ctx.loop.time >= prop.cooldownUntil) {
      for (const p of ctx.state.players) {
        const d = Math.hypot(p.pos[0] - prop.worldPos.x, p.pos[2] - prop.worldPos.z);
        if (d > (prop.spec.triggerRadius ?? 1.2) || Math.abs(p.pos[1] - prop.worldPos.y) > 1.2) continue;
        const targets = prop.spec.launchTargets ?? [];
        const target = targets[prop.launchIdx++ % Math.max(1, targets.length)] ?? [prop.worldPos.x, 0, prop.worldPos.z];
        const { vel, T } = launcherVelocity(p.pos, target, prop.spec.launchLandSpeed ?? LAUNCHER_LAND_SPEED);
        effect({ kind: 'push', player: p.id, vel });
        prop.cooldownUntil = ctx.loop.time + T + 0.8;
        ctx.bus.emit('prop:triggered', { propId: prop.id, kind: 'launcher' });
        break;
      }
    }
  }

  for (const piece of map.gymSetPieces.values()) {
    if (!piece.activated) continue;
    const tr = piece.body.translation();
    const rot = piece.body.rotation();
    piece.holder.position.set(tr.x, tr.y, tr.z);
    piece.holder.quaternion.set(rot.x, rot.y, rot.z, rot.w);
  }

  for (let i = map.transient.length - 1; i >= 0; i--) {
    const tr = map.transient[i]!;
    const t = tr.body.translation();
    tr.mesh.position.set(t.x, t.y, t.z);
    if (ctx.loop.time >= tr.expiresAt) {
      ctx.physics.world.removeRigidBody(tr.body);
      tr.mesh.removeFromParent();
      map.transient.splice(i, 1);
    }
  }

  updateOneWay(ctx, map);
  updateHazardBlink(ctx, map);

  if (map.def.id === 'gym' && map.bridge) {
    // Gradin-pont : coulisse cinématique vers le ring, s'y verrouille, puis rentre. Poussée douce sur
    // quiconque se trouve dans sa trajectoire (jamais de coincement : la poussée est latérale).
    const br = map.def.gymBridge!;
    const b = map.bridge;
    const t = ctx.loop.realTime; // le pont suit l'horloge réelle (comme le clignotant), pas le temps de jeu
    const zOf = (s: 'extend' | 'retract', k: number) => s === 'extend' ? br.fromZ + (br.toZ - br.fromZ) * k : br.toZ + (br.fromZ - br.toZ) * k;
    if (b.state === 'extend' || b.state === 'retract') {
      const dur = b.state === 'extend' ? br.extendS : br.retractS;
      const k = Math.min(1, (t - b.t0) / dur);
      const z = zOf(b.state, k);
      b.body.setNextKinematicTranslation({ x: 0, y: br.y - 0.15, z });
      b.root.position.z = z;
      // Poussée : qui est dans la trajectoire de la lame est hissé DESSUS (véloce vers le haut +
      // déplacement avant) — jamais écrasé, jamais poussé vers le vide.
      if (b.state === 'extend') {
        const lead = z + br.depth / 2;
        for (const p of ctx.state.players) {
          if (Math.abs(p.pos[0]) > br.width / 2 || p.pos[1] > br.y + 1.4) continue;
          if (p.pos[2] > z - br.depth / 2 && p.pos[2] < lead + 0.6) effect({ kind: 'push', player: p.id, vel: [0, 3.4, (br.toZ - br.fromZ) / br.extendS] });
        }
      }
      if (k >= 1) { b.state = b.state === 'extend' ? 'hold' : 'idle'; b.t0 = t; }
    } else if (b.state === 'hold' && t - b.t0 >= br.holdS) {
      b.state = 'retract';
      b.t0 = t;
    }
    // Gyrophare : allumé pendant l'alerte et la manœuvre, éteint au repos (null tant que les visuels
    // ne sont pas encore construits, ex. juste après un nouveau match).
    if (b.lamp) (b.lamp as THREE.PointLight).intensity = b.state !== 'idle' ? 2.5 + 1.5 * Math.sin(t * 9) : 0;
  }

  if (map.def.id === 'galion') {
    // Gîte : roulis autour de l'axe long (X), le pont descend côté caméra (+Z).
    map.deckGroup.rotation.x = map.tilt;
    if (map.deckBody && deckTiltApplied.get(map) !== map.tilt) {
      deckTiltApplied.set(map, map.tilt);
      const q = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), map.tilt);
      map.deckBody.setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }, true);
    }
    seaTime.value = ctx.loop.time;
  }
  void dt;
}

// ---------------------------------------------------------------------------
// API publique du moteur (index.ts / api.ts / map-events)
// ---------------------------------------------------------------------------
export function currentMapId(): MapId | null { return current?.def.id ?? null; }
export function currentMapDef(): MapDef | null { return current?.def ?? null; }

export function getSpawnPoints(): [Vec3, Vec3] | null {
  if (!current) return null;
  return [current.def.spawns[0].pos, current.def.spawns[1].pos];
}

export function getCrateSpots(): Vec3[] { return current?.def.crateSpots ?? []; }

/** Centre, rayon et point de réapparition du plateau (cadrage, zones d'éjection, respawn). */
export function getArenaBounds(): { center: Vec3; radius: number; respawn: Vec3; voidY: number } | null {
  if (!current) return null;
  return { center: current.def.arena.center, radius: current.def.arena.radius, respawn: current.def.respawn, voidY: current.def.voidY };
}

/** Vrai si ce collider est une plateforme traversable (corps : userData.oneWay, userData.topY). */
export function isOneWayCollider(c: RAPIER.Collider): boolean {
  return (c.parent()?.userData as { oneWay?: boolean } | undefined)?.oneWay === true;
}

export function isOverVoid(pos: Vec3): boolean {
  if (!current || !ctxRef) return true;
  const R = ctxRef.physics.RAPIER;
  const map = current;
  const ray = new R.Ray({ x: pos[0], y: pos[1] + 0.5, z: pos[2] }, { x: 0, y: -1, z: 0 });
  const hit = ctxRef.physics.world.castRay(ray, 6, true, undefined, undefined, undefined, undefined,
    (c) => map.groundColliders.has(c.handle) && c.isEnabled());
  return !hit;
}

/** Dernière gîte appliquée au collider du pont (LMAP4 : on ne le fait pivoter que si l'angle change). */
const deckTiltApplied = new WeakMap<LoadedMap, number>();

export function __getMapRuntime(): any { return current; }

export async function install(ctx: Ctx): Promise<void> {
  ctxRef = ctx;
  installPropAnim(ctx);
  ctx.bus.on('match:start', ({ mapId }) => { void loadMap(ctx, mapId); });
  ctx.bus.on('projectile:spawn', ({ from, vel }) => { if (current) simulateProjectile(ctx, current, from, vel); });
  ctx.bus.on('hit', ({ pos }) => { if (current) proximityTrigger(ctx, current, pos); });
  ctx.bus.on('map:warn', ({ kind, mapId }) => { if (current && current.def.id === mapId) handleWarn(ctx, current, kind); });
  ctx.bus.on('map:event', ({ kind, mapId }) => { if (current && current.def.id === mapId) handleEvent(ctx, current, kind); });
  ctx.loop.addSystem('maps', (dt) => tick(ctx, dt), 200);
  window.__mapTest = (mapId: MapId) => { void loadMap(ctx, mapId); };
  window.__gymBridge = () => current?.bridge ? { state: current.bridge.state, z: current.bridge.root?.position.z } : null;
  window.__gymProp = (id: string) => current?.props.get(id) ? { x: current.props.get(id)!.worldPos.x, y: current.props.get(id)!.worldPos.y, z: current.props.get(id)!.worldPos.z, dead: current.props.get(id)!.dead } : null;
  window.__gymHit = (id: string) => { const pr = current?.props.get(id); if (pr && ctxRef) triggerProp(ctxRef, current!, pr); };
  window.__gymWarn = () => { if (ctxRef && current) handleWarn(ctxRef, current, 'bridge'); };
  window.__gymGo = () => { if (ctxRef && current) handleEvent(ctxRef, current, 'bridge'); };
  window.__mapFx = (e: PlayerEffect) => effect(e); // tests : poussée / chute scriptées
  // tests : réveille un accessoire du décor (comme un coup) et lui donne une vitesse (m/s)
  window.__mapKick = (id, vx, vy, vz) => {
    const p = current?.props.get(id);
    if (!p || !ctxRef || !current) return false;
    triggerProp(ctxRef, current, p);
    p.body.setLinvel({ x: vx, y: vy, z: vz }, true);
    return true;
  };
  window.__mapProps = () => (current ? [...current.props.values()].map((p) => { const t = p.body.translation(); return { id: p.id, x: +t.x.toFixed(3), y: +t.y.toFixed(3), z: +t.z.toFixed(3), dyn: p.body.isDynamic() }; }) : []);
  window.__mapPiece = (id) => current?.glbPieces?.get(id)?.debug?.() ?? null;
  window.__mapBatches = () => (current?.glbBatches ?? []).map((b) => { let v = 0; for (let i = 0; i < b.instanceCount; i++) if (b.getVisibleAt(i)) v++; return { name: b.name, instances: b.instanceCount, visible: v }; });
  window.__mapInfo = () => (current ? { id: current.def.id, loaded: current.def.glbArena ? !!current.glbStats : true, glb: current.glbStats ?? null, props: current.props.size } : null);
}

declare global { interface Window { __mapPiece?: (id: string) => { parts: number; hiddenOnBreak: { batch: string; visible: boolean }[]; broken: boolean } | null; __mapBatches?: () => { name: string; instances: number; visible: number }[]; __mapKick?: (id: string, vx: number, vy: number, vz: number) => boolean; __mapProps?: () => { id: string; x: number; y: number; z: number; dyn: boolean }[]; __mapInfo?: () => { id: MapId; loaded: boolean; glb: { statics: number; merged: number; pieces: number; decorPieces: number } | null; props: number } | null; __mapTest?: (mapId: MapId) => void; __mapFx?: (e: PlayerEffect) => void; __gymBridge?: () => { state: string; z?: number } | null; __gymProp?: (id: string) => { x: number; y: number; z: number; dead: boolean } | null; __gymHit?: (id: string) => void; __gymWarn?: () => void; __gymGo?: () => void } }
