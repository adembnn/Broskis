// L'objet scanné, prêt à poser dans la scène : sticker 3D du lot LS (mis en cache par image, forme et matière),
// sinon silhouette de secours tout de suite, remplacée par le vrai sticker dès qu'il est prêt. Chaque instance a
// ses propres matériaux (lueur de charge, mèche qui clignote) ; les géométries sont partagées.
// DA « vinyle gonflé » (plan/recherche/DA-objets-scannes.md, banc LBENCH) : l'épaisseur ne dépend PAS de la physique
// (facteur 1 pour tous : la physique décide du poids, du rebond et de la taille, jamais de l'épaisseur ; l'étirer
// faisait des briques et des objets doublés). Bombé, tranche et rugosité viennent du module sticker, selon la forme
// et la matière de l'objet.
import * as THREE from 'three';
import type { Weapon } from '../../core/types';
import { makeFallbackSticker, makeSticker } from '../sticker';
import { lookOf } from './physics';
import { SquashSpring } from './spring';
import { WEAPON_FX } from './tokens';
import { defaultGrip, gripOf, gripOffset, nodeGripNormalized, type V3 } from './grip';
import { loadGltf } from '../gltf-cache';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { rendu } from '../../art/tokens.js';
import { addOutline, createToonMaterial } from '../../../reference/bagarre-de-taverne/toon-kit.js';

// Modèle 3D optimisé (`Weapon.model3d`, noeud `grip`, fiches #30/#31) : toon + contour d'encre maison, même look
// que les persos. Le gabarit toonifié est préchargé à l'init ; chaque exemplaire (main, vol, mur) se clone
// immédiatement depuis le gabarit prêt — jamais de silhouette de secours pour ces armes.
function toonifyGlb(root: THREE.Object3D): void {
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh || mesh.name === 'grip' || mesh.userData.isOutline) return;
    const src = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
    const tex = (src as THREE.MeshStandardMaterial)?.map ?? null;
    if (tex) tex.colorSpace = THREE.SRGBColorSpace;
    mesh.material = createToonMaterial('#ffffff', { map: tex, steps: rendu.paliers.heros });
    addOutline(mesh, rendu.contour.epaisseur.prop, rendu.contour.encre);
  });
}

interface GlbTemplate { root: THREE.Group; animations: THREE.AnimationClip[] }
const glbTemplates = new Map<string, Promise<GlbTemplate>>();
const glbReady = new Map<string, GlbTemplate>();
function glbTemplate(glb: string): Promise<GlbTemplate> {
  let p = glbTemplates.get(glb);
  if (!p) {
    p = loadGltf(glb).then((g) => {
      const c = g.scene.clone(true) as THREE.Group;
      toonifyGlb(c);
      const tpl = { root: c, animations: g.animations ?? [] };
      glbReady.set(glb, tpl);
      return tpl;
    });
    glbTemplates.set(glb, p);
    p.catch(() => { if (glbTemplates.get(glb) === p) glbTemplates.delete(glb); });
  }
  return p;
}
/** Clone un gabarit glb : SkeletonUtils si le modèle est skinné (clips valides), clone simple sinon. */
function cloneGlb(tpl: GlbTemplate): THREE.Object3D {
  let skinned = false;
  tpl.root.traverse((o) => { if ((o as THREE.SkinnedMesh).isSkinnedMesh) skinned = true; });
  return (skinned ? SkeletonUtils.clone(tpl.root) : tpl.root.clone(true)) as THREE.Object3D;
}

const templates = new Map<string, Promise<THREE.Group>>();

/** Sticker de référence (plus grande dimension = 1) d'une image, pour une forme et une matière ; un seul calcul. */
function template(url: string, weapon: Weapon): Promise<THREE.Group> {
  const { shape, material } = lookOf(weapon);
  const cle = `${shape}|${material}|${url}`;
  let p = templates.get(cle);
  if (!p) {
    p = makeSticker(url, { height: 1, forme: shape, matiere: material });
    templates.set(cle, p);
    p.catch(() => templates.delete(cle));
  }
  return p;
}

/**
 * Prépare à l'avance le sticker 3D d'une arme (détourage, contour, volume : plusieurs centaines de millisecondes de
 * calcul sur mobile). Sans ça, le 1er objet tombé d'une caisse faisait ce calcul en plein combat (gel de 770 ms
 * mesuré au lot effets, processeur ralenti 4 fois). Le résultat reste en cache pour toute la session.
 */
/** Tous les gabarits glb en chargement (pour le préchauffe des shaders au début du combat). */
const glbPending = () => [...glbTemplates.values()];

/**
 * Préchauffe les programmes toon/contour des vrais modèles 3D pendant le rideau (fiches #23/#34, LPERF3) :
 * compileAsync saute les objets invisibles et le 1er clone affiché en combat compilait son programme en pleine
 * mesure (le compteur `shaders liés après 2 s` le relevait). On clone chaque gabarit prêt en scène, visible,
 * le temps de la compile, puis on le retire. Retourne la fonction qui retire les clones.
 */
export async function warmWeaponModels(scene: THREE.Object3D, timeoutMs = 3000): Promise<() => void> {
  const bornes = Promise.race([Promise.allSettled(glbPending()), new Promise((r) => setTimeout(r, timeoutMs))]);
  await bornes;
  const clones: THREE.Object3D[] = [];
  for (const tpl of glbReady.values()) {
    const c = cloneGlb(tpl);
    c.position.set(0, -500, 0); // hors champ, jamais à l'écran
    scene.add(c);
    clones.push(c);
  }
  return () => { for (const c of clones) c.removeFromParent(); };
}

export function prepareWeaponModel(weapon: Weapon): Promise<void> {
  if (weapon.model3d) return glbTemplate(weapon.model3d).then(() => undefined, () => undefined);
  if (!weapon.stickerUrl) return Promise.resolve();
  return template(weapon.stickerUrl, weapon).then(() => undefined, () => undefined);
}

// Réserve d'exemplaires, par aspect (image, forme, matière, palette) : main et vol rangent l'objet qui sort et le
// ressortent au prochain usage du même aspect, au lieu de recloner silhouette, sticker et matériaux à chaque
// prise en main et à chaque lancer (déchets mémoire, lot effets). Clé fixée à la création : un sticker arrivé plus
// tard sur l'arme ne doit pas ranger une silhouette de secours parmi les vrais stickers.
const pool = new Map<string, WeaponModel[]>();
const keyOf = new WeakMap<WeaponModel, string>();
const POOL_MAX = 4;
function modelKey(w: Weapon): string {
  const l = lookOf(w);
  return `${w.category}|${w.palette.join('/')}|${l.shape}|${l.material}|${w.stickerUrl ?? ''}`;
}

/** Un exemplaire prêt à poser (rangé et remis à neuf, sinon créé). À rendre avec `releaseWeaponModel`. */
export function takeWeaponModel(w: Weapon): WeaponModel {
  const k = modelKey(w);
  const m = pool.get(k)?.pop();
  if (m) { m.rearm(w); return m; }
  const neuf = new WeaponModel(w);
  keyOf.set(neuf, k);
  return neuf;
}

/** Retire l'exemplaire de la scène et le range (ou le libère si la réserve de son aspect est pleine). */
export function releaseWeaponModel(m: WeaponModel): void {
  m.root.removeFromParent();
  const k = keyOf.get(m) ?? modelKey(m.weapon);
  let list = pool.get(k);
  if (!list) { list = []; pool.set(k, list); }
  if (list.length < POOL_MAX && !m.disposed) list.push(m); else m.dispose();
}

/** Ramène un objet à une plus grande dimension de 1, avec son point de préhension à l'origine (fiche #30). */
function normalize(obj: THREE.Object3D, weapon: Weapon): THREE.Object3D {
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(obj);
  const size = box.getSize(new THREE.Vector3());
  const k = 1 / Math.max(size.x, size.y, size.z, 1e-3);
  const wrap = new THREE.Group();
  const center = box.getCenter(new THREE.Vector3());
  // Grip : nœud `grip` du glb s'il existe, sinon défaut de catégorie (unités normalisées).
  const node = obj.getObjectByName('grip');
  const nodePos = node
    ? nodeGripNormalized(node.getWorldPosition(new THREE.Vector3()).toArray() as V3, center.toArray() as V3, k)
    : undefined;
  const g = gripOf(weapon.category, nodePos);
  const off = gripOffset(g, center.toArray() as V3, k);
  obj.position.sub(new THREE.Vector3(off[0], off[1], off[2]));
  wrap.add(obj);
  wrap.scale.setScalar(k);
  wrap.userData.grip = g;
  wrap.userData.hasGripNode = !!node; // vrai modèle 3D : orientation réelle, pas de billboard (fiche #30)
  return wrap;
}

function ownMaterials(root: THREE.Object3D): THREE.Material[] {
  const own: THREE.Material[] = [];
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh) return;
    const clone = (m: THREE.Material) => { const c = m.clone(); own.push(c); return c; };
    mesh.material = Array.isArray(mesh.material) ? mesh.material.map(clone) : clone(mesh.material);
    mesh.castShadow = false;
    mesh.raycast = () => {};
  });
  return own;
}

/** Un exemplaire de l'objet : `root` à placer/tourner/mettre à l'échelle (1 = 1 m de plus grande dimension). */
export class WeaponModel {
  readonly root = new THREE.Group();
  private model: THREE.Object3D | null = null;
  /** Dimensions de l'objet à l'échelle 1 (la plus grande vaut 1) : sert au mur-bouclier. */
  readonly size = new THREE.Vector3(1, 1, 1);
  /** Point de préhension en unités normalisées : le root est placé là (fiche #30). */
  grip: V3 = [0, 0, 0];
  /** Vrai si le modèle a un nœud `grip` (vrai 3D) : pas de billboard, rotation de tenue `glbHold`. */
  hasGripNode = false;
  private materials: THREE.Material[] = [];
  private glowColor = new THREE.Color();
  private glowK = 0;
  /** Clips glb (`model3d` animé) : mixer de l'instance, actions par nom de clip. */
  mixer: THREE.AnimationMixer | null = null;
  private actions = new Map<string, THREE.AnimationAction>();
  /** Ressort squash-and-stretch de l'instance (fiche #33). */
  readonly spring = new SquashSpring();
  disposed = false;
  weapon: Weapon;

  constructor(weapon: Weapon) {
    this.weapon = weapon;
    this.root.name = `arme-${weapon.id}`;
    const fallback = makeFallbackSticker(weapon.category, weapon.palette);
    if (weapon.category === 'shield') fallback.rotation.x = Math.PI / 2; // disque debout, face à +Z comme un sticker
    if (weapon.model3d) fallback.visible = false; // vrai 3D : pas de silhouette de secours, le glb arrive à sa place
    this.setModel(normalize(fallback, weapon));
    const glb = weapon.model3d;
    const url = weapon.stickerUrl;
    if (glb) {
      const ready = glbReady.get(glb);
      const apply = (t: GlbTemplate) => {
        const obj = cloneGlb(t);
        this.setModel(normalize(obj, weapon));
        if (t.animations.length) {
          this.mixer = new THREE.AnimationMixer(obj);
          for (const c of t.animations) this.actions.set(c.name, this.mixer.clipAction(c));
        }
      };
      if (ready) apply(ready);
      else {
        glbTemplate(glb)
          .then((t) => { if (!this.disposed) apply(t); })
          .catch((e) => console.warn('[weapons] glb', e));
      }
    } else if (url) {
      template(url, weapon)
        .then((t) => { if (!this.disposed) this.setModel(normalize(t.clone(true), weapon)); })
        .catch((e) => console.warn('[weapons] sticker', e));
    }
  }

  private setModel(obj: THREE.Object3D): void {
    if (this.model) this.root.remove(this.model);
    for (const m of this.materials) m.dispose();
    this.model = obj;
    obj.updateMatrixWorld(true);
    new THREE.Box3().setFromObject(obj).getSize(this.size);
    this.grip = (obj.userData.grip as V3 | undefined) ?? defaultGrip(this.weapon.category);
    this.hasGripNode = obj.userData.hasGripNode === true;
    this.materials = ownMaterials(obj);
    this.root.add(obj);
    this.applyGlow();
  }

  /** Lueur émissive (0..1) : charge, mèche. palette.lumiere franchit le bloom. */
  glow(color: THREE.ColorRepresentation, k: number): void {
    this.glowColor.set(color);
    this.glowK = k;
    this.applyGlow();
  }

  /** Joue un clip glb nommé par déclencheur (`WEAPON_FX.clipsGlb`), une fois, à vitesse 1. */
  playClip(trigger: keyof typeof WEAPON_FX.clipsGlb): void {
    const name = WEAPON_FX.clipsGlb[trigger];
    const action = name ? this.actions.get(name) : undefined;
    if (!action || !this.mixer) return;
    action.reset().setLoop(THREE.LoopOnce, 1).setEffectiveTimeScale(1).setEffectiveWeight(1);
    action.clampWhenFinished = true;
    action.play();
  }

  /** Avance le mixer des clips glb (main, vol). */
  updateMixer(dt: number): void {
    this.mixer?.update(dt);
  }

  private applyGlow(): void {
    for (const m of this.materials) {
      const e = (m as THREE.MeshStandardMaterial).emissive;
      if (e) e.copy(this.glowColor).multiplyScalar(this.glowK);
    }
  }

  /**
   * Remet en service un exemplaire rangé (réserve des objets lancés) pour une arme au même aspect (même image, forme,
   * matière, palette) : comme neuf, sans recréer géométrie ni matériaux.
   */
  rearm(weapon: Weapon): void {
    this.weapon = weapon;
    this.root.name = `arme-${weapon.id}`;
    this.root.visible = true;
    this.root.position.set(0, 0, 0);
    this.root.quaternion.identity();
    this.root.scale.setScalar(1);
    delete this.root.userData.le2eFace;
    this.glow(0x000000, 0);
  }

  dispose(): void {
    if (this.mixer) { this.mixer.stopAllAction(); this.mixer.uncacheRoot(this.mixer.getRoot()); this.mixer = null; }
    this.actions.clear();
    this.disposed = true;
    this.root.removeFromParent();
    for (const m of this.materials) m.dispose();
  }
}
