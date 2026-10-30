// Arène décrite par un .glb (piscine, fiche #13). Le fichier sort de Blender (tools/maps-blender/pool_export.py) avec des objets
// nommés `static_` / `phys_` / `break_` / `move_` et, sur les accessoires, des extras `collider` (box, cylinder, convex, sphere),
// `mass` et `friction`. Ce module :
//  - convertit les matériaux (encre = noir plat qui garde le culling des faces arrière, émissifs = MeshBasicMaterial, le reste = Standard) ;
//  - FUSIONNE tout le décor fixe par matériau et par zone (proche / lointain) : quelques appels de dessin, pas un par objet ;
//  - donne un corps Rapier (fixe, réveillé par un tir) à chaque accessoire dont le centre est dans le rectangle jouable.
// Le sol et les murs ne viennent PAS du fichier : ils sont dans la MapDef (cotes), prêts dès le premier tour.
import * as THREE from 'three';
import type RAPIER from '@dimforge/rapier3d-compat';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Ctx, Vec3 } from '../../core/types';
import { excludeFromOcclusion } from '../registry';
import { patchCutaway } from '../camera/cutaway';
import { loadGltf } from './loader';
import type { GlbArenaSpec } from './types';

/** Gain des émissifs (la feuille encode l'intensité relative de chaque lampe : la plus forte vaut 1). */
const GLOW_GAIN = 1.0;
const ANISOTROPY = 4;
/** Zone « proche » : le sol jouable, le grillage, les gradins et les arbres du bord ; au-delà, décor lointain. */
const NEAR_X = 24;
const NEAR_Z = 17;
const TAGGED = /^(phys|break|move)_/;

export interface GlbPiece {
  id: string;
  kind: 'phys' | 'break' | 'move';
  holder: THREE.Group;
  body: RAPIER.RigidBody;
  collider: RAPIER.Collider;
  pos: Vec3;
  /** Plus grande dimension (m) : règle le rayon où un coup le réveille. */
  size: number;
  mass: number;
  /** Arène à pièces groupées (`batchPieces`) : recopie la pose de `holder` dans les instances du BatchedMesh ; à appeler après chaque mise à jour du corps. */
  sync?: () => void;
  /** Racine `break_` à morceaux : retire sa collision d'objet entier, cache ce qui disparaît à la casse et rend les morceaux (corps dynamiques, déjà lancés). */
  breakApart?: (dir: THREE.Vector3) => GlbPiece[];
  /** Mesure : morceaux, instances cachées à la casse et leur visibilité courante. */
  /** Pose cassée finale d'un morceau (monde) : le moteur y ramène un morceau égaré (tombé sous le sol, projeté hors de la salle). */
  rest?: { pos: THREE.Vector3; quat: THREE.Quaternion };
  debug?: () => { parts: number; hiddenOnBreak: { batch: string; visible: boolean }[]; broken: boolean };
}

export interface GlbArenaResult {
  pieces: GlbPiece[];
  stats: { statics: number; merged: number; pieces: number; decorPieces: number; batched?: number };
  /** Arène à pièces groupées : un BatchedMesh par matériau (tous les accessoires, intacts ou cassés). */
  batches?: THREE.BatchedMesh[];
}

/** Géométrie d'un morceau de pièce, cuite dans le repère rigide de la pièce (position + orientation du nœud, échelle comprise dans les sommets). */
interface PendInst { key: string; mat: THREE.Material; mode: Mode; cast: boolean; geo: THREE.BufferGeometry; bm?: THREE.BatchedMesh; id: number; hideOnBreak: boolean }

type Mode = 'ink' | 'glow' | 'sky' | 'decal' | 'lit';

function modeOf(m: THREE.Material): Mode {
  const name = m.name;
  if (name === 'M_ink') return 'ink';
  if (name === 'M_sky') return 'sky';
  if (name === 'M_glow' || name.startsWith('M_glow_')) return 'glow';
  if (name === 'M_decals' || name === 'M_dd') return 'decal';
  return 'lit';
}

// Clé = NOM du matériau : le chargeur peut en produire deux copies (l'une avec vertexColors quand un maillage porte COLOR_0), qui doivent fusionner ensemble.
const converted = new Map<string, { mat: THREE.Material; mode: Mode }>();
let cutawayOn = false;

function convert(src: THREE.Material): { mat: THREE.Material; mode: Mode } {
  const hit = converted.get(src.name);
  if (hit) return hit;
  const s = src as THREE.MeshStandardMaterial;
  const mode = modeOf(src);
  let mat: THREE.Material;
  const tex = (t: THREE.Texture | null) => { if (t) t.anisotropy = ANISOTROPY; return t; };
  if (mode === 'ink') {
    // Coque inversée du contour : seul l'envers de la coque se voit (culling des faces avant, comme dans Blender).
    mat = new THREE.MeshBasicMaterial({ color: s.color.clone(), side: s.side });
  } else if (mode === 'sky') {
    const b = new THREE.MeshBasicMaterial({ map: tex(s.emissiveMap), side: THREE.DoubleSide, fog: false, toneMapped: false, depthWrite: false });
    mat = b;
  } else if (mode === 'glow') {
    // Deux sources d'émissifs : une feuille d'images (piscine : `emissiveMap`) ou la couleur cuite dans COLOR_0 (gymnase : force relative, gain en extras `gain`).
    const gain = Number(s.userData?.gain);
    const b = new THREE.MeshBasicMaterial({ map: tex(s.emissiveMap), side: s.side, vertexColors: !s.emissiveMap });
    b.color.setScalar(Number.isFinite(gain) && gain > 0 ? gain : GLOW_GAIN);
    mat = b;
  } else {
    const l = new THREE.MeshStandardMaterial({ map: tex(s.map), roughness: 0.92, metalness: 0, side: s.side });
    // Feuilles à trous (cases peintes sans fond) : un seuil, jamais de fondu (tri, surdessin, et on fusionne par matériau).
    if (s.transparent || s.alphaTest > 0) { l.alphaTest = 0.5; l.transparent = false; l.depthWrite = true; }
    if (mode === 'decal') { l.polygonOffset = true; l.polygonOffsetFactor = -2; l.polygonOffsetUnits = -2; }
    mat = l;
  }
  mat.name = src.name;
  if (cutawayOn && mode !== 'sky') patchCutaway(mat);
  const out = { mat, mode };
  converted.set(src.name, out);
  return out;
}

/** Repère rigide (position + orientation, sans échelle) d'un nœud et sa boîte locale. */
function localFrame(node: THREE.Object3D): { p: THREE.Vector3; q: THREE.Quaternion; box: THREE.Box3; points: number[] } {
  node.updateWorldMatrix(true, true);
  const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  node.matrixWorld.decompose(p, q, sc);
  const rigid = new THREE.Matrix4().compose(p, q, new THREE.Vector3(1, 1, 1));
  const inv = rigid.clone().invert();
  const box = new THREE.Box3();
  const points: number[] = [];
  const v = new THREE.Vector3();
  node.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh || (m.material as THREE.Material).name === 'M_ink') return;     // le contour ne compte pas dans la forme
    const pos = m.geometry.getAttribute('position');
    const mw = m.matrixWorld.clone().premultiply(inv);
    const stride = Math.max(1, Math.ceil(pos.count / 400));
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mw);
      box.expandByPoint(v);
      if (i % stride === 0) points.push(v.x, v.y, v.z);
    }
  });
  return { p, q, box, points };
}

function colliderFor(R: typeof RAPIER, shape: string, box: THREE.Box3, points: number[], shrink = 1): RAPIER.ColliderDesc {
  const c = box.getCenter(new THREE.Vector3());
  const s = box.getSize(new THREE.Vector3());
  const hx = Math.max(0.03, s.x / 2 * shrink), hy = Math.max(0.03, s.y / 2 * shrink), hz = Math.max(0.03, s.z / 2 * shrink);
  let desc: RAPIER.ColliderDesc | null = null;
  if (shape === 'convex' && points.length >= 12) {
    desc = R.ColliderDesc.convexHull(new Float32Array(points));
    if (desc) return desc;                       // les points sont déjà dans le repère du corps
  }
  if (shape === 'sphere') desc = R.ColliderDesc.ball(Math.max(hx, hy, hz));
  else if (shape === 'cylinder') desc = R.ColliderDesc.cylinder(hy, Math.max(hx, hz));
  else desc = R.ColliderDesc.cuboid(hx, hy, hz);
  return desc.setTranslation(c.x, c.y, c.z);
}

const ONE = new THREE.Vector3(1, 1, 1);

/** Géométrie d'un maillage du fichier, cuite dans le repère `inv` (inverse du repère rigide d'une pièce) ; seuls position, normale, uv (et color pour les émissifs) restent, toujours indexée. */
function bakeGeometry(m: THREE.Mesh, inv: THREE.Matrix4, glow: boolean): THREE.BufferGeometry {
  const geo = m.geometry.clone();
  for (const k of Object.keys(geo.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv' && !(k === 'color' && glow)) geo.deleteAttribute(k);
  if (!geo.getAttribute('uv')) geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(geo.getAttribute('position').count * 2), 2));
  if (!geo.getAttribute('normal')) geo.computeVertexNormals();
  if (!geo.index) {
    const n = geo.getAttribute('position').count;
    const idx = new Uint32Array(n); for (let i = 0; i < n; i++) idx[i] = i;
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
  }
  geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld));
  return geo;
}

/** Charge le .glb de l'arène : visuels fusionnés dans `group`, un corps Rapier par accessoire jouable. */
export async function loadGlbArena(ctx: Ctx, spec: GlbArenaSpec, group: THREE.Group, isCurrent: () => boolean): Promise<GlbArenaResult> {
  cutawayOn = !!spec.cutaway;
  converted.clear();
  const tag = spec.url.split('/').pop()!.replace(/\.glb$/, '');
  const gltf = await loadGltf(spec.url);
  if (!isCurrent()) return { pieces: [], stats: { statics: 0, merged: 0, pieces: 0, decorPieces: 0 } };
  const root = gltf.scene.clone(true);   // copie de travail : le cache du chargeur reste intact pour le match suivant
  root.updateMatrixWorld(true);
  const R = ctx.physics.RAPIER;
  const b = spec.playBounds;

  // 1. Accessoires étiquetés : on les repère d'abord (le nœud entier forme UNE pièce).
  const tagged: THREE.Object3D[] = [];
  root.traverse((o) => {
    if (!TAGGED.test(o.name)) return;
    for (let p = o.parent; p && p !== root; p = p.parent) if (TAGGED.test(p.name)) return;
    tagged.push(o);
  });

  // 2. Matériaux convertis pour TOUT le fichier (une seule fois).
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    const conv = (x: THREE.Material) => convert(x).mat;
    m.material = Array.isArray(m.material) ? m.material.map(conv) : conv(m.material);
  });

  const pieces: GlbPiece[] = [];
  let decorPieces = 0;
  const taggedSet = new Set(tagged);

  // --- Pièces groupées (`spec.batchPieces`) : tous les accessoires vivent dans quelques BatchedMesh (un par matériau) au lieu d'un maillage par pièce et par matériau.
  const pend: PendInst[] = [];
  const consumed = new Set<THREE.Object3D>();
  const afterBatches: (() => void)[] = [];
  /** Maillages d'un nœud, cuits dans le repère rigide `inv` ; `skip` écarte des sous-arbres (morceaux d'une racine cassable). */
  const collect = (node: THREE.Object3D, inv: THREE.Matrix4, skip: (o: THREE.Object3D) => boolean, hideRoot?: THREE.Object3D): PendInst[] => {
    const out: PendInst[] = [];
    const cacheName = hideRoot ? String(hideRoot.userData.cache_si_casse ?? '') : '';
    const walk = (o: THREE.Object3D) => {
      if (skip(o)) return;
      const m = o as THREE.Mesh;
      if (m.isMesh && !Array.isArray(m.material)) {
        const mat = m.material as THREE.Material;
        const mode = modeOf(mat);
        let hide = false;
        if (hideRoot) for (let a: THREE.Object3D | null = o; a && a !== hideRoot.parent; a = a.parent) if (a.userData.visible_si_casse === 0 || (cacheName && a.name === cacheName)) hide = true;
        const inst: PendInst = { key: `${mat.name}`, mat, mode, cast: mode === 'lit', geo: bakeGeometry(m, inv, mode === 'glow'), id: -1, hideOnBreak: hide };
        out.push(inst); pend.push(inst); consumed.add(o);
      }
      for (const c of o.children) walk(c);
    };
    walk(node);
    return out;
  };
  const rigidInv = (p: THREE.Vector3, q: THREE.Quaternion) => new THREE.Matrix4().compose(p, q, ONE).invert();
  const bodyDesc = (node: THREE.Object3D, box: THREE.Box3, points: number[], mass: number, shrink = 1) => {
    const ex = node.userData as { collider?: string; friction?: number };
    const desc = colliderFor(R, String(ex.collider ?? 'box').toLowerCase(), box, points, shrink)
      .setMass(mass).setFriction(Number.isFinite(Number(ex.friction)) && ex.friction !== undefined ? Number(ex.friction) : 0.7).setRestitution(0.08);
    if (ex.friction !== undefined && Number(ex.friction) < 0.3) desc.setFrictionCombineRule(R.CoefficientCombineRule.Min);
    return desc;
  };
  /** holder sans enfant (le moteur écrit sa pose) : sync() recopie cette pose dans les instances. */
  const mkSync = (holder: THREE.Group, insts: PendInst[]) => () => {
    holder.updateMatrix();
    for (const i of insts) i.bm?.setMatrixAt(i.id, holder.matrix);
  };
  const addBatchedPiece = (node: THREE.Object3D, kind: GlbPiece['kind'], p: THREE.Vector3, q: THREE.Quaternion, box: THREE.Box3, points: number[], mass: number) => {
    const world = ctx.physics.world;
    const sz = box.getSize(new THREE.Vector3());
    const size = Math.max(sz.x, sz.y, sz.z);
    const partNodes = node.children.filter((c) => c.name.startsWith(`${node.name}_p`) && /_p\d+$/.test(c.name));
    const body = world.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(p.x, p.y, p.z).setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }));
    body.setLinearDamping(0.25); body.setAngularDamping(0.8);
    const collider = world.createCollider(bodyDesc(node, box, points, mass), body);
    const holder = new THREE.Group();
    holder.name = `piece-${node.name}`;
    holder.position.copy(p); holder.quaternion.copy(q);
    group.add(holder);
    const piece: GlbPiece = { id: `${tag}:${node.name}`, kind, holder, body, collider, pos: [p.x, p.y, p.z], size, mass };
    if (partNodes.length === 0) {
      const insts = collect(node, rigidInv(p, q), () => false);
      piece.sync = mkSync(holder, insts);
      afterBatches.push(piece.sync);
      pieces.push(piece);
      return;
    }
    // Racine cassable (lot J) : morceaux `break_<nom>_pN` (mass, collider box, pose cassée `casse_pos` / `casse_quat` dans le repère de la racine) ; le tapis reste en place.
    const partSet = new Set(partNodes);
    const rootInsts = collect(node, rigidInv(p, q), (o) => partSet.has(o), node);
    interface Part { node: THREE.Object3D; holder: THREE.Group; insts: PendInst[]; box: THREE.Box3; points: number[]; p: THREE.Vector3; q: THREE.Quaternion; mass: number; rest?: { pos: THREE.Vector3; quat: THREE.Quaternion } }
    const parts: Part[] = [];
    for (const pn of partNodes) {
      if (Number(pn.userData.tapis) === 1) { rootInsts.push(...collect(pn, rigidInv(p, q), () => false)); continue; }
      const fr = localFrame(pn);
      let rest: Part['rest'];
      const cp = pn.userData.casse_pos as number[] | undefined, cq = pn.userData.casse_quat as number[] | undefined;
      if (cp && cq) {
        node.updateWorldMatrix(true, false);
        const rm = new THREE.Matrix4().multiplyMatrices(node.matrixWorld, new THREE.Matrix4().compose(new THREE.Vector3(cp[0], cp[1], cp[2]), new THREE.Quaternion(cq[0], cq[1], cq[2], cq[3]), ONE));
        const rp = new THREE.Vector3(), rq = new THREE.Quaternion(); rm.decompose(rp, rq, new THREE.Vector3());
        rest = { pos: rp, quat: rq };
      }
      const h = new THREE.Group(); h.name = `piece-${pn.name}`; h.position.copy(fr.p); h.quaternion.copy(fr.q);
      parts.push({ node: pn, holder: h, insts: collect(pn, rigidInv(fr.p, fr.q), () => false), box: fr.box, points: fr.points, p: fr.p, q: fr.q, mass: Math.max(0.1, Number(pn.userData.mass) || 1), rest });
    }
    const rootSync = mkSync(holder, rootInsts);
    const partSync = parts.map((pt) => mkSync(pt.holder, pt.insts));
    piece.sync = () => { rootSync(); partSync.forEach((f) => f()); };
    let broken = false;
    const rootCenter = box.getCenter(new THREE.Vector3()).applyQuaternion(q).add(p);
    piece.breakApart = (dir) => {
      if (broken) return [];
      broken = true;
      world.removeRigidBody(body);                      // la collision de l'objet entier disparaît avec son corps
      for (const i of rootInsts) if (i.hideOnBreak) i.bm?.setVisibleAt(i.id, false);
      const out: GlbPiece[] = [];
      for (let k = 0; k < parts.length; k++) {
        const pt = parts[k]!;
        const c = pt.box.getCenter(new THREE.Vector3()).applyQuaternion(pt.q).add(pt.p);
        const away = new THREE.Vector3(c.x - rootCenter.x, 0, c.z - rootCenter.z);
        if (away.lengthSq() < 1e-4) away.set(Math.cos(k * 2.4), 0, Math.sin(k * 2.4));
        away.normalize();
        const sp = 1.4 + 0.6 * (k % 3);
        const pb = world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(pt.p.x, pt.p.y, pt.p.z).setRotation({ x: pt.q.x, y: pt.q.y, z: pt.q.z, w: pt.q.w })
          .setLinearDamping(0.25).setAngularDamping(0.8).setLinvel(away.x * sp + dir.x * 2.5, 1.6 + 0.5 * (k % 3), away.z * sp + dir.z * 2.5)
          .setAngvel({ x: Math.sin(k * 1.7) * 4, y: Math.cos(k * 2.3) * 3, z: Math.sin(k * 3.1) * 4 }));
        const pc = world.createCollider(bodyDesc(pt.node, pt.box, pt.points, pt.mass, 0.9), pb);
        const bs = pt.box.getSize(new THREE.Vector3());
        group.add(pt.holder);
        out.push({ id: `${tag}:${pt.node.name}`, kind: 'break', holder: pt.holder, body: pb, collider: pc, pos: [pt.p.x, pt.p.y, pt.p.z], size: Math.max(bs.x, bs.y, bs.z), mass: pt.mass, sync: partSync[k]!, rest: pt.rest });
      }
      return out;
    };
    piece.debug = () => ({ parts: parts.length, hiddenOnBreak: rootInsts.filter((i) => i.hideOnBreak).map((i) => ({ batch: i.bm?.name ?? '', visible: i.bm ? i.bm.getVisibleAt(i.id) : false })), broken });
    afterBatches.push(piece.sync);
    pieces.push(piece);
  };
  for (const node of tagged) {
    const kind = TAGGED.exec(node.name)![1] as GlbPiece['kind'];
    const { p, q, box, points } = localFrame(node);
    const ex = node.userData as { collider?: string; mass?: number; friction?: number };
    const inside = p.x >= b.minX && p.x <= b.maxX && p.z >= b.minZ && p.z <= b.maxZ;
    // Hors du rectangle jouable (décor lointain) ou collider `none` (gradins du gymnase : marches fixes dans la MapDef) : reste visuel, rejoint les fixes.
    if (!inside || String(ex.collider ?? 'box').toLowerCase() === 'none') {
      taggedSet.delete(node); decorPieces++;
      continue;
    }
    const mass = Math.max(0.1, Number(ex.mass) || 10);
    if (spec.batchPieces) { addBatchedPiece(node, kind, p, q, box, points, mass); continue; }
    const desc = colliderFor(R, String(ex.collider ?? 'box').toLowerCase(), box, points)
      .setMass(mass).setFriction(Number.isFinite(Number(ex.friction)) && ex.friction !== undefined ? Number(ex.friction) : 0.7).setRestitution(0.08);
    // Roulettes (chariots) : frottement explicite faible ; sans règle « minimum », Rapier fait la moyenne avec le carrelage (0,8) et le chariot ne glisse plus jamais.
    if (ex.friction !== undefined && Number(ex.friction) < 0.3) desc.setFrictionCombineRule(R.CoefficientCombineRule.Min);
    const body = ctx.physics.world.createRigidBody(R.RigidBodyDesc.fixed().setTranslation(p.x, p.y, p.z).setRotation({ x: q.x, y: q.y, z: q.z, w: q.w }));
    body.setLinearDamping(0.25); body.setAngularDamping(0.8);
    const collider = ctx.physics.world.createCollider(desc, body);
    const holder = new THREE.Group();
    holder.name = `piece-${node.name}`;
    holder.position.copy(p); holder.quaternion.copy(q);
    group.add(holder);
    node.removeFromParent();
    node.position.set(0, 0, 0); node.quaternion.identity();
    holder.add(node);
    node.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh) { const mode = modeOf(m.material as THREE.Material); m.castShadow = mode === 'lit'; m.receiveShadow = mode === 'lit'; if (spec.cutaway) excludeFromOcclusion(m); } });
    const sz = box.getSize(new THREE.Vector3());
    pieces.push({ id: `${tag}:${node.name}`, kind, holder, body, collider, pos: [p.x, p.y, p.z], size: Math.max(sz.x, sz.y, sz.z), mass });
  }

  // 3. Décor fixe : tout le reste, fusionné par (matériau, zone). Les accessoires hors du rectangle jouable en font partie.
  const buckets = new Map<string, { mat: THREE.Material; mode: Mode; near: boolean; cast: boolean; geos: THREE.BufferGeometry[] }>();
  let statics = 0;
  const live = new Set<THREE.Object3D>();
  for (const pc of pieces) live.add(pc.holder);
  root.updateMatrixWorld(true);
  root.traverse((o) => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    if (consumed.has(o)) return;
    for (let p: THREE.Object3D | null = o; p; p = p.parent) if (live.has(p)) return;
    const mats = Array.isArray(m.material) ? m.material : [m.material];
    if (mats.length !== 1) return;
    const mat = mats[0] as THREE.Material;
    const geo = m.geometry.clone();
    const keepColor = (Array.isArray(m.material) ? m.material[0] : m.material) as THREE.Material;
    for (const k of Object.keys(geo.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv' && !(k === 'color' && modeOf(keepColor) === 'glow')) geo.deleteAttribute(k);
    if (!geo.getAttribute('uv')) geo.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(geo.getAttribute('position').count * 2), 2));
    if (!geo.getAttribute('normal')) geo.computeVertexNormals();
    geo.applyMatrix4(m.matrixWorld);
    geo.computeBoundingBox();
    const c = geo.boundingBox!.getCenter(new THREE.Vector3());
    const near = Math.abs(c.x) <= NEAR_X && Math.abs(c.z) <= NEAR_Z && c.y < 40;
    const mode = modeOf(mat);
    // Ombres : par défaut tout le décor proche en projette ; avec `shadowOnlyTagged`, seuls les nœuds marqués `shadow` (extras) le font
    // (gymnase : le ring ; ni la charpente, ni les murs, ni les gradins : la passe d'ombres ne redessine plus toute la salle).
    let tagged = !spec.shadowOnlyTagged;
    if (spec.shadowOnlyTagged) for (let p: THREE.Object3D | null = o; p && !tagged; p = p.parent) if (p.userData?.shadow) tagged = true;
    const key = `${mat.name}|${near ? 'n' : 'f'}|${tagged ? 'c' : 'x'}`;
    let bk = buckets.get(key);
    if (!bk) { bk = { mat, mode, near, cast: tagged, geos: [] }; buckets.set(key, bk); }
    bk.geos.push(geo);
    statics++;
  });
  let merged = 0;
  for (const bk of buckets.values()) {
    // Les index mélangés (certains indexés, d'autres non) ne se fusionnent pas : tout passe en indexé.
    const norm = bk.geos.map((g) => {
      if (g.index) return g;
      const n = g.getAttribute('position').count;
      const idx = new Uint32Array(n); for (let i = 0; i < n; i++) idx[i] = i;
      g.setIndex(new THREE.BufferAttribute(idx, 1)); return g;
    });
    const geo = mergeGeometries(norm, false);
    if (!geo) continue;
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, bk.mat);
    mesh.name = `${tag}-${bk.mat.name}-${bk.near ? 'proche' : 'loin'}${bk.cast ? '' : '-sans-ombre'}`;
    const lit = bk.mode === 'lit' || bk.mode === 'decal';
    mesh.receiveShadow = bk.near && lit;
    mesh.castShadow = bk.near && bk.cast && bk.mode === 'lit';
    mesh.userData.lointain = !bk.near;           // palier graphique bas : caché (quality.ts)
    if (bk.mode === 'sky') { mesh.renderOrder = -1000; mesh.frustumCulled = false; }
    mesh.raycast = () => {};
    excludeFromOcclusion(mesh);
    group.add(mesh);
    merged++;
  }
  for (const bk of buckets.values()) for (const g of bk.geos) g.dispose();

  // 4. BatchedMesh : une par matériau pour toutes les pièces (intactes, cassables, mobiles).
  const batches: THREE.BatchedMesh[] = [];
  const groups = new Map<string, PendInst[]>();
  for (const pi of pend) { const l = groups.get(pi.key); if (l) l.push(pi); else groups.set(pi.key, [pi]); }
  for (const [key, list] of groups) {
    let nV = 0, nI = 0;
    for (const pi of list) { nV += pi.geo.getAttribute('position').count; nI += pi.geo.index!.count; }
    const bm = new THREE.BatchedMesh(list.length, nV, nI, list[0]!.mat);
    const lit = list[0]!.mode === 'lit' || list[0]!.mode === 'decal';
    bm.name = `${tag}-pieces-${key}`;
    bm.sortObjects = false; bm.perObjectFrustumCulled = false; bm.frustumCulled = false;
    bm.castShadow = list[0]!.mode === 'lit'; bm.receiveShadow = lit;
    bm.raycast = () => {};
    for (const pi of list) { pi.id = bm.addInstance(bm.addGeometry(pi.geo)); pi.bm = bm; pi.geo.dispose(); }
    if (spec.cutaway) excludeFromOcclusion(bm);
    group.add(bm);
    batches.push(bm);
  }
  for (const f of afterBatches) f();
  return { pieces, batches, stats: { statics, merged, pieces: pieces.length, decorPieces, batched: batches.length } };
}
