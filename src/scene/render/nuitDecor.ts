// Décor proche de la piscine de nuit (variante B « les phares », fiche #13) : un bitume de parking cartoon qui commence derrière la clôture
// et un anneau de voitures low poly, de poteaux de projecteurs, de buissons sombres et de plots, en instances (8 appels de dessin au total).
// Textures : public/assets/arenas/nuit/asphalte.png et kit.png (script tools/maps-blender/pool_nuit_tex.py, auditées par tex_cartoon_audit.py).
// Rien de visuel n'est retenu. Les phares des voitures sont les sources des cônes de lumière (nuit.ts) ; ici : les maillages et la liste des lampes.
import * as THREE from 'three';
import { computeOutlineNormals } from './toon';

export type V3 = [number, number, number];
export interface VoitureTok { x: number; z: number; cap: number; couleur: number; cible?: V3 }   // cap : direction du nez dans le plan (x, z), en degrés
export interface DecorTok {
  /** tuile : mètres par tuile de texture ; interieur : demi-côtés du rectangle de la clôture ; depart : largeur plate derrière la clôture ; pente : montée par mètre au-delà ; portee : largeur de l'anneau ; y : décalage anti-z-fight */
  asphalte: { tuile: number; interieur: [number, number]; depart: number; pente: number; portee: number; y: number };
  voitures: VoitureTok[];
  poteaux: { x: number; z: number }[];          // la tête regarde le bassin
  buissons: { x: number; z: number; r: number }[];
  plots: { x: number; z: number }[];
  echelle: number;                               // échelle des voitures (dessin animé : un peu plus grosses que nature)
  contour: number;                               // épaisseur du contour d'encre (m)
  /** vrai : chaque poteau porte aussi un cône de projecteur */
  projecteurs?: boolean;
  /** hauteur des poteaux (m), 6 par défaut ; plus bas, la lampe entre dans le cadre de la caméra */
  hauteurPoteau?: number;
}
export interface Lampe { pos: V3; dir: V3; pole?: boolean }

/** Distance au rectangle de la clôture (norme du max, comme l'anneau de bitume). */
export const distanceCloture = (a: DecorTok['asphalte'], x: number, z: number): number => Math.max(Math.abs(x) - a.interieur[0], Math.abs(z) - a.interieur[1], 0);
/** Hauteur du bitume en (x, z) : plat sur `depart` mètres derrière la clôture, puis en pente (les voitures du fond se voient par-dessus le grillage). */
export function hauteurSol(tok: DecorTok, x: number, z: number): number { const a = tok.asphalte; return a.y + a.pente * Math.max(0, distanceCloture(a, x, z) - a.depart); }

const TAILLE_PLANCHE = { cols: 4, lignes: 2 };
// cases de la planche kit.png : 0 menthe, 1 moutarde, 2 crème, 3 brique, 4 gris-bleu, 5 vitre, 6 pneu, 7 buisson
const CASE_VITRE = 5, CASE_PNEU = 6, CASE_BUISSON = 7, CASE_METAL = 4, CASE_PLOT = 3;
const caseUV = (c: number): [number, number] => [(c % TAILLE_PLANCHE.cols) / TAILLE_PLANCHE.cols, Math.floor(c / TAILLE_PLANCHE.cols) / TAILLE_PLANCHE.lignes];
/** UV du centre d'une bande de la case : 0 éclat (dessus), 1 base (côtés), 2 ombre (dessous). v part du haut de l'image (flipY faux). */
const bandeUV = (c: number, bande: 0 | 1 | 2): [number, number] => { const [u0, v0] = caseUV(c); return [u0 + 0.5 / TAILLE_PLANCHE.cols, v0 + (0.5 / TAILLE_PLANCHE.lignes) * [0.125, 0.5, 0.875][bande]]; };

/** Constructeur de maillage à facettes plates : une couleur de bande par triangle selon sa normale (3 tons, comme les accessoires de la piscine). */
class Facettes {
  pos: number[] = []; uv: number[] = []; corps: number[] = []; nrm: number[] = [];
  /** centre de la pièce en cours : les normales sont orientées vers l'extérieur par rapport à lui (l'enroulement des faces n'a plus d'importance, matière à deux faces) */
  centre: V3 | null = null;
  /** triangle (a, b, c) en sens trigonométrique vu de l'extérieur. cas : case de la planche ; corps : 1 = couleur de la voiture (décalée par instance). */
  tri(a: V3, b: V3, c: V3, cas: number, corps: number): void {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), C = new THREE.Vector3(...c);
    const n = new THREE.Vector3().crossVectors(B.clone().sub(A), C.clone().sub(A)).normalize();
    const bande: 0 | 1 | 2 = n.y > 0.55 ? 0 : n.y < -0.35 ? 2 : 1;
    const [u, v] = bandeUV(cas, bande);
    for (const p of [a, b, c]) { this.pos.push(...p); this.uv.push(u, v); this.corps.push(corps); this.nrm.push(n.x, n.y, n.z); }
  }
  quad(a: V3, b: V3, c: V3, d: V3, cas: number, corps: number): void { this.tri(a, b, c, cas, corps); this.tri(a, c, d, cas, corps); }
  geo(): THREE.BufferGeometry {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('aCorps', new THREE.Float32BufferAttribute(this.corps, 1));
    g.computeVertexNormals();
    return g;
  }
}

/** Boîte alignée sur les axes ; x0..x1 (nez vers +x), y0..y1, z0..z1. Dessous omis si `dessous` est faux. */
function boite(f: Facettes, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number, cas: (face: string) => [number, number], dessous = true): void {
  const P = (x: number, y: number, z: number): V3 => [x, y, z];
  const q = (face: string, a: V3, b: V3, c: V3, d: V3): void => { const [k, corps] = cas(face); f.quad(a, b, c, d, k, corps); };
  q('+x', P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1));
  q('-x', P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0));
  q('+y', P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0));
  if (dessous) q('-y', P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1));
  q('+z', P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1));
  q('-z', P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0));
}

/** Prisme à 8 sommets : bas et haut donnés dans le même ordre (arrière-gauche, arrière-droite, avant-droite, avant-gauche) ; `faces` choisit la case de chaque face. */
function prisme(f: Facettes, bas: V3[], haut: V3[], cas: (face: 'haut' | 'avant' | 'arriere' | 'gauche' | 'droite') => [number, number], dessous = false): void {
  const c: V3 = [0, 0, 0]; for (const p of [...bas, ...haut]) { c[0] += p[0] / 8; c[1] += p[1] / 8; c[2] += p[2] / 8; }
  f.centre = c;
  const q = (face: 'haut' | 'avant' | 'arriere' | 'gauche' | 'droite', a: V3, b: V3, cc: V3, d: V3): void => { const [k, corps] = cas(face); f.quad(a, b, cc, d, k, corps); };
  q('haut', haut[0], haut[1], haut[2], haut[3]);
  q('avant', bas[3], bas[2], haut[2], haut[3]);
  q('arriere', bas[1], bas[0], haut[0], haut[1]);
  q('gauche', bas[0], bas[3], haut[3], haut[0]);
  q('droite', bas[2], bas[1], haut[1], haut[2]);
  if (dessous) f.quad(bas[0], bas[1], bas[2], bas[3], 0, 1);
  f.centre = null;
}

/** Voiture low poly (≈ 300 triangles) : caisse à capot incliné, habitacle caréné avec pare-brise et lunette, quatre roues à 8 pans avec enjoliveurs, rétroviseurs, pare-chocs, feux. Nez vers +x, roues au sol. */
function voiture(): THREE.BufferGeometry {
  const f = new Facettes(); const P = (x: number, y: number, z: number): V3 => [x, y, z];
  // caisse : z ±0,92, capot plus bas devant
  prisme(f, [P(-2.1, 0.3, -0.92), P(-2.1, 0.3, 0.92), P(2.1, 0.3, 0.92), P(2.1, 0.3, -0.92)], [P(-2.1, 0.92, -0.9), P(-2.1, 0.92, 0.9), P(2.1, 0.78, 0.86), P(2.1, 0.78, -0.86)], () => [0, 1]);
  // habitacle : base x -1,55 à 1,15, toit x -0,95 à 0,4 ; vitres sur les quatre faces inclinées, toit en couleur de caisse
  prisme(f, [P(-1.55, 0.92, -0.84), P(-1.55, 0.92, 0.84), P(1.15, 0.9, 0.84), P(1.15, 0.9, -0.84)], [P(-0.95, 1.5, -0.68), P(-0.95, 1.5, 0.68), P(0.4, 1.5, 0.68), P(0.4, 1.5, -0.68)], (face) => face === 'haut' ? [0, 1] : [CASE_VITRE, 0]);
  // pare-chocs sombres, feux avant clairs, feux arrière rouges
  prisme(f, [P(2.1, 0.3, -0.94), P(2.1, 0.3, 0.94), P(2.22, 0.3, 0.94), P(2.22, 0.3, -0.94)], [P(2.1, 0.5, -0.94), P(2.1, 0.5, 0.94), P(2.22, 0.5, 0.94), P(2.22, 0.5, -0.94)], () => [CASE_PNEU, 0]);
  prisme(f, [P(-2.22, 0.3, -0.94), P(-2.22, 0.3, 0.94), P(-2.1, 0.3, 0.94), P(-2.1, 0.3, -0.94)], [P(-2.22, 0.5, -0.94), P(-2.22, 0.5, 0.94), P(-2.1, 0.5, 0.94), P(-2.1, 0.5, -0.94)], () => [CASE_PNEU, 0]);
  for (const sz of [-1, 1]) {
    prisme(f, [P(2.08, 0.58, sz * 0.8), P(2.08, 0.58, sz * 0.45), P(2.16, 0.58, sz * 0.45), P(2.16, 0.58, sz * 0.8)], [P(2.08, 0.74, sz * 0.8), P(2.08, 0.74, sz * 0.45), P(2.16, 0.74, sz * 0.45), P(2.16, 0.74, sz * 0.8)], () => [2, 0]);
    prisme(f, [P(-2.16, 0.6, sz * 0.8), P(-2.16, 0.6, sz * 0.5), P(-2.08, 0.6, sz * 0.5), P(-2.08, 0.6, sz * 0.8)], [P(-2.16, 0.76, sz * 0.8), P(-2.16, 0.76, sz * 0.5), P(-2.08, 0.76, sz * 0.5), P(-2.08, 0.76, sz * 0.8)], () => [CASE_PLOT, 0]);
    // retroviseurs : bras et coque en saillie du flanc, couleur de caisse
    prisme(f, [P(0.62, 0.99, sz * 0.84), P(0.62, 0.99, sz * 0.86), P(0.92, 0.99, sz * 0.86), P(0.92, 0.99, sz * 0.84)], [P(0.62, 1.04, sz * 0.84), P(0.62, 1.04, sz * 0.86), P(0.92, 1.04, sz * 0.86), P(0.92, 1.04, sz * 0.84)], () => [CASE_PNEU, 0]);
    prisme(f, [P(0.68, 0.98, sz * 0.9), P(0.68, 0.98, sz * 1.14), P(0.94, 0.98, sz * 1.14), P(0.94, 0.98, sz * 0.9)], [P(0.68, 1.16, sz * 0.9), P(0.68, 1.16, sz * 1.14), P(0.94, 1.16, sz * 1.14), P(0.94, 1.16, sz * 0.9)], () => [0, 1]);
  }
  // roues : cylindres à 8 pans (rayon 0,43, demi-largeur 0,15), enjoliveur clair en saillie
  const r = 0.43, w = 0.15, N = 8;
  for (const cx of [-1.3, 1.3]) for (const sz of [-1, 1]) {
    const cz = sz * 0.9;
    f.centre = [cx, r, cz];
    for (let i = 0; i < N; i++) {
      const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
      const p = (a: number, dz: number, rr = r): V3 => [cx + rr * Math.cos(a), r + rr * Math.sin(a), cz + dz];
      f.quad(p(a0, -w), p(a1, -w), p(a1, w), p(a0, w), CASE_PNEU, 0);
      f.tri([cx, r, cz + w], p(a0, w), p(a1, w), CASE_PNEU, 0);
      f.tri([cx, r, cz - w], p(a1, -w), p(a0, -w), CASE_PNEU, 0);
      const zc = cz + sz * (w + 0.02);                                               // enjoliveur, face extérieure
      f.tri([cx, r, zc], [cx + 0.24 * Math.cos(a0), r + 0.24 * Math.sin(a0), zc], [cx + 0.24 * Math.cos(a1), r + 0.24 * Math.sin(a1), zc], CASE_METAL, 0);
    }
    f.centre = null;
  }
  return f.geo();
}

/** Poteau de projecteur : fût à 6 pans (6 m) et tête en boîte tournée vers +x. */
function poteau(h = 6): THREE.BufferGeometry {
  const f = new Facettes(); const N = 6, r = 0.14;
  for (let i = 0; i < N; i++) {
    const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
    f.quad([r * Math.cos(a0), 0, r * Math.sin(a0)], [r * Math.cos(a1), 0, r * Math.sin(a1)], [r * Math.cos(a1), h, r * Math.sin(a1)], [r * Math.cos(a0), h, r * Math.sin(a0)], CASE_METAL, 0);
  }
  boite(f, -0.15, 0.35, h, h + 0.9, -0.7, 0.7, () => [CASE_METAL, 0]);
  return f.geo();
}

/** Buisson : icosaèdre (80 faces) écrasé, facettes plates, trois tons selon la normale. */
function buisson(): THREE.BufferGeometry {
  const f = new Facettes(); const ico = new THREE.IcosahedronGeometry(1, 1); const p = ico.getAttribute('position');
  for (let i = 0; i < p.count; i += 3) {
    const v = (k: number): V3 => [p.getX(i + k), Math.max(0, p.getY(i + k)) * 0.8, p.getZ(i + k)];
    f.tri(v(0), v(1), v(2), CASE_BUISSON, 0);
  }
  return f.geo();
}

function plot(): THREE.BufferGeometry {
  const f = new Facettes(); const N = 6, r0 = 0.2, r1 = 0.12, h = 0.8;
  for (let i = 0; i < N; i++) {
    const a0 = (i / N) * Math.PI * 2, a1 = ((i + 1) / N) * Math.PI * 2;
    f.quad([r0 * Math.cos(a0), 0, r0 * Math.sin(a0)], [r0 * Math.cos(a1), 0, r0 * Math.sin(a1)], [r1 * Math.cos(a1), h, r1 * Math.sin(a1)], [r1 * Math.cos(a0), h, r1 * Math.sin(a0)], CASE_PLOT, 0);
    f.tri([0, h, 0], [r1 * Math.cos(a0), h, r1 * Math.sin(a0)], [r1 * Math.cos(a1), h, r1 * Math.sin(a1)], CASE_PLOT, 0);
  }
  return f.geo();
}

export interface DecorNuit {
  group: THREE.Group;
  /** Lampes allumées (une paire par voiture, une par poteau) : position monde et direction du faisceau. */
  lampes: Lampe[];
  /** Origine monde du phare de chaque voiture qui porte un cône (même ordre que `tok.voitures` filtré sur `cible`). */
  phares: { pos: V3; cible: V3 }[];
  stats: { triangles: number; appels: number; chevauchements: number };
}

/** Position et direction des lampes d'une voiture (indépendant des textures : sert à poser les cônes tout de suite). */
export function lampesVoiture(v: VoitureTok, echelle: number, sol: (x: number, z: number) => number): { gauche: V3; droite: V3; dir: V3; centre: V3 } {
  const a = (v.cap * Math.PI) / 180, nx = Math.cos(a), nz = Math.sin(a), lx = -nz, lz = nx;   // nez, côté
  const avant = 2.1 * echelle, haut = 0.72 * echelle + 0.02, ecart = 0.62 * echelle;
  const at = (s: number): V3 => { const x = v.x + nx * avant + lx * s, z = v.z + nz * avant + lz * s; return [x, sol(x, z) + haut, z]; };
  return { gauche: at(-ecart), droite: at(ecart), dir: [nx, 0, nz], centre: at(0) };
}

/** Lampes allumées et origines des cônes, calculées sans toucher aux textures (les cônes de nuit.ts n'attendent pas le chargement). */
export function lampesDecor(tok: DecorTok): { lampes: Lampe[]; phares: { pos: V3; cible: V3; pole?: boolean }[] } {
  const lampes: Lampe[] = [], phares: { pos: V3; cible: V3; pole?: boolean }[] = [];
  for (const v of tok.voitures) {
    const l = lampesVoiture(v, tok.echelle, (x, z) => hauteurSol(tok, x, z));
    lampes.push({ pos: l.gauche, dir: l.dir }, { pos: l.droite, dir: l.dir });
    if (v.cible) phares.push({ pos: l.centre, cible: v.cible });
  }
  for (const p of tok.poteaux) {
    const d = new THREE.Vector3(-p.x, 0, -p.z).normalize();
    const pos: V3 = [p.x + d.x * 0.4, hauteurSol(tok, p.x, p.z) + (tok.hauteurPoteau ?? 6) + 0.45, p.z + d.z * 0.4];
    lampes.push({ pos, dir: [d.x, 0, d.z], pole: true });
    if (tok.projecteurs) phares.push({ pos, cible: [p.x * 0.8, 0, p.z * 0.8], pole: true });   // le cône du poteau retombe sur la plage et la margelle
  }
  return { lampes, phares };
}

function patcherInstances(mat: THREE.Material, corps: boolean): void {
  const base = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    base?.call(mat, sh, r);
    if (corps) {
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec2 aCase; attribute float aCorps;')
        .replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\nvMapUv += aCase * aCorps;\n#endif');
    }
  };
}

export async function construireDecor(tok: DecorTok, retoucher: (m: THREE.MeshLambertMaterial, sansPhares?: boolean) => void): Promise<DecorNuit> {
  const loader = new THREE.TextureLoader();
  const charger = (url: string): Promise<THREE.Texture> => new Promise((ok, ko) => loader.load(url, ok, undefined, ko));
  const [texKit, texSol] = await Promise.all([charger('/assets/arenas/nuit/kit.png'), charger('/assets/arenas/nuit/asphalte.png')]);
  texKit.colorSpace = THREE.SRGBColorSpace; texKit.flipY = false; texKit.generateMipmaps = false; texKit.minFilter = THREE.LinearFilter; texKit.magFilter = THREE.LinearFilter;
  texSol.colorSpace = THREE.SRGBColorSpace; texSol.wrapS = texSol.wrapT = THREE.RepeatWrapping; texSol.anisotropy = 8; texSol.flipY = false;

  const group = new THREE.Group(); group.name = 'nuit-decor';
  let triangles = 0, appels = 0;

  // ---- bitume : 4 trapèzes autour du grillage, UV en mètres / tuile, orientés selon le côté (les places sont perpendiculaires à la clôture),
  //      butée de la tuile (v = 0,589) calée sur la ligne du nez des voitures de la première rangée (9 m derrière la clôture).
  const A = tok.asphalte, T = A.tuile, [HX, HZ] = A.interieur;
  const BUTEE = 0.589 * T, LIGNE0 = 0.1367 * T, BAIE = 342 / 1024 * T;   // butée, première ligne (décalage), pas des lignes
  const ox = -(LIGNE0 + BAIE / 2);                                          // décalage d'origine pour que les axes de places soient en 0, ±2,74 ...
  const sols = new THREE.BufferGeometry(); const sp: number[] = [], su: number[] = [];
  const rangeeZ = 9 + 11, rangeeX = 9 + 17.5;    // lignes de nez : |z| = 20, |x| = 26,5
  // anneaux : rectangles de demi-côtés (HX + d, HZ + d), hauteur donnée par hauteurSol ; 4 trapèzes (nord, sud, est, ouest) entre deux anneaux consécutifs
  const ds = [0, A.depart, A.portee]; const hy = (x: number, z: number): number => hauteurSol(tok, x, z);
  const sommet = (x: number, z: number): V3 => [x, hy(x, z), z];
  const cote = (a: V3, b: V3, c: V3, d: V3, uv: (p: V3) => [number, number]): void => { for (const p of [a, b, c, a, c, d]) { sp.push(...p); su.push(...uv(p)); } };
  for (let r = 0; r + 1 < ds.length; r++) {
    const x0 = HX + ds[r], z0 = HZ + ds[r], x1 = HX + ds[r + 1], z1 = HZ + ds[r + 1];
    cote(sommet(-x0, z0), sommet(x0, z0), sommet(x1, z1), sommet(-x1, z1), (p) => [(p[0] - ox) / T, (p[2] - (rangeeZ - BUTEE)) / T]);           // nord (nez vers -z)
    cote(sommet(x0, -z0), sommet(-x0, -z0), sommet(-x1, -z1), sommet(x1, -z1), (p) => [(p[0] - ox) / T, (p[2] - (-rangeeZ - BUTEE)) / T]);     // sud (nez vers +z)
    cote(sommet(x0, z0), sommet(x0, -z0), sommet(x1, -z1), sommet(x1, z1), (p) => [(p[2] - ox) / T, (p[0] - (rangeeX - BUTEE)) / T]);           // est (nez vers -x)
    cote(sommet(-x0, -z0), sommet(-x0, z0), sommet(-x1, z1), sommet(-x1, -z1), (p) => [(p[2] - ox) / T, (p[0] - (-rangeeX - BUTEE)) / T]);     // ouest (nez vers +x)
  }
  sols.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3)); sols.setAttribute('uv', new THREE.Float32BufferAttribute(su, 2));
  sols.computeVertexNormals();
  // orientation des faces : le dessus doit regarder +y
  const nrm = sols.getAttribute('normal'); if (nrm.getY(0) < 0) { const idx: number[] = []; for (let i = 0; i < sp.length / 3; i += 3) idx.push(i, i + 2, i + 1); sols.setIndex(idx); sols.computeVertexNormals(); }
  const matSol = new THREE.MeshLambertMaterial({ map: texSol, emissiveMap: texSol, emissive: new THREE.Color(0.04, 0.04, 0.045), color: new THREE.Color(0.42, 0.42, 0.46), polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  matSol.name = 'M_nuit_asphalte'; retoucher(matSol, true);   // le bitume ne reçoit pas les flaques : grande surface, coût de pixel pour rien
  const sol = new THREE.Mesh(sols, matSol); sol.name = 'nuit-asphalte'; sol.receiveShadow = false; sol.frustumCulled = false; sol.raycast = () => {};
  group.add(sol); appels++; triangles += sp.length / 9;

  // ---- kit : une matière lit, une matière d'encre, 4 géométries instanciées + leurs coques de contour
  const matKit = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, map: texKit, emissiveMap: texKit, emissive: new THREE.Color(0.18, 0.18, 0.18) });   // un peu d'émissif : les voitures restent lisibles dans la nuit (lampadaires lointains)
  matKit.name = 'M_nuit_kit'; patcherInstances(matKit, true); retoucher(matKit);
  const matEncre = new THREE.MeshBasicMaterial({ color: '#201A2E', side: THREE.BackSide, fog: true });
  const e = tok.contour;
  matEncre.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 outlineNormal;').replace('#include <begin_vertex>', `#include <begin_vertex>\ntransformed += outlineNormal * ${e.toFixed(3)};`);
  };
  matEncre.customProgramCacheKey = () => 'nuit-encre';

  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), pv = new THREE.Vector3(), sv = new THREE.Vector3(), yAxis = new THREE.Vector3(0, 1, 0);
  const qp = new THREE.Quaternion(), zAxis = new THREE.Vector3(0, 0, 1);
  const instances = (nom: string, geo: THREE.BufferGeometry, liste: { x: number; z: number; yaw: number; s: number; cas?: number; pente?: boolean }[]): void => {
    if (!liste.length) return;
    computeOutlineNormals(geo);
    const cases = new Float32Array(liste.length * 2);
    const im = new THREE.InstancedMesh(geo, matKit, liste.length);
    liste.forEach((it, i) => {
      q.setFromAxisAngle(yAxis, it.yaw); if (it.pente && A.pente > 0 && distanceCloture(A, it.x, it.z) > A.depart) q.multiply(qp.setFromAxisAngle(zAxis, -Math.atan(A.pente))); pv.set(it.x, hy(it.x, it.z), it.z); sv.setScalar(it.s); im.setMatrixAt(i, m4.compose(pv, q, sv));
      const [u0, v0] = caseUV(it.cas ?? 0); cases[i * 2] = u0; cases[i * 2 + 1] = v0;
    });
    geo.setAttribute('aCase', new THREE.InstancedBufferAttribute(cases, 2));
    im.name = nom; im.frustumCulled = false; im.castShadow = false; im.receiveShadow = false; im.raycast = () => {};
    const coque = new THREE.InstancedMesh(geo, matEncre, liste.length); coque.instanceMatrix = im.instanceMatrix; coque.count = liste.length;
    coque.name = nom + '-contour'; coque.frustumCulled = false; coque.raycast = () => {};
    group.add(im, coque); appels += 2; triangles += (geo.getAttribute('position').count / 3) * liste.length * 2;
  };

  const ech = tok.echelle;
  instances('nuit-voitures', voiture(), tok.voitures.map((v) => ({ x: v.x, z: v.z, yaw: -(v.cap * Math.PI) / 180, s: ech, cas: v.couleur, pente: true })));
  instances('nuit-poteaux', poteau(tok.hauteurPoteau ?? 6), tok.poteaux.map((p) => ({ x: p.x, z: p.z, yaw: -Math.atan2(-p.z, -p.x), s: 1 })));
  instances('nuit-buissons', buisson(), tok.buissons.map((b, i) => ({ x: b.x, z: b.z, yaw: i * 1.3, s: b.r, cas: 0 })));
  instances('nuit-plots', plot(), tok.plots.map((p) => ({ x: p.x, z: p.z, yaw: 0, s: 1 })));

  const { lampes, phares } = lampesDecor(tok);
  // chevauchements de voitures : distance entre centres < 1,05 x largeur (boîtes orientées simplifiées par des cercles de rayon 1,1 x échelle sur la largeur, 2,25 x échelle sur la longueur)
  let chev = 0;
  const box = (v: VoitureTok): { c: THREE.Vector2; ax: THREE.Vector2; az: THREE.Vector2 } => { const a = (v.cap * Math.PI) / 180; return { c: new THREE.Vector2(v.x, v.z), ax: new THREE.Vector2(Math.cos(a), Math.sin(a)), az: new THREE.Vector2(-Math.sin(a), Math.cos(a)) }; };
  const sat = (A: ReturnType<typeof box>, B: ReturnType<typeof box>): boolean => {
    const hl = 2.15 * ech, hw = 1.0 * ech;
    for (const ax of [A.ax, A.az, B.ax, B.az]) {
      const proj = (b: ReturnType<typeof box>): number => hl * Math.abs(ax.dot(b.ax)) + hw * Math.abs(ax.dot(b.az));
      if (Math.abs(ax.dot(B.c.clone().sub(A.c))) > proj(A) + proj(B)) return false;
    }
    return true;
  };
  const bx = tok.voitures.map(box);
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) if (sat(bx[i], bx[j])) chev++;
  return { group, lampes, phares, stats: { triangles, appels, chevauchements: chev } };
}
