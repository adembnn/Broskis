// Passe d'éclairage de NUIT de la piscine (fiche #13, chapitre 2) : trois variantes A / B / C à juger, choisies par `?nuit=A|B|C`
// (développement seulement ; sans paramètre, la piscine reste exactement celle d'avant). Rien de visuel n'est retenu.
// Tout vit dans `maps.pool.nuit` (tokens.js). Ce module :
//  1. fusionne dans `maps.pool` les réglages de la variante qui ne passent pas par l'environnement (post-traitement `decor`, fond peint `fond`) ;
//  2. donne à environment.ts l'environnement de la variante (`envNuit` : brouillard, hémisphère, lumière clé) ;
//  3. pose les projecteurs (vrais spots, 3 au plus avec la clé : budget de lumières), le rond de lumière sous le héros, les phares
//     (cônes émissifs + flaques calculées dans le shader du décor, donc sans lumière dynamique en plus) ;
//  4. retouche les matériaux du décor sans toucher aux textures : gazon hors clôture -> bitume, joints blancs du carrelage adoucis,
//     grillage tempéré, parois du bassin lumineuses (variante C).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { maps, rendu } from '../../art/tokens.js';
import type { Ctx, MapId } from '../../core/types';
import { excludeFromOcclusion } from '../registry';
import { construireDecor, lampesDecor, type DecorTok, type Lampe } from './nuitDecor';

export type NuitId = 'A' | 'B' | 'C' | 'D';
type V3 = [number, number, number];

interface SpotTok { pos: V3; cible: V3; couleur: string; intensite: number; angle: number; penombre: number; decroissance: number }
interface PhareTok { pos: V3; cible: V3; demiAngle: number; gain?: number; pole?: boolean }
interface VarNuit {
  nom: string;
  exposition: number;
  environnement: number;
  brouillard: { couleur: string; debut: number; fin: number };
  fond: { intensite: number; chroma: number; haut: string; bas: string };
  hemi: { ciel: string; sol: string; intensite: number };
  principale: { couleur: string; intensite: number; position: V3; ombreRayon?: number };
  decor: { saturation: number; teinte: string; vignette: number };
  projecteurs: SpotTok[];
  heros: (Omit<SpotTok, 'pos' | 'cible'> & { hauteur: number }) | null;
  adversaire?: (Omit<SpotTok, 'pos' | 'cible'> & { hauteur: number }) | null;
  phares: { couleur: string; gain: number; opacite: number; doux?: number; demiAngle?: number; opacitePoteau?: number; demiAnglePoteau?: number; gainPoteau?: number; depuisVoitures?: boolean; lampes: string | null; liste?: PhareTok[]; calage: number } | null;
  anneau?: DecorTok | null;
  bassin: { couleur: string; gain: number; sol: number; props?: number; propsCouleur?: string; ombrage?: number; contact?: number } | null;
  /** liseré clair sur les combattants : couleur, seuil de bord (0-1, plus petit = plus épais), intensité */
  rim?: { couleur: string; largeur: number; intensite: number } | null;
  /** lumière de remplissage du héros seul : part de son albédo ajoutée à sa couleur (sans éclairer le bassin) */
  fill?: { intensite: number } | null;
  /** carte d'ombre limitée : seuls les accessoires à moins de `portee` m d'un combattant projettent une ombre */
  ombres?: { portee: number; partieMin?: number } | null;
  /** accessoires physiques du bassin regroupés par matériau dans des BatchedMesh (un appel de dessin par matériau au lieu d'un par maillage) */
  lots?: boolean;
  /** flaques des phares seulement au-dessus de `yMin` (la plage, pas le fond du bassin), longueur de faisceau `portee` (m) */
  flaques?: { yMin: number; portee: number } | null;
  /** lignes du bitume qui s'effacent avec la distance à la caméra : début, fin (m), force 0-1 */
  fondu?: { debut: number; fin: number; force: number } | null;
  sol: { bitume: string; joints: string; jointsForce: number; grillageGris: number; grillageGain: number };
}

const tousLesMaps = maps as unknown as Record<string, any>;

const demande = (): NuitId | null => {
  if (!import.meta.env.DEV || typeof location === 'undefined') return null;
  const q = (new URLSearchParams(location.search).get('nuit') ?? '').toUpperCase();
  return q === 'A' || q === 'B' || q === 'C' || q === 'D' ? q : null;
};
export const NUIT: NuitId | null = demande();
const VAR: VarNuit | null = NUIT ? (tousLesMaps.pool.nuit?.[NUIT] as VarNuit) ?? null : null;

// 1. Réglages lus par d'autres modules (postfx lit `maps.pool.decor`, sky.ts lit `maps.pool.fond.commun`) : fusionnés à l'import,
//    avant toute installation. Sans `?nuit`, rien ne bouge.
if (VAR) {
  Object.assign(tousLesMaps.pool.decor, VAR.decor);
  Object.assign(tousLesMaps.pool.fond.commun, VAR.fond);
}

/** Environnement de la piscine pour la variante active (sinon l'environnement de base, inchangé). */
export function envNuit<T extends { brouillard: unknown; hemi: unknown; principale: unknown; pratique: { intensite: number } }>(mapId: MapId, base: T): T {
  if (!VAR || mapId !== 'pool') return base;
  return {
    ...base,
    brouillard: VAR.brouillard,
    hemi: VAR.hemi,
    principale: { type: 'directionnelle', ...VAR.principale },
    pratique: { ...base.pratique, intensite: 0 },   // la lumière de bassin n'est plus utilisée : le spot du héros la remplace
  };
}

// ---- Shader du décor -------------------------------------------------------------------------------------------------
const N_PHARES = 8;
const BSN = String.fromCharCode(10);   // saut de ligne pour les chaînes de shader
const MATS_DECOR = new Set(['M_terrain', 'M_city', 'M_props', 'M_dens', 'M_decals', 'M_dd']);

interface Uniforms {
  [k: string]: THREE.IUniform;
}

function creerUniformes(): Uniforms {
  return {
    uNuitBitume: { value: new THREE.Color() },
    uNuitJoint: { value: new THREE.Color() },
    uNuitJointForce: { value: 0 },
    uNuitGrillGris: { value: 0 },
    uNuitGrillGain: { value: 1 },
    uNuitPhareCol: { value: new THREE.Color() },
    uNuitPhareA: { value: Array.from({ length: N_PHARES }, () => new THREE.Vector4()) }, // origine xyz, tan(demi-angle)
    uNuitPhareB: { value: Array.from({ length: N_PHARES }, () => new THREE.Vector4()) }, // direction xyz, intensité
    uNuitPhareN: { value: 0 },
    uNuitDoux: { value: 0 },
    uNuitPhareYMin: { value: -99 },
    uNuitPhareTMax: { value: 58 },
    uNuitAsphMoy: { value: new THREE.Color('#6B7599') },
    uNuitAsphFade: { value: new THREE.Vector3(18, 40, 0) },
    uNuitRimCol: { value: new THREE.Color() },
    uNuitRimI: { value: 0 },
    uNuitRimW: { value: 0.7 },
    uNuitBassinCol: { value: new THREE.Color() },
    uNuitBassinGain: { value: 0 },
    uNuitBassinSol: { value: 0 },
    uNuitBassinProps: { value: 0 },
    uNuitBassinAO: { value: 0 },
    uNuitContactK: { value: 0.5 },
    uNuitPropsCol: { value: new THREE.Color('#FFFFFF') },
    uNuitContact: { value: Array.from({ length: 12 }, () => new THREE.Vector4()) },   // x, z, rayon des pieds d'accessoires
    uNuitContactN: { value: 0 },
  };
}

const DECL = /* glsl */ `
uniform vec3 uNuitBitume; uniform vec3 uNuitJoint; uniform float uNuitJointForce;
uniform float uNuitGrillGris; uniform float uNuitGrillGain;
uniform float uNuitDoux; uniform float uNuitPhareYMin; uniform float uNuitPhareTMax; uniform vec3 uNuitAsphMoy; uniform vec3 uNuitAsphFade; uniform vec3 uNuitPhareCol; uniform vec4 uNuitPhareA[${N_PHARES}]; uniform vec4 uNuitPhareB[${N_PHARES}]; uniform int uNuitPhareN;
uniform vec3 uNuitBassinCol; uniform float uNuitBassinGain; uniform float uNuitBassinSol; uniform float uNuitBassinProps; uniform float uNuitBassinAO; uniform float uNuitContactK; uniform vec3 uNuitPropsCol; uniform vec4 uNuitContact[12]; uniform int uNuitContactN;
varying vec3 vNuitPos;
`;

// Texture : atlas 1024, cellules de 256 px (u, v en fraction ; v part du haut, glTF). Carrelage : bande du haut (v < 0,25) et cellule
// du grand bain (u < 0,25, v 0,25-0,5) ; gazon : cellule u 0,5-0,75, v 0,5-0,75 ; grillage : u 0,25-0,5, v 0,75-1.
const MAP_FRAG = /* glsl */ `
#include <map_fragment>
#ifdef NUIT_TERRAIN
{
  vec2 nu = vMapUv;
  float mn = min(diffuseColor.r, min(diffuseColor.g, diffuseColor.b));
  float zoneJ = clamp(step(nu.y, 0.25) + step(nu.x, 0.25) * step(0.25, nu.y) * step(nu.y, 0.5), 0.0, 1.0);
  float jm = smoothstep(0.5, 0.85, mn) * zoneJ;
  diffuseColor.rgb = mix(diffuseColor.rgb, uNuitJoint, jm * uNuitJointForce);
  float herbe = step(0.5, nu.x) * step(nu.x, 0.75) * step(0.5, nu.y) * step(nu.y, 0.75);
  float lum = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
  diffuseColor.rgb = mix(diffuseColor.rgb, uNuitBitume * (0.5 + 1.4 * lum), herbe);
}
#endif
#ifdef NUIT_ASPHALTE
{
  float dc = length(vNuitPos - cameraPosition);
  float dr = max(max(abs(vNuitPos.x) - 18.2, abs(vNuitPos.z) - 11.7), 0.0);
  float zone = smoothstep(3.5, 6.5, dr) * (1.0 - smoothstep(21.0, 25.0, dr));   // lignes de places seulement là où les voitures sont garées
  float fl = max(smoothstep(uNuitAsphFade.x, uNuitAsphFade.y, dc), 1.0 - zone) * uNuitAsphFade.z;
  float la = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
  diffuseColor.rgb = mix(diffuseColor.rgb, uNuitAsphMoy * (0.85 + 0.3 * smoothstep(0.1, 0.3, la)), fl);   // lignes et taches s'effacent au loin : plus de quadrillage
}
#endif
#ifdef NUIT_PROPS
{
  vec2 nu = vMapUv;
  float gril = step(0.25, nu.x) * step(nu.x, 0.5) * step(0.75, nu.y);
  float l2 = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
  vec3 gris = vec3(l2) * vec3(1.0, 0.93, 0.78);
  diffuseColor.rgb = mix(diffuseColor.rgb, mix(diffuseColor.rgb, gris, uNuitGrillGris) * uNuitGrillGain, gril);
}
#endif
`;

const EMISSIVE_FRAG = /* glsl */ `
#include <emissivemap_fragment>
{
  // Phares : cônes de lumière (calculés sur la position monde : sol, accessoires et grillage s'éclairent ; sans ombre, flaques à bord net, deux tons)
  vec3 nb = vec3(0.0);
#ifndef NUIT_SANS_PHARES
  if (vNuitPos.y > uNuitPhareYMin) {
  for (int i = 0; i < ${N_PHARES}; i++) {
    if (i >= uNuitPhareN) break;
    vec4 pa = uNuitPhareA[i]; vec4 pb = uNuitPhareB[i];
    vec3 d = vNuitPos - pa.xyz;
    float t = dot(d, pb.xyz);
    if (t < 1.0 || t > uNuitPhareTMax) continue;
    float R = t * pa.w;
    vec3 rv = d - t * pb.xyz;
    float e2 = dot(rv, rv) / (R * R);
    if (e2 > 1.3) continue;                                  // loin du cône : rien à calculer
    float aa = 0.04 + uNuitDoux;                             // largeur du bord (en rayon de cône) : net, sans dérivées d'écran (moins cher)
    float e = sqrt(e2);
    float dedans = 1.0 - smoothstep(1.0 - aa, 1.0 + aa, e);
    float coeur = step(e, 0.55);
    float lointain = (1.0 / (1.0 + t * 0.025)) * (1.0 - smoothstep(uNuitPhareTMax * 0.65, uNuitPhareTMax, t));
    nb += dedans * (0.55 + 0.45 * coeur) * lointain * pb.w;
  }
  }
#endif
  float lp = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
  totalEmissiveRadiance += (vec3(lp) * 0.85 + diffuseColor.rgb * 0.15) * uNuitPhareCol * nb;   // surtout la luminance : la flaque reste jaune sur l'aqua, au lieu de virer au vert
#ifdef NUIT_TERRAIN
  // Lampes du bassin : parois (et un peu du fond) lumineuses, teintées par le carrelage
  if (uNuitBassinGain > 0.0) {
    vec3 nw = normalize(cross(dFdx(vNuitPos), dFdy(vNuitPos)));
    float dans = 1.0 - smoothstep(-0.06, 0.0, vNuitPos.y);
    float paroi = 1.0 - smoothstep(0.25, 0.65, abs(nw.y));
    float prof = smoothstep(-1.5, -0.2, vNuitPos.y);
    // ombrage doux : le fond s'assombrit près des parois, et sous chaque accessoire (ombre de contact)
    float om = 1.0;
    for (int i = 0; i < 12; i++) { if (i >= uNuitContactN) break; vec4 c = uNuitContact[i]; om *= 1.0 - uNuitContactK * (1.0 - smoothstep(c.z * 0.55, c.z * 1.45, length(vNuitPos.xz - c.xy))); }
    float mur = min(12.5 - abs(vNuitPos.x), 7.5 - abs(vNuitPos.z));
    float ao = mix(1.0, mix(0.76, 1.0, smoothstep(0.0, 3.2, mur)), uNuitBassinAO);
    totalEmissiveRadiance += diffuseColor.rgb * uNuitBassinCol * uNuitBassinGain * dans * (paroi * (0.5 + 0.5 * prof) + (1.0 - paroi) * uNuitBassinSol * om * ao);
  }
#else
  // accessoires et décalques dans le bassin : éclairés eux aussi par les lampes immergées (D)
  if (uNuitBassinGain > 0.0 && uNuitBassinProps > 0.0) {
    float dd = (1.0 - smoothstep(12.4, 12.9, abs(vNuitPos.x))) * (1.0 - smoothstep(7.3, 7.8, abs(vNuitPos.z))) * (1.0 - smoothstep(0.8, 1.6, vNuitPos.y));
    totalEmissiveRadiance += diffuseColor.rgb * uNuitPropsCol * uNuitBassinGain * uNuitBassinProps * dd;
  }
#endif
}
`;

function retoucher(mat: THREE.MeshStandardMaterial | THREE.MeshLambertMaterial, u: Uniforms, sansPhares = false): void {
  if (mat.userData.nuit) return;
  mat.userData.nuit = true;
  const terrain = mat.name === 'M_terrain', props = mat.name === 'M_props', asph = mat.name === 'M_nuit_asphalte';
  const avant = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    avant.call(mat, sh, r);
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vNuitPos;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef USE_BATCHING\nvNuitPos = (modelMatrix * batchingMatrix * vec4(transformed, 1.0)).xyz;\n#else\nvNuitPos = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#endif');
    const defs = (terrain ? '#define NUIT_TERRAIN\n' : '') + (props ? '#define NUIT_PROPS\n' : '') + (asph ? '#define NUIT_ASPHALTE\n' : '') + (sansPhares ? '#define NUIT_SANS_PHARES\n' : '');
    sh.fragmentShader = defs + sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${DECL}`)
      .replace('#include <map_fragment>', MAP_FRAG)
      .replace('#include <emissivemap_fragment>', EMISSIVE_FRAG);
  };
  mat.customProgramCacheKey = () => `nuit-${mat.name}`;
  mat.needsUpdate = true;
}

// ---- Combattants : liseré clair en pixels + lumière de remplissage du héros --------------------------------------------
// Les combattants (fighter-*) ont un MeshStandardMaterial patché par scene/fighters/loader.ts. On chaîne un second patch :
//  - liseré : fine bande claire au bord de la silhouette, largeur en pixels d'écran (N.V tombe à 0 au bord, fwidth le convertit en pixels) ;
//  - remplissage (héros seulement) : ajoute `fill` x albédo à la couleur sortante (le sweat reste rouge, les cheveux ne tournent pas au noir) ; aucune lumière dynamique, le bassin n'est pas touché.
function adapter(mat: THREE.Material, hero: boolean, u: Uniforms, fill: number): void {
  const m = mat as THREE.MeshStandardMaterial;
  if (!(m.isMeshStandardMaterial || (m as unknown as THREE.MeshToonMaterial).isMeshToonMaterial)) return;
  const fillU = m.userData.nuitFill as THREE.IUniform | undefined;
  if (fillU) { fillU.value = hero ? fill : 0; return; }
  const uf: THREE.IUniform = { value: hero ? fill : 0 };
  m.userData.nuitFill = uf;
  const avant = m.onBeforeCompile;
  m.onBeforeCompile = (sh, r) => {
    avant.call(m, sh, r);
    sh.uniforms.uNuitRimCol = u.uNuitRimCol; sh.uniforms.uNuitRimI = u.uNuitRimI; sh.uniforms.uNuitRimW = u.uNuitRimW; sh.uniforms.uNuitFill = uf;
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>' + BSN + 'uniform vec3 uNuitRimCol; uniform float uNuitRimI; uniform float uNuitRimW; uniform float uNuitFill;')
      .replace('#include <opaque_fragment>', 'float nv = clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0);' + BSN + 'float rbord = nv / max(fwidth(nv), 1e-4);' + BSN + 'outgoingLight += diffuseColor.rgb * uNuitFill;' + BSN + 'outgoingLight += uNuitRimCol * uNuitRimI * (1.0 - smoothstep(uNuitRimW, uNuitRimW + 1.0, rbord)) * step(0.0001, nv);' + BSN + '#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'nuit-combattant';
  m.needsUpdate = true;
}

// ---- Accessoires physiques : un BatchedMesh par matériau -------------------------------------------------------------------
// Chaque accessoire du .glb (piece-*) est un groupe de maillages qui bougent avec leur corps physique. Au lieu d'un appel de dessin par maillage, on les regroupe par matériau
// dans un BatchedMesh dont les matrices suivent chaque image les matrices monde des maillages d'origine ; les originaux sortent du rendu (couche 5) mais restent dans la scène :
// la physique, l'animation et la visibilité (`visible`) continuent de s'y appliquer. Les ombres passent par les BatchedMesh.
interface Lot { bm: THREE.BatchedMesh; paires: { id: number; mesh: THREE.Mesh; holder: THREE.Object3D }[] }
function construireLots(scene: THREE.Scene): Lot[] {
  const holders: THREE.Object3D[] = [];
  scene.traverse((o) => { if (o.name.startsWith('piece-') && o.parent && !o.userData.nuitLot) holders.push(o); });
  // matériaux d'origine (ceux du décor fusionné) : l'occlusion de la caméra remplace temporairement le matériau d'un accessoire par un clone translucide, qu'il ne faut pas figer dans le lot
  const originaux = new Map<string, THREE.Material>();
  scene.traverse((o) => { const m = o as THREE.Mesh; if (m.isMesh && m.name.startsWith('pool-') && !Array.isArray(m.material)) originaux.set((m.material as THREE.Material).name, m.material as THREE.Material); });
  const parMat = new Map<THREE.Material, { mesh: THREE.Mesh; holder: THREE.Object3D }[]>();
  for (const h of holders) {
    h.userData.nuitLot = true; h.updateWorldMatrix(true, true);
    h.traverse((c) => {
      const m = c as THREE.Mesh;
      if (!m.isMesh || (m as THREE.InstancedMesh).isInstancedMesh || (m as THREE.SkinnedMesh).isSkinnedMesh || Array.isArray(m.material) || m.userData.isOutline) return;
      const orig = originaux.get((m.material as THREE.Material).name);
      if (!orig) return;   // matériau sans équivalent dans le décor fusionné : l'accessoire garde son maillage
      m.userData.nuitLotOK = true;
      const a = parMat.get(orig) ?? []; a.push({ mesh: m, holder: h }); parMat.set(orig, a);
    });
  }
  const lots: Lot[] = [];
  for (const [mat, liste] of parMat) {
    let nv = 0, ni = 0; const geos: THREE.BufferGeometry[] = [];
    for (const { mesh, holder } of liste) {
      const g = mesh.geometry.clone();
      for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv') g.deleteAttribute(k);
      if (!g.getAttribute('uv')) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.getAttribute('position').count * 2), 2));
      if (!g.getAttribute('normal')) g.computeVertexNormals();
      if (!g.index) { const n = g.getAttribute('position').count; const idx = new Uint32Array(n); for (let k = 0; k < n; k++) idx[k] = k; g.setIndex(new THREE.BufferAttribute(idx, 1)); }
      holder.updateWorldMatrix(true, true);
      nv += g.getAttribute('position').count; ni += g.index!.count; geos.push(g);
    }
    const bm = new THREE.BatchedMesh(liste.length, nv, ni, mat);
    bm.frustumCulled = false; bm.perObjectFrustumCulled = true; bm.sortObjects = false; bm.raycast = () => {};
    const lit = (mat as THREE.Material).name !== 'M_ink' && (mat as THREE.Material).name !== 'M_glow' && !(mat as THREE.Material).name.startsWith('M_ink');
    bm.castShadow = lit; bm.receiveShadow = lit; bm.name = `nuit-lot-${(mat as THREE.Material).name}`;
    const paires: Lot['paires'] = [];
    liste.forEach(({ mesh, holder }, k) => {
      const gid = bm.addGeometry(geos[k]); const id = bm.addInstance(gid);
      paires.push({ id, mesh, holder });
      mesh.layers.set(5);
    });
    scene.add(bm); excludeFromOcclusion(bm);
    lots.push({ bm, paires });
  }
  return lots;
}
function majLots(lots: Lot[]): void {
  const v = new THREE.Matrix4();
  const vus = new Set<THREE.Object3D>();
  for (const l of lots) {
    for (const p of l.paires) {
      if (!vus.has(p.holder)) { p.holder.updateWorldMatrix(true, true); vus.add(p.holder); }
      let visible = true; for (let o: THREE.Object3D | null = p.mesh; o; o = o.parent) if (!o.visible) { visible = false; break; }
      l.bm.setVisibleAt(p.id, visible);
      if (visible) l.bm.setMatrixAt(p.id, v.copy(p.mesh.matrixWorld));
    }
  }
}
function libererLots(lots: Lot[], scene: THREE.Scene): void {
  for (const l of lots) { scene.remove(l.bm); l.bm.dispose(); for (const p of l.paires) p.mesh.layers.set(0); }
  lots.length = 0;
}

// ---- Rig -------------------------------------------------------------------------------------------------------------
export interface NuitHandles {
  /** Appelé à chaque changement de map, après la pile de lumières de base. */
  appliquer(mapId: MapId): void;
  /** Appelé à chaque image : suit le héros, fait vaciller un phare, retouche les matériaux dès que le décor est chargé. */
  maj(temps: number): void;
}

const aucun: NuitHandles = { appliquer() {}, maj() {} };

export function installerNuit(ctx: Ctx): NuitHandles {
  if (!VAR) return aucun;
  const v = VAR;
  const { scene, renderer } = ctx.three;
  const u = creerUniformes();
  (u.uNuitBitume.value as THREE.Color).set(v.sol.bitume);
  (u.uNuitJoint.value as THREE.Color).set(v.sol.joints);
  u.uNuitJointForce.value = v.sol.jointsForce;
  u.uNuitGrillGris.value = v.sol.grillageGris;
  u.uNuitGrillGain.value = v.sol.grillageGain;
  if (v.bassin) {
    (u.uNuitBassinCol.value as THREE.Color).set(v.bassin.couleur);
    u.uNuitBassinGain.value = v.bassin.gain;
    u.uNuitBassinSol.value = v.bassin.sol;
    u.uNuitBassinProps.value = v.bassin.props ?? 0;
    u.uNuitBassinAO.value = v.bassin.ombrage ?? 0;
    u.uNuitContactK.value = v.bassin.contact ?? 0.5;
    (u.uNuitPropsCol.value as THREE.Color).set(v.bassin.propsCouleur ?? '#FFFFFF');
  }

  if (v.fondu) u.uNuitAsphFade.value.set(v.fondu.debut, v.fondu.fin, v.fondu.force);
  if (v.rim) { (u.uNuitRimCol.value as THREE.Color).set(v.rim.couleur); u.uNuitRimI.value = v.rim.intensite; u.uNuitRimW.value = v.rim.largeur; }
  const rig = new THREE.Group();
  rig.name = 'nuit-rig';
  (window as unknown as { __nuit?: unknown }).__nuit = { u };   // outils de mesure (développement)
  scene.add(rig);

  // Vrais spots (sans ombre : une seule carte d'ombre, celle de la clé)
  const spots: THREE.SpotLight[] = [];
  const mkSpot = (t: Omit<SpotTok, 'pos' | 'cible'>): THREE.SpotLight => {
    const s = new THREE.SpotLight(t.couleur, t.intensite, 0, t.angle, t.penombre, t.decroissance);
    s.castShadow = false;
    rig.add(s, s.target);
    spots.push(s);
    return s;
  };
  for (const p of v.projecteurs) {
    const s = mkSpot(p);
    s.position.set(...p.pos);
    s.target.position.set(...p.cible);
  }
  const spotHeros = v.heros ? mkSpot(v.heros) : null;
  const spotAdv = v.adversaire ? mkSpot(v.adversaire) : null;

  // Phares : un seul maillage de cônes (dégradé le long du faisceau, deux faces : bord net), un seul instancié de lampes.
  // Avec `decor` : les cônes partent des phares des voitures (cible = point du bassin visé) ; sans : liste de cônes du token.
  let flick: { i: number } | null = null;
  if (v.anneau) void construireDecor(v.anneau, (m, sans) => retoucher(m, u, sans)).then((d) => { rig.add(d.group); (window as unknown as { __nuitDecor?: unknown }).__nuitDecor = d.stats; });
  if (v.phares) {
    const ph = v.phares;
    let liste: PhareTok[] = ph.liste ?? [];
    let lampList: Lampe[] = [];
    let poteaux: { pos: V3; cible: V3 }[] = [];
    if (v.anneau && ph.depuisVoitures) {
      const L = lampesDecor(v.anneau);
      liste = L.phares.map((p) => ({ pos: p.pos, cible: p.cible, demiAngle: ph.demiAngle ?? 0.065 }));
      lampList = L.lampes;
      poteaux = L.poteaux;
    } else {
      for (const p of liste) {
        const o = new THREE.Vector3(...p.pos), d = new THREE.Vector3(...p.cible).sub(o).normalize();
        const lat = new THREE.Vector3().crossVectors(d, new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(0.55);
        for (const s of [-1, 1]) { const c = o.clone().addScaledVector(lat, s); lampList.push({ pos: [c.x, c.y, c.z], dir: [d.x, d.y, d.z] }); }
      }
    }
    const n = Math.min(N_PHARES, liste.length);
    (u.uNuitPhareCol.value as THREE.Color).set(ph.couleur).multiplyScalar(ph.gain);
    u.uNuitPhareN.value = n;
    u.uNuitDoux.value = ph.doux ?? 0;
    if (v.flaques) { u.uNuitPhareYMin.value = v.flaques.yMin; u.uNuitPhareTMax.value = v.flaques.portee; }
    // Faisceaux : UN seul maillage (cônes des voitures + faisceaux fins des poteaux + flaques posées sur la plage), additif, deux faces, bord net.
    // Attribut aP = (opacité, début du fondu, fin du fondu en m) : le cône s'efface près de la caméra (sinon un cône tout proche remplit l'écran).
    const geos: THREE.BufferGeometry[] = [];
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), unit = new THREE.Vector3(1, 1, 1);
    const nettoyer = (g: THREE.BufferGeometry, op: number, f0: number, f1: number, fond?: (k: number) => number): THREE.BufferGeometry => {
      const pos = g.getAttribute('position'); const col = new Float32Array(pos.count * 3), ap = new Float32Array(pos.count * 3);
      for (let k = 0; k < pos.count; k++) { const c = fond ? fond(k) : 1; col[k * 3] = c; col[k * 3 + 1] = c; col[k * 3 + 2] = c; ap[k * 3] = op; ap[k * 3 + 1] = f0; ap[k * 3 + 2] = f1; }
      g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('aP', new THREE.BufferAttribute(ap, 3));
      g.deleteAttribute('uv'); g.deleteAttribute('normal');
      return g;
    };
    const cone = (o: THREE.Vector3, cible: THREE.Vector3, ang: number, long: number, op: number, f0: number, f1: number): THREE.BufferGeometry => {
      const d = cible.clone().sub(o).normalize();
      const g = new THREE.ConeGeometry(long * Math.tan(ang), long, 20, 1, true);
      g.translate(0, -long / 2, 0);                                        // pointe à l'origine, base vers -Y
      nettoyer(g, op, f0, f1, (k) => { const t = Math.min(1, -g.getAttribute('position').getY(k) / long); return 1.0 - 0.9 * t; });
      q.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d);
      g.applyMatrix4(m4.compose(o, q, unit));
      return g;
    };
    for (let i = 0; i < n; i++) {
      const p = liste[i];
      const o = new THREE.Vector3(...p.pos), c = new THREE.Vector3(...p.cible), d = c.clone().sub(o).normalize();
      u.uNuitPhareA.value[i].set(o.x, o.y, o.z, Math.tan(p.demiAngle));
      u.uNuitPhareB.value[i].set(d.x, d.y, d.z, p.gain ?? 1);
      const dist = o.distanceTo(c);
      geos.push(cone(o, c, p.demiAngle, Math.min(dist * 1.3, v.flaques ? v.flaques.portee : 1e9), ph.opacite, 12, 30));
    }
    const opP = ph.opacitePoteau ?? 0;
    if (opP > 0) for (const pt of poteaux) {
      const o = new THREE.Vector3(...pt.pos), c = new THREE.Vector3(...pt.cible), dist = o.distanceTo(c), ang = ph.demiAnglePoteau ?? 0.05;
      geos.push(cone(o, c, ang, dist * 1.25, opP, 2, 6));
      const r = Math.max(0.45, dist * ang * 1.1);                           // flaque chaude à bord net là où le faisceau touche la plage
      const disque = new THREE.CircleGeometry(r, 18); disque.rotateX(-Math.PI / 2); disque.translate(c.x, 0.05, c.z);
      geos.push(nettoyer(disque, opP * 1.6, 2, 6));
    }
    const lampes = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(ph.lampes ?? '#FFFFFF').multiplyScalar(2.5), side: THREE.DoubleSide, fog: false }), Math.max(1, lampList.length));
    lampes.frustumCulled = false; lampes.raycast = () => {};
    const sc = new THREE.Vector3();
    lampList.forEach((l, i) => {   // phares de voiture : petits rectangles ; lampes de poteau : panneau lumineux plus large
      const qd = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...l.dir).normalize());
      lampes.setMatrixAt(i, m4.compose(new THREE.Vector3(...l.pos), qd, l.pole ? sc.set(0.95, 0.55, 1) : sc.set(0.55, 0.34, 1)));
    });
    lampes.count = lampList.length; lampes.visible = !!ph.lampes;
    if (geos.length) {
      const faisceaux = new THREE.Mesh(mergeGeometries(geos, false)!, new THREE.ShaderMaterial({
        uniforms: { uCol: { value: new THREE.Color(ph.couleur) } },
        vertexShader: 'attribute vec3 color; attribute vec3 aP; varying float vT; varying float vD; varying vec3 vP; void main(){ vT = color.r; vP = aP; vec4 mv = modelViewMatrix * vec4(position, 1.0); vD = length(mv.xyz); gl_Position = projectionMatrix * mv; }',
        fragmentShader: 'uniform vec3 uCol; varying float vT; varying float vD; varying vec3 vP; void main(){ float a = vP.x * vT * smoothstep(vP.y, vP.z, vD); if (a < 0.0015) discard; gl_FragColor = vec4(uCol * a, 1.0); }',
        transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      }));
      faisceaux.frustumCulled = false; faisceaux.renderOrder = 5; faisceaux.raycast = () => {};
      rig.add(faisceaux);
    }
    rig.add(lampes);
    flick = { i: Math.min(n - 1, ph.calage) };
  }

  let compteur = 0, trame = 0;
  const pieces: { h: THREE.Object3D; r: number }[] = [];
  const lissee = new THREE.Vector3();
  const lissee2 = new THREE.Vector3();
  let retouches = 0;
  function retoucherDecor(): void {
    scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const mat = m.material as THREE.MeshStandardMaterial;
      if (mat && !Array.isArray(mat) && mat.isMeshStandardMaterial && MATS_DECOR.has(mat.name) && !mat.userData.nuit) { retoucher(mat, u); retouches++; }
    });
  }

  /** Carte d'ombre : combattants et décor fusionné gardent leur ombre ; un accessoire physique ne projette la sienne que s'il est à moins de `portee` m d'un combattant. */
  function limiterOmbres(portee: number | null, partieMin = 0): void {
    const cs: THREE.Vector3[] = [];
    scene.traverse((o) => { if (o.name.startsWith('fighter-') && !o.name.includes('/') && o.parent === scene) cs.push(o.getWorldPosition(new THREE.Vector3())); });
    const w = new THREE.Vector3();
    scene.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh || m.userData.isOutline) return;
      if (m.userData.nuitCast0 === undefined) m.userData.nuitCast0 = m.castShadow;
      if (!m.userData.nuitCast0) return;
      let p: THREE.Object3D | null = o;
      while (p && !p.name.startsWith('piece-') && !p.name.startsWith('fighter-')) p = p.parent;
      if (p && p.name.startsWith('fighter-')) {   // combattant : les petites parties (mains, pointes de cheveux, bouts d'accessoire) ne projettent pas d'ombre, le corps et la tête oui
        if (portee === null) { m.castShadow = true; return; }
        if (m.geometry.boundingSphere === null) m.geometry.computeBoundingSphere();
        m.getWorldScale(w);
        m.castShadow = m.geometry.boundingSphere!.radius * Math.max(w.x, w.y, w.z) >= partieMin;
        return;
      }
      if (!p) return;
      if (portee === null) { m.castShadow = true; return; }
      p.getWorldPosition(w);
      m.castShadow = cs.some((c) => Math.hypot(c.x - w.x, c.z - w.z) <= portee);
    });
  }

  let actif = false;
  const lots: Lot[] = [];
  let lotsEssais = 0;
  return {
    appliquer(mapId) {
      actif = mapId === 'pool';
      rig.visible = actif;
      for (const s of spots) s.visible = actif;
      renderer.toneMappingExposure = actif ? v.exposition : rendu.exposition;
      scene.environmentIntensity = actif ? v.environnement : rendu.environnement;
      // carte d'ombre de la clé : 1024 la nuit (4 fois moins de pixels d'ombre) pour compenser le coût des spots et des flaques
      scene.traverse((o) => { const l = o as THREE.DirectionalLight; if (l.isDirectionalLight && l.castShadow) { const t = actif ? Math.round(rendu.ombres.taille / 2) : rendu.ombres.taille; if (l.shadow.mapSize.x !== t) { l.shadow.mapSize.set(t, t); l.shadow.map?.dispose(); l.shadow.map = null; } } });
      // la lumière « pratique » de la map (intensité 0 ici) alourdirait le shader pour rien : cachée la nuit
      scene.traverse((o) => { if ((o as THREE.PointLight).isPointLight && o.parent === scene) o.visible = !actif; });
      libererLots(lots, scene); lotsEssais = 0;
      pieces.length = 0; u.uNuitContactN.value = 0;
      if (!actif) limiterOmbres(null);
      if (actif) retoucherDecor();
    },
    maj(temps) {
      if (!actif) return;
      trame++;
      if (v.bassin?.ombrage) {   // ombres de contact : les accessoires physiques du bassin (pièces du .glb), suivies à chaque image
        if (pieces.length === 0 && trame % 30 === 1) scene.traverse((o) => { if (!o.name.startsWith('piece-') || pieces.length >= 12) return; const b = new THREE.Box3().setFromObject(o); const c = b.getCenter(new THREE.Vector3()), z = b.getSize(new THREE.Vector3()); if (Math.abs(c.x) < 12.8 && Math.abs(c.z) < 7.8 && c.y < 1.6) pieces.push({ h: o, r: Math.max(z.x, z.z) / 2 + 0.2 }); });
        pieces.forEach((pc, i) => u.uNuitContact.value[i].set(pc.h.position.x, pc.h.position.z, pc.r, 0));
        u.uNuitContactN.value = pieces.length;
      }
      if ((v.rim || v.fill) && (++compteur % 20 === 1)) scene.traverse((o) => {   // combattants : liseré et remplissage du héros (le joueur 0)
        if (!o.name.startsWith('fighter-') || o.name.includes('/') || o.parent !== scene) return;
        const hero = o.name.endsWith('-p0');
        o.traverse((c) => { const mm = c as THREE.Mesh; if (!mm.isMesh || mm.userData.isOutline) return; const mt = mm.material as THREE.Material | THREE.Material[]; if (Array.isArray(mt)) return; adapter(mt, hero, u, v.fill?.intensite ?? 0); });
      });
      if (v.ombres && trame % 10 === 2) limiterOmbres(v.ombres.portee, v.ombres.partieMin ?? 0);
      if (v.lots) {
        if (lots.length === 0 && lotsEssais < 40 && trame % 15 === 3 && window.__mapInfo?.()?.loaded) { lotsEssais++; const l = construireLots(scene); lots.push(...l); (window as unknown as { __nuitLots?: number }).__nuitLots = l.length; }
        else if (lots.length) majLots(lots);
      }
      if (retouches < MATS_DECOR.size) retoucherDecor();
      const h = ctx.state.players[0]?.pos;
      if (spotHeros && h && v.heros) {
        lissee.lerp(new THREE.Vector3(h[0], h[1], h[2]), 0.25);
        spotHeros.position.set(lissee.x, lissee.y + v.heros.hauteur, lissee.z);
        spotHeros.target.position.set(lissee.x, lissee.y, lissee.z);
      }
      const a = ctx.state.players[1]?.pos;
      if (spotAdv && a && v.adversaire) {
        lissee2.lerp(new THREE.Vector3(a[0], a[1], a[2]), 0.25);
        spotAdv.position.set(lissee2.x, lissee2.y + v.adversaire.hauteur, lissee2.z);
        spotAdv.target.position.set(lissee2.x, lissee2.y, lissee2.z);
      }
      if (flick && v.phares) {                    // un phare qui cale : sa flaque vacille
        const base = 1;
        const c = Math.sin(temps * 2.1) * Math.sin(temps * 0.83 + 2.0);
        u.uNuitPhareB.value[flick.i].w = base * (c > 0.55 ? 0.35 + 0.65 * Math.abs(Math.sin(temps * 31)) : 1);
      }
    },
  };
}
