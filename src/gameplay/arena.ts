// Géométrie de l'arène, lue par rayons Rapier (aucune dépendance au format des maps, que le lot LMAP2
// refait en parallèle) : centre, hauteur du plateau, rayon, sol sous un point, bord le plus proche.
// Un « sol » = tout collider solide qui n'est ni un joueur ni un capteur (sensor).
import type * as RAPIER from '@dimforge/rapier3d-compat';
import type { Ctx, Vec3 } from '../core/types';
import { getArenaBounds, getSpawnPoints } from '../scene/maps/api';
import { BLAST_SIDE_MARGIN, BLAST_TOP } from './tuning';

export interface ArenaInfo {
  center: Vec3;
  /** Hauteur du dessus du plateau principal. */
  top: number;
  /** Distance horizontale max du centre à du sol (toutes directions). */
  radius: number;
  /** Point de réapparition au sol (la map le donne ; sinon le centre). */
  respawn: Vec3;
}

let cached: ArenaInfo | null = null;
let cachedAtTurn = -1;

/** Filtre des rayons « sol » : ni joueur, ni capteur, ni collider désactivé (plateforme traversable vide). */
export function isGroundCollider(c: RAPIER.Collider): boolean {
  if (c.isSensor() || !c.isEnabled()) return false;
  if (isFallingDebris(c)) return false;
  const data = c.parent()?.userData as { kind?: string } | undefined;
  return data?.kind !== 'player';
}

/** Débris en chute libre (dalle de l'Archipel qui tombe, lot LJUMP) : ce n'est plus un sol. Sinon le perso
 * « surfe » la dalle jusqu'au vide au lieu de tomber (et de pouvoir sauter ou se rattraper au bord). */
export function isFallingDebris(c: RAPIER.Collider): boolean {
  const body = c.parent();
  return !!body && body.isDynamic() && body.linvel().y < -1;
}

// Débris qui tombent, relevés AVANT le contrôleur de personnage : pendant `computeColliderMovement`, Rapier tient
// les corps et toute lecture d'un corps dans le filtre lève « recursive use of an object » (une exception par
// collider testé, des dizaines de Mo/s de déchets). Le filtre du contrôleur ne lit donc que cette liste.
const fallingColliders = new Set<number>();
let fallingAt = -1;

/** Relit la liste (une fois par image : les vitesses ne changent qu'au pas physique). Hors contrôleur seulement. */
export function refreshFallingDebris(ctx: Ctx): void {
  if (fallingAt === ctx.loop.realTime) return;
  fallingAt = ctx.loop.realTime;
  fallingColliders.clear();
  // Un corps endormi a une vitesse nulle : les corps actifs suffisent.
  ctx.physics.world.forEachActiveRigidBody((b) => {
    if (!b.isDynamic() || b.linvel().y >= -1) return;
    for (let i = 0, n = b.numColliders(); i < n; i++) fallingColliders.add(b.collider(i).handle);
  });
}

/** Comme `isFallingDebris`, sans toucher au corps : sûr dans le filtre du contrôleur (après `refreshFallingDebris`). */
export function isListedFallingDebris(c: RAPIER.Collider): boolean {
  return fallingColliders.has(c.handle);
}

let groundRay: RAPIER.Ray | null = null;
/** Rayon vertical réutilisé (rayons « sol » : plusieurs dizaines par image). */
export function downRay(ctx: Ctx, x: number, y: number, z: number): RAPIER.Ray {
  const ray = groundRay ??= new ctx.physics.RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: -1, z: 0 });
  ray.origin.x = x; ray.origin.y = y; ray.origin.z = z;
  ray.dir.x = 0; ray.dir.y = -1; ray.dir.z = 0;
  return ray;
}

/** Hauteur du sol sous `point` (rayon vers le bas sur `maxDist` m), ou null s'il n'y a que du vide. */
export function groundYBelow(ctx: Ctx, point: Vec3, maxDist: number): number | null {
  const { world } = ctx.physics;
  const ray = downRay(ctx, point[0], point[1], point[2]);
  const hit = world.castRay(ray, maxDist, true, undefined, undefined, undefined, undefined, isGroundCollider);
  return hit ? point[1] - hit.timeOfImpact : null;
}

function spawnCenter(): { center: Vec3; y: number } | null {
  const spawns = getSpawnPoints();
  if (!spawns) return null;
  const [a, b] = spawns;
  return { center: [(a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2], y: (a[1] + b[1]) / 2 };
}

/** Centre, hauteur du plateau, rayon et réapparition : donnés par la map (lot LMAP2, `getArenaBounds`) ;
 * à défaut, mesurés par rayons (16 directions, pas de 0,5 m, jusqu'à 30 m). */
export function measureArena(ctx: Ctx): ArenaInfo {
  const b = getArenaBounds();
  if (b) {
    const ground = groundYBelow(ctx, [b.respawn[0], b.respawn[1] + 3, b.respawn[2]], 6);
    const top = ground ?? b.respawn[1];
    cached = { center: [b.center[0], top, b.center[2]], top, radius: b.radius, respawn: [b.respawn[0], top, b.respawn[2]] };
    cachedAtTurn = ctx.state.turn;
    return cached;
  }
  const sc = spawnCenter();
  const center: Vec3 = sc ? [sc.center[0], 0, sc.center[2]] : [0, 0, 0];
  const probeTop = 30;
  const topAtCenter = groundYBelow(ctx, [center[0], probeTop, center[2]], 60);
  const top = topAtCenter ?? sc?.y ?? 0;
  center[1] = top;
  let radius = 0;
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * Math.PI * 2;
    const dx = Math.cos(a), dz = Math.sin(a);
    for (let r = 0.5; r <= 30; r += 0.5) {
      const y = groundYBelow(ctx, [center[0] + dx * r, top + 1.5, center[2] + dz * r], 4);
      if (y != null && y > top - 2.5) radius = Math.max(radius, r);
    }
  }
  if (radius < 4) radius = 9; // map pas encore chargée : valeur d'une arène moyenne
  cached = { center, top, radius, respawn: [center[0], top, center[2]] };
  cachedAtTurn = ctx.state.turn;
  return cached;
}

/** Mesure mise en cache par tour (le rayon change quand l'anneau extérieur de l'Archipel tombe). */
export function getArena(ctx: Ctx): ArenaInfo {
  if (!cached || cachedAtTurn !== ctx.state.turn) return measureArena(ctx);
  return cached;
}

export function invalidateArena(): void {
  cached = null;
}

export type BlastSide = 'side' | 'top' | 'bottom';

/** Zone d'explosion atteinte ? (bas : RINGOUT_Y est testé par l'appelant avec la vraie hauteur des pieds). */
export function blastZoneHit(arena: ArenaInfo, pos: Vec3, ringoutY: number): BlastSide | null {
  if (pos[1] < ringoutY) return 'bottom';
  if (pos[1] > arena.top + BLAST_TOP) return 'top';
  const d = Math.hypot(pos[0] - arena.center[0], pos[2] - arena.center[2]);
  if (d > arena.radius + BLAST_SIDE_MARGIN) return 'side';
  return null;
}

/** Bord le plus proche en marchant de `pos` vers le centre (pas de 0,25 m) : premier point avec du sol
 * au niveau du plateau. Renvoie ce point (y = dessus du sol) et la direction vers l'intérieur, ou null. */
export function findLedge(ctx: Ctx, pos: Vec3, maxDist: number): { edge: Vec3; inward: Vec3; dist: number } | null {
  const arena = getArena(ctx);
  let dx = arena.center[0] - pos[0];
  let dz = arena.center[2] - pos[2];
  const len = Math.hypot(dx, dz);
  if (len < 1e-3) return null;
  dx /= len; dz /= len;
  for (let d = 0.1; d <= maxDist; d += 0.25) {
    const q: Vec3 = [pos[0] + dx * d, 0, pos[2] + dz * d];
    const y = groundYBelow(ctx, [q[0], arena.top + 1.2, q[2]], 2.4);
    if (y != null) return { edge: [q[0], y, q[2]], inward: [dx, 0, dz], dist: d };
  }
  return null;
}
