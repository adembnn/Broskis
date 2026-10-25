// Atelier du sticker (lot saccades2) : tout le calcul de makeSticker qui ne touche ni la scène ni le GPU, de l'image
// au fond magenta jusqu'aux tableaux de la géométrie. Sans DOM obligatoire (OffscreenCanvas quand il existe) : le
// même code tourne dans le worker (atelier.worker.ts, hors du fil principal) et, en secours, sur le fil principal.
//
// Pipeline :
//  1. chromaKey        : retire le fond magenta (JPEG, tolérance + despill sur le liseré) ;
//  2. plus grande composante connexe + bouchage des trous intérieurs (zones parasites JPEG) ;
//  3. contour (Moore boundary tracing) sur le masque alpha nettoyé ;
//  4. simplification Ramer-Douglas-Peucker, pour rester sous ~400 sommets ;
//  5. extrusion : THREE.Shape + ExtrudeGeometry (petit biseau), UV calées sur la boîte du contour ;
//  6. coussins bombés (gonflage.ts), normales du trait d'encre, couleur de la tranche.
import * as THREE from 'three';
import { computeOutlineNormals } from '../../../reference/bagarre-de-taverne/toon-kit.js';
import type { Material, ObjectShape } from '../../core/types';
import { geometrieCoussin, type Coussin } from './gonflage';
import { rendu } from '../../art/tokens.js';

/** Réglages du sticker (voir StickerOptions dans index.ts, qui les documente). */
export interface ReglagesSticker {
  depth?: number;
  border?: number;
  height?: number;
  gonflage?: boolean;
  forme?: ObjectShape;
  matiere?: Material;
}

/** Une géométrie sous forme de tableaux, transférables d'un fil à l'autre sans copie. */
export interface Tableaux {
  position: Float32Array;
  normal: Float32Array;
  uv?: Float32Array;
  outlineNormal?: Float32Array;
  index?: Uint16Array | Uint32Array;
  groups?: { start: number; count: number; materialIndex: number }[];
}

/** Résultat de l'atelier : de quoi assembler le sticker en quelques millisecondes (index.ts, assembler). */
export interface DonneesSticker {
  /** Détourage vide ou échoué : le sticker de secours prend la place. */
  vide: boolean;
  gonfle: boolean;
  faces?: Tableaux;
  coussins?: Tableaux[];
  bordure?: Tableaux;
  /** Couleur de la tranche (espace de travail linéaire de three). */
  tranche?: [number, number, number];
  infos?: { pxWidth: number; pxHeight: number; contourPoints: number; holes: number; bombe: number };
}

/** Une toile 2D : OffscreenCanvas (worker) ou canvas du document (secours). */
export type Toile = HTMLCanvasElement | OffscreenCanvas;
type Contexte = CanvasRenderingContext2D;

function toile(w: number, h: number): Toile {
  if (typeof OffscreenCanvas !== 'undefined') return new OffscreenCanvas(w, h);
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  return c;
}

function contexte(c: Toile): Contexte {
  // Les deux contextes 2D ont les mêmes méthodes utilisées ici (getImageData, putImageData, drawImage).
  return (c as HTMLCanvasElement).getContext('2d', { willReadFrequently: true })!;
}

const MAGENTA_KEY = { r: 255, g: 0, b: 255 };
/** Tolérance chromatique : distance normalisée (0–1) au magenta pur en dessous de laquelle un pixel est transparent.
 *  Plus haute que pour un PNG à fond pur : le JPEG (voir constats du lot) compresse le magenta avec du bruit. */
const CHROMA_TOLERANCE = 0.4;
/** Simplification RDP : plus haut = contour plus grossier (moins de sommets). En pixels de l'image source. */
const RDP_EPSILON = 1.6;
/** Budget de sommets par contour (plan/lots/LS-sticker-3d.md : ~400 max). */
const MAX_CONTOUR_POINTS = 400;
/** Plus grande dimension du masque utilisé pour l'analyse (composantes, trous, contour) : les
 *  images Nano Banana Pro sont en 1408×768, bien plus que nécessaire pour tracer un contour ;
 *  on travaille sur une version réduite, la texture, elle, reste en pleine résolution. */
const ANALYSIS_MAX_DIM = 384;
/** Trous intérieurs gardés ouverts (lot LBENCH) : au-dessus de 0,4 % de l'aire de l'objet et de 40 px d'analyse. */
const HOLE_MIN_FRAC = 0.004;
const HOLE_MIN_PX = 40;
const MAX_HOLES = 16;
/** Sommets max par trou (le contour extérieur garde MAX_CONTOUR_POINTS). */
const MAX_HOLE_POINTS = 120;

// DA « vinyle gonflé » (plan/recherche/DA-objets-scannes.md §2), en fraction de la plus grande dimension. L'épaisseur
// ne dépend plus de la physique (visual.ts) : cœur de 15 % (plat), 21 % (long) ou 25 % (volume). À ranger dans
// rendu.sticker (src/art/tokens.js) quand la DA y reprend la main.
/** Tranche plate entre les deux faces, biseaux compris. */
const VINYLE_PROFONDEUR = 0.05;
/** Marge vinyle faite par le code autour de l'art (sauf si Nano Banana l'a déjà dessinée). */
export const VINYLE_MARGE = 0.035;
/** Bombé de chaque face selon la forme de l'objet. */
const BOMBE_FORME: Record<ObjectShape, number> = { flat: 0.05, long: 0.08, round: 0.1, box: 0.1, irregular: 0.1 };
/** Tranche : « vinyle » (DA) ou « objet » (couleur dominante de l'objet) ; choix tranché au banc. */
const TRANCHE = 'vinyle' as 'vinyle' | 'objet';

/** Palette carton par défaut, utilisée si aucune couleur dominante n'est trouvée. */
const CARDBOARD_TRANCHE = '#c9a36a';

// ---------------------------------------------------------------------------
// 1. Détourage + despill
// ---------------------------------------------------------------------------

/**
 * Retire le fond magenta #FF00FF d'une image et renvoie une toile RGBA prête à texturer.
 * Applique aussi une correction de despill : les pixels proches de la bordure gardent une
 * teinte magenta parasite (liseré) même une fois rendus transparents ailleurs ; on neutralise
 * ce canal en tirant le rouge/bleu vers le vert local plutôt que de les laisser saturés.
 */
export function chromaKey(img: CanvasImageSource & { width: number; height: number }): Toile {
  const canvas = toile(img.width, img.height);
  const ctx = contexte(canvas);
  ctx.drawImage(img, 0, 0);
  const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
  const data = imageData.data;

  // Distance normalisée au magenta pur, dans [0, 1].
  const maxDist = Math.sqrt(255 * 255 * 3);
  for (let i = 0; i < data.length; i += 4) {
    const r = data[i];
    const g = data[i + 1];
    const b = data[i + 2];
    const dr = r - MAGENTA_KEY.r;
    const dg = g - MAGENTA_KEY.g;
    const db = b - MAGENTA_KEY.b;
    const dist = Math.sqrt(dr * dr + dg * dg + db * db) / maxDist;

    if (dist < CHROMA_TOLERANCE) {
      data[i + 3] = 0;
      continue;
    }

    // Despill : si le pixel garde plus de magenta que de vert (liseré typique sur les bords
    // anti-aliasés / bruit JPEG), on rabat rouge et bleu vers le niveau du vert pour tuer la teinte.
    const magentaExcess = Math.min(r, b) - g;
    if (magentaExcess > 0) {
      const pull = Math.min(1, magentaExcess / 128);
      data[i] = r - pull * magentaExcess * 0.5;
      data[i + 2] = b - pull * magentaExcess * 0.5;
      // Doux fondu alpha sur les tout derniers pixels de bord pour éviter un liseré dur.
      if (dist < CHROMA_TOLERANCE * 1.5) {
        const t = (dist - CHROMA_TOLERANCE) / (CHROMA_TOLERANCE * 0.5);
        data[i + 3] = Math.max(0, Math.min(255, Math.round(t * 255)));
      }
    }
  }

  despillBord(data, canvas.width, canvas.height);
  ctx.putImageData(imageData, 0, 0);
  return canvas;
}

/** Largeur (px) de la bande de bord où le magenta est entièrement retiré. */
const BANDE_DESPILL = 3;

/**
 * Lot LBENCH : sur un objet sombre, le contour noir mélangé au magenta donne un liseré violet foncé (juge Gemini sur
 * le mocassin d'Adem) que le despill doux ci-dessus laisse passer. Sur une bande de BANDE_DESPILL px le long du
 * fond retiré, on retire TOUT l'excès de magenta (rouge et bleu ramenés au vert) ; l'intérieur de l'objet ne
 * change pas. Bande obtenue par dilatation séparable du fond (deux passes 1D).
 */
function despillBord(data: Uint8ClampedArray, w: number, h: number): void {
  const fond = new Uint8Array(w * h);
  for (let i = 0; i < w * h; i++) fond[i] = data[i * 4 + 3] < 128 ? 1 : 0;
  const lignes = new Uint8Array(w * h);
  for (let y = 0; y < h; y++) {
    let dernier = -1e9;
    for (let x = 0; x < w; x++) { if (fond[y * w + x]) dernier = x; if (x - dernier <= BANDE_DESPILL) lignes[y * w + x] = 1; }
    dernier = 1e9;
    for (let x = w - 1; x >= 0; x--) { if (fond[y * w + x]) dernier = x; if (dernier - x <= BANDE_DESPILL) lignes[y * w + x] = 1; }
  }
  for (let x = 0; x < w; x++) {
    let dernier = -1e9;
    for (let y = 0; y < h; y++) {
      if (lignes[y * w + x]) dernier = y;
      const i = y * w + x;
      if (!fond[i] && y - dernier <= BANDE_DESPILL) retirerMagenta(data, i * 4);
    }
    dernier = 1e9;
    for (let y = h - 1; y >= 0; y--) {
      if (lignes[y * w + x]) dernier = y;
      const i = y * w + x;
      if (!fond[i] && dernier - y <= BANDE_DESPILL) retirerMagenta(data, i * 4);
    }
  }
}

function retirerMagenta(data: Uint8ClampedArray, i: number): void {
  const exces = Math.min(data[i], data[i + 2]) - data[i + 1];
  if (exces > 0) {
    data[i] -= exces;
    data[i + 2] -= exces;
  }
}

// ---------------------------------------------------------------------------
// 2. Plus grande composante connexe + bouchage des trous intérieurs
// ---------------------------------------------------------------------------

/**
 * Nettoie le masque alpha d'une toile en place : ne garde que la plus grande composante connexe
 * (4-connexité) du premier plan, puis bouche ses petits trous intérieurs (bruit JPEG). Corrige les
 * « zones parasites » observées dans les coins de `duck-grenade.jpg` (plan/lots/LS-sticker-3d.md).
 * Renvoie les grands trous gardés ouverts (listes de pixels) et la taille de la composante.
 */
function keepLargestComponentAndFillHoles(canvas: Toile): number[][] {
  const { width, height } = canvas;
  const ctx = contexte(canvas);
  const imageData = ctx.getImageData(0, 0, width, height);
  const data = imageData.data;
  const n = width * height;
  const isFg = (i: number): boolean => data[i * 4 + 3] > 127;

  // --- Étape A : étiquetage des composantes du premier plan, on garde la plus grande. ---
  const label = new Int32Array(n).fill(-1);
  let bestLabel = -1;
  let bestSize = 0;
  const queue = new Int32Array(n);
  let nextLabel = 0;
  for (let start = 0; start < n; start++) {
    if (!isFg(start) || label[start] !== -1) continue;
    let head = 0;
    let tail = 0;
    queue[tail++] = start;
    label[start] = nextLabel;
    let size = 0;
    while (head < tail) {
      const idx = queue[head++];
      size++;
      const x = idx % width;
      const y = (idx / width) | 0;
      const neighbors = [
        x > 0 ? idx - 1 : -1,
        x < width - 1 ? idx + 1 : -1,
        y > 0 ? idx - width : -1,
        y < height - 1 ? idx + width : -1,
      ];
      for (const nb of neighbors) {
        if (nb >= 0 && isFg(nb) && label[nb] === -1) {
          label[nb] = nextLabel;
          queue[tail++] = nb;
        }
      }
    }
    if (size > bestSize) {
      bestSize = size;
      bestLabel = nextLabel;
    }
    nextLabel++;
  }
  // Efface tout ce qui n'est pas la plus grande composante.
  if (bestLabel !== -1) {
    for (let i = 0; i < n; i++) {
      if (isFg(i) && label[i] !== bestLabel) data[i * 4 + 3] = 0;
    }
  }

  // --- Étape B : bouche les trous intérieurs (fond non atteignable depuis le bord de l'image). ---
  const reachable = new Uint8Array(n);
  let head = 0;
  let tail = 0;
  const isBgNow = (i: number): boolean => data[i * 4 + 3] <= 127;
  for (let x = 0; x < width; x++) {
    for (const y of [0, height - 1]) {
      const idx = y * width + x;
      if (isBgNow(idx) && !reachable[idx]) {
        reachable[idx] = 1;
        queue[tail++] = idx;
      }
    }
  }
  for (let y = 0; y < height; y++) {
    for (const x of [0, width - 1]) {
      const idx = y * width + x;
      if (isBgNow(idx) && !reachable[idx]) {
        reachable[idx] = 1;
        queue[tail++] = idx;
      }
    }
  }
  while (head < tail) {
    const idx = queue[head++];
    const x = idx % width;
    const y = (idx / width) | 0;
    const neighbors = [
      x > 0 ? idx - 1 : -1,
      x < width - 1 ? idx + 1 : -1,
      y > 0 ? idx - width : -1,
      y < height - 1 ? idx + width : -1,
    ];
    for (const nb of neighbors) {
      if (nb >= 0 && isBgNow(nb) && !reachable[nb]) {
        reachable[nb] = 1;
        queue[tail++] = nb;
      }
    }
  }
  // Fond non atteint depuis le bord = trou intérieur. Lot LBENCH : seuls les PETITS trous (bruit JPEG) sont
  // bouchés ; un grand trou (entre les pieds d'un tabouret, dans le cadre d'un pendule, dans un bracelet) reste
  // ouvert, sinon l'extrusion en fait un bloc plein (juge Gemini sur les objets d'Adem).
  const holes: number[][] = [];
  const seen = new Uint8Array(n);
  const minHole = Math.max(HOLE_MIN_PX, bestSize * HOLE_MIN_FRAC);
  for (let start = 0; start < n; start++) {
    if (!isBgNow(start) || reachable[start] || seen[start]) continue;
    const pixels: number[] = [start];
    seen[start] = 1;
    for (let k = 0; k < pixels.length; k++) {
      const idx = pixels[k];
      const x = idx % width;
      const y = (idx / width) | 0;
      const neighbors = [x > 0 ? idx - 1 : -1, x < width - 1 ? idx + 1 : -1, y > 0 ? idx - width : -1, y < height - 1 ? idx + width : -1];
      for (const nb of neighbors) {
        if (nb >= 0 && isBgNow(nb) && !reachable[nb] && !seen[nb]) { seen[nb] = 1; pixels.push(nb); }
      }
    }
    if (pixels.length < minHole || holes.length >= MAX_HOLES) for (const i of pixels) data[i * 4 + 3] = 255;
    else holes.push(pixels);
  }

  ctx.putImageData(imageData, 0, 0);
  return holes;
}

// ---------------------------------------------------------------------------
// 3. Contour (Moore boundary tracing) sur le masque alpha
// ---------------------------------------------------------------------------

type Point = { x: number; y: number };

/** Suit le contour extérieur du blob opaque (masque déjà nettoyé). Polygone en pixels (origine haut-gauche). */
function traceContour(canvas: Toile): Point[] {
  const { width, height } = canvas;
  const alpha = contexte(canvas).getImageData(0, 0, width, height).data;
  return traceMask((x, y) => (x < 0 || y < 0 || x >= width || y >= height ? 0 : alpha[(y * width + x) * 4 + 3] > 127 ? 1 : 0), width, height);
}

/** Contour d'un trou (liste de pixels d'analyse) : même suivi de bord, sur le trou vu comme une forme. */
function traceHole(pixels: number[], width: number, height: number): Point[] {
  const inHole = new Uint8Array(width * height);
  for (const i of pixels) inHole[i] = 1;
  return traceMask((x, y) => (x < 0 || y < 0 || x >= width || y >= height ? 0 : inHole[y * width + x]), width, height);
}

function traceMask(at: (x: number, y: number) => number, width: number, height: number): Point[] {
  // Point de départ : premier pixel opaque en balayant ligne par ligne.
  let start: Point | null = null;
  outer: for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      if (at(x, y) === 1) {
        start = { x, y };
        break outer;
      }
    }
  }
  if (!start) return [];

  // Suivi de bord façon "Moore boundary tracing" : plus robuste qu'un marching squares complet
  // pour extraire UN contour simple.
  const dirs = [
    { x: 1, y: 0 }, { x: 1, y: 1 }, { x: 0, y: 1 }, { x: -1, y: 1 },
    { x: -1, y: 0 }, { x: -1, y: -1 }, { x: 0, y: -1 }, { x: 1, y: -1 },
  ];
  const points: Point[] = [];
  let current = start;
  let dir = 6; // on entre en cherchant vers le haut
  const maxSteps = width * height;
  let steps = 0;
  do {
    points.push({ x: current.x, y: current.y });
    let found = false;
    for (let k = 0; k < 8; k++) {
      const d = (dir + 6 + k) % 8; // repart en arrière de deux crans (convention Moore)
      const nx = current.x + dirs[d].x;
      const ny = current.y + dirs[d].y;
      if (at(nx, ny) === 1) {
        current = { x: nx, y: ny };
        dir = d;
        found = true;
        break;
      }
    }
    if (!found) break;
    steps++;
  } while ((current.x !== start.x || current.y !== start.y) && steps < maxSteps);

  return points;
}

/** Distance perpendiculaire d'un point à une droite (a, b). */
function perpendicularDistance(p: Point, a: Point, b: Point): number {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const len = Math.hypot(dx, dy);
  if (len === 0) return Math.hypot(p.x - a.x, p.y - a.y);
  return Math.abs(dy * p.x - dx * p.y + b.x * a.y - b.y * a.x) / len;
}

/** Simplification de Ramer-Douglas-Peucker, itérative (pas de récursion profonde sur gros contours). */
function simplifyRDP(points: Point[], epsilon: number): Point[] {
  if (points.length < 3) return points;
  const keep = new Uint8Array(points.length);
  keep[0] = 1;
  keep[points.length - 1] = 1;
  const stack: [number, number][] = [[0, points.length - 1]];

  while (stack.length) {
    const [start, end] = stack.pop()!;
    let maxDist = -1;
    let maxIndex = -1;
    for (let i = start + 1; i < end; i++) {
      const d = perpendicularDistance(points[i], points[start], points[end]);
      if (d > maxDist) {
        maxDist = d;
        maxIndex = i;
      }
    }
    if (maxDist > epsilon && maxIndex !== -1) {
      keep[maxIndex] = 1;
      stack.push([start, maxIndex]);
      stack.push([maxIndex, end]);
    }
  }

  return points.filter((_, i) => keep[i] === 1);
}

/** Aire signée (formule du lacet) : positive = anti-horaire (CCW), négative = horaire (CW). */
function signedArea(points: Point[]): number {
  let sum = 0;
  for (let i = 0; i < points.length; i++) {
    const a = points[i];
    const b = points[(i + 1) % points.length];
    sum += a.x * b.y - b.x * a.y;
  }
  return sum / 2;
}

/**
 * Offset 2D d'un polygone fermé vers l'extérieur, par jointure en onglet (miter join) sur la
 * normale moyenne des deux arêtes adjacentes à chaque sommet. Le miter est plafonné (`miterCap`)
 * pour éviter les pointes sur les coins très rentrants : suffisant pour un liseré fin.
 * N'est utilisé que si `border` est explicitement fourni.
 */
function offsetPolygon(points: Point[], distance: number): Point[] {
  const n = points.length;
  const miterCap = distance * 4;
  return points.map((p, i) => {
    const prev = points[(i - 1 + n) % n];
    const next = points[(i + 1) % n];
    const e1x = p.x - prev.x;
    const e1y = p.y - prev.y;
    const e2x = next.x - p.x;
    const e2y = next.y - p.y;
    const len1 = Math.hypot(e1x, e1y) || 1;
    const len2 = Math.hypot(e2x, e2y) || 1;
    // Normale sortante de chaque arête (contour CCW → normale = rotation -90° du sens de parcours).
    const n1x = e1y / len1, n1y = -e1x / len1;
    const n2x = e2y / len2, n2y = -e2x / len2;
    let nx = n1x + n2x;
    let ny = n1y + n2y;
    const nLen = Math.hypot(nx, ny);
    if (nLen < 1e-6) return { x: p.x + n1x * distance, y: p.y + n1y * distance };
    nx /= nLen;
    ny /= nLen;
    // Longueur du miter : distance / cos(demi-angle entre les deux normales).
    const cosHalf = nx * n1x + ny * n1y;
    const miter = Math.min(distance / Math.max(cosHalf, 0.2), miterCap);
    return { x: p.x + nx * miter, y: p.y + ny * miter };
  });
}

/** Simplifie jusqu'à tenir sous `maxPoints`, en augmentant epsilon si besoin. */
function simplifyToBudget(points: Point[], maxPoints: number): Point[] {
  let epsilon = RDP_EPSILON;
  let simplified = simplifyRDP(points, epsilon);
  let guard = 0;
  while (simplified.length > maxPoints && guard < 12) {
    epsilon *= 1.6;
    simplified = simplifyRDP(points, epsilon);
    guard++;
  }
  return simplified;
}

// ---------------------------------------------------------------------------
// 4. fabriquer : tout le calcul, de l'image aux tableaux
// ---------------------------------------------------------------------------

/** Tableaux d'une géométrie (copie des attributs présents, index et groupes compris). */
function tableaux(g: THREE.BufferGeometry): Tableaux {
  const a = (n: string) => (g.getAttribute(n) as THREE.BufferAttribute | undefined)?.array as Float32Array | undefined;
  return {
    position: a('position')!,
    normal: a('normal')!,
    uv: a('uv'),
    outlineNormal: a('outlineNormal'),
    index: g.index ? (g.index.array as Uint16Array | Uint32Array) : undefined,
    groups: g.groups.length ? g.groups.map((x) => ({ start: x.start, count: x.count, materialIndex: x.materialIndex ?? 0 })) : undefined,
  };
}

/** Tous les tampons d'un résultat, à transférer (pas copier) vers le fil principal. */
export function tampons(d: DonneesSticker): ArrayBuffer[] {
  const out = new Set<ArrayBuffer>();
  for (const t of [d.faces, d.bordure, ...(d.coussins ?? [])]) {
    if (!t) continue;
    for (const x of [t.position, t.normal, t.uv, t.outlineNormal, t.index]) if (x) out.add(x.buffer as ArrayBuffer);
  }
  return [...out];
}

/**
 * Image sur fond #FF00FF → tableaux du sticker 3D (plus grande dimension = `height`) et toile détourée (la texture).
 * Calcul pur : ni scène, ni matériau, ni GPU.
 */
export function fabriquer(img: CanvasImageSource & { width: number; height: number }, opts: ReglagesSticker = {}): { donnees: DonneesSticker; texture: Toile } {
  const targetHeight = opts.height ?? 1;
  const gonfle = opts.gonflage ?? opts.depth === undefined;
  // Vinyle gonflé : tranche de 5 % (biseaux compris : profondeur × 1,8), bombé de chaque face selon la forme.
  const depth = opts.depth ?? (gonfle ? (targetHeight * VINYLE_PROFONDEUR) / 1.8 : 0.06);
  const bombe = gonfle ? targetHeight * BOMBE_FORME[opts.forme ?? 'irregular'] : 0;
  const borderFrac = opts.border ?? 0;

  let keyed = chromaKey(img);

  // Analyse (composantes, trous, contour) sur une version réduite : bien plus rapide, et la
  // précision d'un contour à 384 px suffit largement une fois simplifié à ~400 sommets.
  const analysisScale = Math.min(1, ANALYSIS_MAX_DIM / Math.max(keyed.width, keyed.height));
  let analysisCanvas = downscale(keyed, analysisScale);
  let holesSmall = keepLargestComponentAndFillHoles(analysisCanvas);
  // Marge vinyle faite par le code (DA) : uniforme, et elle comble d'elle-même les interstices étroits (fils du
  // pendule, rayons d'une étoile à roulettes), comme un vrai autocollant découpé.
  if (gonfle && !margeDessinee(keyed, analysisCanvas, analysisScale)) {
    keyed = avecMarge(keyed, analysisCanvas, VINYLE_MARGE);
    analysisCanvas = downscale(keyed, analysisScale);
    holesSmall = keepLargestComponentAndFillHoles(analysisCanvas);
  }
  const rawContourSmall = traceContour(analysisCanvas);
  if (rawContourSmall.length < 8) return { donnees: { vide: true, gonfle }, texture: keyed };

  // Retour à l'échelle de l'image source (texture) pour que UV et géométrie restent alignés.
  const rawContour = rawContourSmall.map((p) => ({ x: p.x / analysisScale, y: p.y / analysisScale }));
  const contour = simplifyToBudget(rawContour, MAX_CONTOUR_POINTS);

  // Boîte englobante en pixels, pour normaliser vers l'espace monde et caler les UV.
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const p of contour) { minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x); minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y); }
  const pxWidth = Math.max(1, maxX - minX);
  const pxHeight = Math.max(1, maxY - minY);
  const scale = targetHeight / Math.max(pxWidth, pxHeight);

  // THREE.Shape : x vers la droite, y vers le haut → on inverse l'axe Y image (haut-gauche). ExtrudeGeometry attend
  // un contour extérieur anti-horaire (CCW) : aire signée négative = horaire → on inverse l'ordre des points.
  let shapePoints = contour.map((p) => ({
    x: (p.x - minX - pxWidth / 2) * scale,
    y: (pxHeight / 2 - (p.y - minY)) * scale,
  }));
  if (signedArea(shapePoints) < 0) shapePoints = shapePoints.slice().reverse();

  const shape = new THREE.Shape();
  shapePoints.forEach((p, i) => (i === 0 ? shape.moveTo(p.x, p.y) : shape.lineTo(p.x, p.y)));
  shape.closePath();

  // Lot LBENCH : les grands trous (entre des pieds, dans un cadre ou une anse) sont découpés dans le volume.
  for (const pixels of holesSmall) {
    const raw = traceHole(pixels, analysisCanvas.width, analysisCanvas.height);
    if (raw.length < 8) continue;
    const pts = simplifyToBudget(raw.map((p) => ({ x: p.x / analysisScale, y: p.y / analysisScale })), MAX_HOLE_POINTS)
      .map((p) => ({ x: (p.x - minX - pxWidth / 2) * scale, y: (pxHeight / 2 - (p.y - minY)) * scale }));
    if (pts.length < 3) continue;
    const hole = new THREE.Path();
    pts.forEach((p, i) => (i === 0 ? hole.moveTo(p.x, p.y) : hole.lineTo(p.x, p.y)));
    hole.closePath();
    shape.holes.push(hole);
  }

  const bevelThickness = Math.min(depth * 0.4, 0.012);
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: true,
    bevelThickness,
    bevelSize: bevelThickness,
    bevelSegments: 1,
    curveSegments: 6,
  });
  // Comme geometry.center(), mais on garde la translation : UV et coussins du gonflage s'y calent.
  geometry.computeBoundingBox();
  const decalage = geometry.boundingBox!.getCenter(new THREE.Vector3()).negate();
  geometry.translate(decalage.x, decalage.y, decalage.z);
  applyFrontUVs(geometry, { minX, minY, pxWidth, pxHeight, scale, imgWidth: keyed.width, imgHeight: keyed.height, dx: decalage.x, dy: decalage.y });
  // Normales du trait d'encre (coque inversée) calculées ici : addOutline les trouve déjà prêtes.
  computeOutlineNormals(geometry);
  const dist = distanceAuBord(analysisCanvas);

  const tranche = gonfle && TRANCHE === 'vinyle' ? new THREE.Color(rendu.contour.vinyle) : couleurTranche(keyed, analysisCanvas, analysisScale, dist);

  let bordure: Tableaux | undefined;
  if (borderFrac > 0) {
    const borderPoints = offsetPolygon(shapePoints, targetHeight * borderFrac);
    const borderShape = new THREE.Shape();
    borderPoints.forEach((p, i) => (i === 0 ? borderShape.moveTo(p.x, p.y) : borderShape.lineTo(p.x, p.y)));
    borderShape.closePath();
    const borderGeometry = new THREE.ExtrudeGeometry(borderShape, { depth: depth * 0.7, bevelEnabled: false });
    borderGeometry.center();
    bordure = tableaux(borderGeometry);
  }

  const coussins: Tableaux[] = [];
  if (bombe > 0) {
    const coussin: Coussin = {
      dist, aw: analysisCanvas.width, ah: analysisCanvas.height, analysisScale,
      minX, minY, pxWidth, pxHeight, scale, imgWidth: keyed.width, imgHeight: keyed.height,
      decalage, zFace: geometry.boundingBox!.max.z + decalage.z, amplitude: bombe,
      // La marge vinyle et le trait d'encre dessiné restent plats : bombée dès le bord, la marge blanche couvrait
      // toute la pente et se lisait de profil comme une « tranche blanche épaisse » (juge du banc).
      plat: 1.3 * VINYLE_MARGE * Math.max(analysisCanvas.width, analysisCanvas.height),
    };
    coussins.push(tableaux(geometrieCoussin(coussin, 1)), tableaux(geometrieCoussin(coussin, -1)));
  }

  return {
    donnees: {
      vide: false, gonfle, faces: tableaux(geometry), coussins, bordure,
      tranche: [tranche.r, tranche.g, tranche.b],
      infos: { pxWidth, pxHeight, contourPoints: contour.length, holes: shape.holes.length, bombe },
    },
    texture: keyed,
  };
}

/**
 * Distance (px d'analyse) de chaque pixel de l'objet au fond le plus proche : chanfrein 1 / √2 en deux passes.
 * Le dehors de l'image compte comme du fond.
 */
function distanceAuBord(canvas: Toile, dehors = false): Float32Array {
  const { width: w, height: h } = canvas;
  const alpha = contexte(canvas).getImageData(0, 0, w, h).data;
  const d = new Float32Array(w * h);
  // dehors = true : distance de chaque pixel du FOND à l'objet le plus proche (le dehors de l'image est loin).
  for (let i = 0; i < w * h; i++) d[i] = (alpha[i * 4 + 3] > 127) !== dehors ? 1e9 : 0;
  const bord = dehors ? 1e9 : 0;
  const at = (x: number, y: number) => (x < 0 || y < 0 || x >= w || y >= h ? bord : d[y * w + x]);
  const D = Math.SQRT2;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = y * w + x;
    if (d[i]) d[i] = Math.min(d[i], at(x - 1, y) + 1, at(x, y - 1) + 1, at(x - 1, y - 1) + D, at(x + 1, y - 1) + D);
  }
  for (let y = h - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) {
    const i = y * w + x;
    if (d[i]) d[i] = Math.min(d[i], at(x + 1, y) + 1, at(x, y + 1) + 1, at(x + 1, y + 1) + D, at(x - 1, y + 1) + D);
  }
  return d;
}

/** Tranche « objet » : couleur dominante de l'objet assombrie de 15 % (retour d'Adem). */
const ASSOMBRI_TRANCHE = 0.85;

/**
 * Couleur dominante du CORPS de l'objet (loin du bord, donc hors contour d'encre et bord blanc du sticker),
 * un peu assombrie : c'est la couleur de la tranche. Histogramme sur 4 bits par canal.
 */
function couleurTranche(keyed: Toile, analysis: Toile, analysisScale: number, dist: Float32Array): THREE.Color {
  const { width: aw, height: ah } = analysis;
  // Loin du bord (3 % de l'image) ; un objet tout fin (feutre, pieds) n'a pas de tel pixel : on se rapproche.
  let seuil = Math.max(3, 0.03 * Math.max(aw, ah));
  let loin = 0;
  for (let i = 0; i < dist.length; i += 4) if (dist[i] >= seuil) loin++;
  if (loin < 40) seuil = 2;
  const src = contexte(keyed).getImageData(0, 0, keyed.width, keyed.height).data;
  const compte = new Map<number, { n: number; r: number; g: number; b: number }>();
  for (let y = 0; y < ah; y += 2) for (let x = 0; x < aw; x += 2) {
    if (dist[y * aw + x] < seuil) continue;
    const sx = Math.min(keyed.width - 1, Math.round(x / analysisScale));
    const sy = Math.min(keyed.height - 1, Math.round(y / analysisScale));
    const i = (sy * keyed.width + sx) * 4;
    if (src[i + 3] < 200) continue;
    const cle = ((src[i] >> 4) << 8) | ((src[i + 1] >> 4) << 4) | (src[i + 2] >> 4);
    const c = compte.get(cle) ?? { n: 0, r: 0, g: 0, b: 0 };
    c.n++; c.r += src[i]; c.g += src[i + 1]; c.b += src[i + 2];
    compte.set(cle, c);
  }
  let meilleur: { n: number; r: number; g: number; b: number } | null = null;
  for (const c of compte.values()) if (!meilleur || c.n > meilleur.n) meilleur = c;
  if (!meilleur) return new THREE.Color(CARDBOARD_TRANCHE);
  const couleur = new THREE.Color().setRGB(meilleur.r / meilleur.n / 255, meilleur.g / meilleur.n / 255, meilleur.b / meilleur.n / 255, THREE.SRGBColorSpace);
  return couleur.multiplyScalar(ASSOMBRI_TRANCHE);
}

/**
 * Nano Banana a-t-il déjà dessiné une marge blanche ? (DA §2) : au moins 60 % des pixels situés à 2-4 px d'analyse
 * à l'intérieur du contour sont presque blancs (luminance > 0,9, saturation < 0,12).
 */
function margeDessinee(keyed: Toile, analysis: Toile, analysisScale: number): boolean {
  const dist = distanceAuBord(analysis);
  const { width: aw, height: ah } = analysis;
  const src = contexte(keyed).getImageData(0, 0, keyed.width, keyed.height).data;
  let n = 0;
  let blancs = 0;
  for (let y = 0; y < ah; y++) for (let x = 0; x < aw; x++) {
    const d = dist[y * aw + x];
    if (d < 2 || d > 4) continue;
    const i = (Math.min(keyed.height - 1, Math.round(y / analysisScale)) * keyed.width + Math.min(keyed.width - 1, Math.round(x / analysisScale))) * 4;
    const r = src[i] / 255, g = src[i + 1] / 255, b = src[i + 2] / 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    n++;
    if (0.2126 * r + 0.7152 * g + 0.0722 * b > 0.9 && (max > 0 ? (max - min) / max : 0) < 0.12) blancs++;
  }
  return n > 0 && blancs / n >= 0.6;
}

/**
 * Marge vinyle faite par le code (DA §2) : la silhouette dilatée de `frac` (fraction de la plus grande dimension),
 * remplie de VINYLE, puis l'art par-dessus. Dilatation calculée sur le masque d'analyse (distance au fond), puis
 * agrandie en douceur à la taille de la texture ; l'alphaTest des faces coupe net à mi-hauteur.
 */
function avecMarge(keyed: Toile, analysis: Toile, frac: number): Toile {
  const { width: aw, height: ah } = analysis;
  const dehors = distanceAuBord(analysis, true);
  const rayon = frac * Math.max(aw, ah);
  const vinyle = new THREE.Color(rendu.contour.vinyle).getHex(); // sRGB
  const masque = toile(aw, ah);
  const mc = contexte(masque);
  const im = mc.createImageData(aw, ah);
  for (let i = 0; i < aw * ah; i++) {
    if (dehors[i] > rayon) continue;
    im.data[i * 4] = (vinyle >> 16) & 255;
    im.data[i * 4 + 1] = (vinyle >> 8) & 255;
    im.data[i * 4 + 2] = vinyle & 255;
    im.data[i * 4 + 3] = 255;
  }
  mc.putImageData(im, 0, 0);
  const out = toile(keyed.width, keyed.height);
  const ctx = contexte(out);
  ctx.imageSmoothingEnabled = true;
  ctx.drawImage(masque, 0, 0, out.width, out.height);
  ctx.drawImage(keyed, 0, 0);
  return out;
}

/** Copie `canvas` à l'échelle `scale` (≤ 1). Renvoie la même toile si `scale` vaut 1. */
function downscale(canvas: Toile, scale: number): Toile {
  if (scale >= 1) return canvas;
  const out = toile(Math.max(1, Math.round(canvas.width * scale)), Math.max(1, Math.round(canvas.height * scale)));
  contexte(out).drawImage(canvas, 0, 0, out.width, out.height);
  return out;
}

interface UvMapping {
  minX: number; minY: number; pxWidth: number; pxHeight: number; scale: number;
  imgWidth: number; imgHeight: number;
  /** Translation déjà appliquée à la géométrie (centrage), retirée avant de retrouver les pixels. */
  dx?: number; dy?: number;
}

/**
 * Cale les UV des faces avant/arrière sur la vraie position du contour DANS l'image source
 * (et pas seulement sur sa propre boîte, sans quoi la texture serait mappée comme si l'objet
 * remplissait toute l'image : faux dès qu'il y a une marge, ex. un objet scanné de loin).
 */
function applyFrontUVs(geometry: THREE.BufferGeometry, m: UvMapping): void {
  const uv = geometry.attributes.uv as THREE.BufferAttribute;
  const position = geometry.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < position.count; i++) {
    const x = position.getX(i) - (m.dx ?? 0);
    const y = position.getY(i) - (m.dy ?? 0);
    // Inverse la transformation shapePoints pour retrouver les pixels d'origine, puis normalise par la taille
    // réelle de la toile source (pas par la boîte du contour).
    const origPxX = m.minX + m.pxWidth / 2 + x / m.scale;
    const origPxY = m.minY + m.pxHeight / 2 - y / m.scale;
    uv.setXY(i, origPxX / m.imgWidth, 1 - origPxY / m.imgHeight);
  }
  uv.needsUpdate = true;
}
