// Lot LS — image (fond magenta #FF00FF) → sticker 3D façon carton découpé.
// Remplace le stub du lot L0 (contrat inchangé : mêmes signatures, voir plan/lots/LS-sticker-3d.md).
//
// Le calcul (détourage, contour, extrusion, coussins) vit dans atelier.ts et tourne dans un worker
// (atelier.worker.ts) ; ce module n'assemble que les objets three : matériaux, texture, trait d'encre.
import * as THREE from 'three';
import { createToonMaterial, addOutline } from '../../../reference/bagarre-de-taverne/toon-kit.js';
import type { Category, Material, ObjectShape } from '../../core/types';
import { chromaKey, fabriquer, type DonneesSticker, type Tableaux, type Toile } from './atelier';
import { rendu } from '../../art/tokens.js';

export { chromaKey };

export interface StickerOptions {
  /** Épaisseur du carton (unités monde). Défaut 0,06 (plan/lots/LS-sticker-3d.md). */
  depth?: number;
  /**
   * Largeur d'un bord blanc procédural, en fraction de la plus grande dimension. Défaut 0 (pas de
   * bord) : les images Nano Banana Pro dessinent déjà leur propre bord blanc + contour brun, il ne
   * faut pas le doubler (plan/lots/LS-sticker-3d.md, constats). Ne mettre une valeur (0,02–0,03)
   * que pour une image générée sans bord (ex. un sticker de secours dessiné à la main).
   */
  border?: number;
  /** Hauteur totale visée pour le sticker (le plus grand des deux axes est mis à l'échelle sur cette valeur). */
  height?: number;
  /**
   * « Vinyle gonflé » (lot LBENCH, plan/recherche/DA-objets-scannes.md) : faces bombées selon la distance au bord
   * (gonflage.ts), marge vinyle faite par le code, faces opaques. Par défaut : oui, sauf si `depth` est imposé (la
   * tête du perso photo garde son carton plat).
   */
  gonflage?: boolean;
  /** Forme dominante de l'objet (physique du scan) : règle le bombé (DA « vinyle gonflé »). */
  forme?: ObjectShape;
  /** Matière de l'objet (physique du scan) : règle la rugosité des faces. */
  matiere?: Material;
}

/** Rugosité des faces selon la matière (0 = miroir, 1 = mat) : le verre accroche un reflet, le bois non. */
const RUGOSITE: Record<Material, number> = {
  glass: 0.18, ceramic: 0.3, metal: 0.32, plastic: 0.45, rubber: 0.6, food: 0.65, wood: 0.7, stone: 0.85, paper: 0.9, fabric: 0.92,
};
/** Couleur du contour cel-shading (encre du design system, `reference/bagarre-de-taverne`). */
const OUTLINE_INK = '#2B1D14';

// ---------------------------------------------------------------------------
// 1. L'atelier dans un worker (lot saccades2)
// ---------------------------------------------------------------------------

type Reponse = { id: number; donnees?: DonneesSticker; image?: ImageBitmap | null; erreur?: string };
/** undefined : pas encore ouvert ; null : indisponible (pas de Worker ou d'OffscreenCanvas), calcul sur place. */
let atelier: Worker | null | undefined;
const attentes = new Map<number, { res: (r: Reponse) => void; rej: (e: Error) => void }>();
let prochainId = 1;
let echecs = 0;

function ouvrirAtelier(): Worker | null {
  if (atelier !== undefined) return atelier;
  if (typeof Worker === 'undefined' || typeof OffscreenCanvas === 'undefined' || typeof createImageBitmap === 'undefined') return (atelier = null);
  try {
    const w = new Worker(new URL('./atelier.worker.ts', import.meta.url), { type: 'module' });
    w.onmessage = (e: MessageEvent<Reponse>) => {
      const a = attentes.get(e.data.id);
      if (!a) return;
      attentes.delete(e.data.id);
      if (e.data.erreur) a.rej(new Error(e.data.erreur)); else a.res(e.data);
    };
    w.onerror = () => { // le worker entier ne démarre pas : tout repasse par le calcul sur place
      atelier = null;
      w.terminate();
      for (const a of attentes.values()) a.rej(new Error('atelier du sticker indisponible'));
      attentes.clear();
    };
    atelier = w;
  } catch {
    atelier = null;
  }
  return atelier;
}

async function parAtelier(w: Worker, src: string | HTMLImageElement, opts: StickerOptions): Promise<Reponse> {
  const source = typeof src === 'string' ? new URL(src, document.baseURI).href : await createImageBitmap(src);
  const id = prochainId++;
  return new Promise<Reponse>((res, rej) => {
    attentes.set(id, { res, rej });
    w.postMessage({ id, src: source, opts }, typeof source === 'string' ? [] : [source]);
  });
}

// ---------------------------------------------------------------------------
// 2. makeSticker : calcul (worker, sinon sur place) puis assemblage
// ---------------------------------------------------------------------------

/**
 * Image sur fond #FF00FF → découpe carton épaisse en 3D (groupe centré, hauteur `opts.height`).
 * Le calcul (centaines de ms sur mobile) se fait dans un worker ; le fil principal ne fait que l'assemblage, quelques
 * millisecondes. Sans worker utilisable, même calcul sur le fil principal.
 */
export async function makeSticker(
  src: string | HTMLImageElement,
  opts: StickerOptions = {},
): Promise<THREE.Group> {
  const w = ouvrirAtelier();
  if (w) {
    try {
      const r = await parAtelier(w, src, opts);
      return assembler(r.donnees!, r.image ?? null, opts);
    } catch (e) {
      // Image introuvable ou worker en panne : on retente sur place (même erreur si l'image est vraiment absente).
      if (++echecs >= 2 && atelier === w) { atelier = null; w.terminate(); }
      console.warn('[LS sticker] atelier', e);
    }
  }
  const img = typeof src === 'string' ? await loadImage(src) : src;
  const { donnees, texture } = fabriquer(img, opts);
  return assembler(donnees, texture, opts);
}

let texturePrete: ((t: THREE.Texture) => void) | null = null;
/** Appelé avec la texture de chaque sticker assemblé : le jeu l'envoie au GPU avant qu'elle ne s'affiche. */
export function quandTexturePrete(fn: (t: THREE.Texture) => void): void { texturePrete = fn; }

function geometrie(t: Tableaux): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(t.position, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(t.normal, 3));
  if (t.uv) g.setAttribute('uv', new THREE.BufferAttribute(t.uv, 2));
  if (t.outlineNormal) g.setAttribute('outlineNormal', new THREE.BufferAttribute(t.outlineNormal, 3));
  if (t.index) g.setIndex(new THREE.BufferAttribute(t.index, 1));
  for (const x of t.groups ?? []) g.addGroup(x.start, x.count, x.materialIndex);
  return g;
}

/** Tableaux de l'atelier → groupe three (géométries, texture, matériaux, trait d'encre). */
function assembler(d: DonneesSticker, image: ImageBitmap | Toile | null, opts: StickerOptions): THREE.Group {
  if (d.vide || !d.faces || !image) {
    // Détourage vide/échoué (image toute magenta, ou format inattendu) : fallback discret.
    console.warn('[LS sticker] contour introuvable, fallback catégorie générique');
    return makeFallbackSticker('blaster', ['#c9a36a', '#8a6b3d']);
  }
  const group = new THREE.Group();
  const geometry = geometrie(d.faces);

  let texture: THREE.Texture;
  if (typeof ImageBitmap !== 'undefined' && image instanceof ImageBitmap) {
    // Déjà retournée par le worker : three ne peut pas retourner une ImageBitmap à l'envoi.
    texture = new THREE.Texture(image);
    texture.flipY = false;
  } else texture = new THREE.CanvasTexture(image as HTMLCanvasElement);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.needsUpdate = true;
  texturePrete?.(texture);

  const tranche = new THREE.Color(...(d.tranche ?? [0.6, 0.4, 0.2]));
  // Groupes de ExtrudeGeometry : 0 = les deux faces plates (texture ; le dos montre l'art en miroir, que voit le
  // lanceur quand l'objet s'éloigne), 1 = la tranche, biseaux compris. Lot LBENCH : la tranche a son propre matériau.
  let matFace: THREE.Material;
  let materials: THREE.Material[];
  if (d.gonfle) {
    // DA « vinyle gonflé » : faces OPAQUES (alphaTest : pixel gardé ou jeté, jamais à moitié) et d'un seul côté, en
    // MeshStandardMaterial sans métal, rugosité selon la matière.
    matFace = new THREE.MeshStandardMaterial({ map: texture, metalness: 0, roughness: RUGOSITE[opts.matiere ?? 'plastic'], alphaTest: 0.5, side: THREE.FrontSide });
    materials = [matFace, new THREE.MeshStandardMaterial({ color: tranche, metalness: 0, roughness: 0.5 })];
  } else {
    // Carton plat (tête du perso photo) : texture sur les deux faces, tranche à la couleur de l'objet.
    matFace = createToonMaterial(0xffffff, { map: texture, transparent: true, steps: 3 });
    matFace.side = THREE.DoubleSide;
    materials = [matFace, createToonMaterial(tranche, { steps: 3 })];
  }

  const mesh = new THREE.Mesh(geometry, materials);
  // Trait d'encre (coque inversée) : 0,03 (token contour.epaisseur.sticker) pour l'objet, fin pour la tête.
  addOutline(mesh, d.gonfle ? rendu.contour.epaisseur.sticker : 0.012, OUTLINE_INK);

  // Bord blanc "sticker" en option seulement (voir StickerOptions.border).
  if (d.bordure) {
    const borderMesh = new THREE.Mesh(geometrie(d.bordure), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    borderMesh.renderOrder = mesh.renderOrder - 1;
    group.add(borderMesh);
  }

  group.add(mesh);
  // Gonflage (lot LBENCH) : un coussin bombé sur chaque face, découpé par l'alpha de la texture (alphaTest).
  for (const c of d.coussins ?? []) group.add(new THREE.Mesh(geometrie(c), matFace));

  group.userData.sticker = d.infos;
  return group;
}

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = reject;
    img.src = src;
  });
}

// ---------------------------------------------------------------------------
// 5. Fallback (image absente ou échouée)
// ---------------------------------------------------------------------------

/** Silhouette simple par catégorie, utilisée quand le sticker ne peut pas être généré à temps. */
export function makeFallbackSticker(category: Category, palette: [string, string]): THREE.Group {
  const group = new THREE.Group();
  const [primary, secondary] = palette;
  let geometry: THREE.BufferGeometry;
  switch (category) {
    case 'blaster':
      geometry = new THREE.BoxGeometry(0.7, 0.22, 0.06);
      break;
    case 'grenade':
      geometry = new THREE.SphereGeometry(0.28, 12, 10);
      break;
    case 'throwable':
      geometry = new THREE.IcosahedronGeometry(0.3, 0);
      break;
    case 'shield':
      geometry = new THREE.CylinderGeometry(0.32, 0.32, 0.06, 16);
      break;
    default:
      geometry = new THREE.BoxGeometry(0.5, 0.5, 0.06);
  }
  const mesh = new THREE.Mesh(geometry, createToonMaterial(primary));
  addOutline(mesh, 0.02, new THREE.Color(secondary).multiplyScalar(0.4).getHex());
  group.add(mesh);
  return group;
}
