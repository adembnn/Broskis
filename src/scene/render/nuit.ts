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
const N_PHARES = 12;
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
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvNuitPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    const defs = (terrain ? '#define NUIT_TERRAIN\n' : '') + (props ? '#define NUIT_PROPS\n' : '') + (asph ? '#define NUIT_ASPHALTE\n' : '') + (sansPhares ? '#define NUIT_SANS_PHARES\n' : '');
    sh.fragmentShader = defs + sh.fragmentShader
      .replace('#include <common>', `#include <common>\n${DECL}`)
      .replace('#include <map_fragment>', MAP_FRAG)
      .replace('#include <emissivemap_fragment>', EMISSIVE_FRAG);
  };
  mat.customProgramCacheKey = () => `nuit-${mat.name}`;
  mat.needsUpdate = true;
}

// ---- Liseré clair des combattants -----------------------------------------------------------------------------------
// MeshToonMaterial des combattants (fighter-*) : une fine bande claire au bord de la silhouette (produit scalaire normale / vue), pour les détacher du sol clair.
// largeur : seuil de 1 - N.V (plus petit = bande plus épaisse) ; intensité et couleur : tokens.
function liserer(mat: THREE.MeshToonMaterial, u: Uniforms): void {
  if (mat.userData.nuitRim) return;
  mat.userData.nuitRim = true;
  const avant = mat.onBeforeCompile;
  mat.onBeforeCompile = (sh, r) => {
    avant.call(mat, sh, r);
    sh.uniforms.uNuitRimCol = u.uNuitRimCol; sh.uniforms.uNuitRimI = u.uNuitRimI; sh.uniforms.uNuitRimW = u.uNuitRimW;
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uNuitRimCol; uniform float uNuitRimI; uniform float uNuitRimW;')
      .replace('#include <opaque_fragment>', 'float nv = clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0);\nfloat rbord = nv / max(fwidth(nv), 1e-4);   // distance au bord de la silhouette, en pixels d\'écran (N.V tombe à 0 sur le bord)\noutgoingLight += uNuitRimCol * uNuitRimI * (1.0 - smoothstep(uNuitRimW, uNuitRimW + 1.0, rbord)) * step(0.0001, nv);\n#include <opaque_fragment>');
  };
  const cle = mat.customProgramCacheKey?.bind(mat);
  mat.customProgramCacheKey = () => (cle ? cle() : '') + 'nuit-rim';
  mat.needsUpdate = true;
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
    if (v.anneau && ph.depuisVoitures) {
      const L = lampesDecor(v.anneau);
      liste = L.phares.map((p) => ({ pos: p.pos, cible: p.cible, pole: p.pole, demiAngle: p.pole ? (ph.demiAnglePoteau ?? 0.16) : (ph.demiAngle ?? 0.065), gain: p.pole ? (ph.gainPoteau ?? 1) : 1 }));
      lampList = L.lampes;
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
    const cones: THREE.BufferGeometry[] = [], conesPot: THREE.BufferGeometry[] = [];
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), unit = new THREE.Vector3(1, 1, 1);
    for (let i = 0; i < n; i++) {
      const p = liste[i];
      const o = new THREE.Vector3(...p.pos), d = new THREE.Vector3(...p.cible).sub(o).normalize();
      u.uNuitPhareA.value[i].set(o.x, o.y, o.z, Math.tan(p.demiAngle));
      u.uNuitPhareB.value[i].set(d.x, d.y, d.z, p.gain ?? 1);
      const dist = new THREE.Vector3(...p.cible).distanceTo(o);
      const L = p.pole ? dist * 1.55 : Math.min(dist * 1.3, v.flaques ? v.flaques.portee : 1e9);   // projecteur de poteau : le cône dépasse la plage et passe au-dessus du bassin
      const g = new THREE.ConeGeometry(L * Math.tan(p.demiAngle), L, 20, 1, true);
      g.translate(0, -L / 2, 0);                                        // pointe à l'origine, base vers -Y
      const pos = g.getAttribute('position'), col = new Float32Array(pos.count * 3);
      for (let k = 0; k < pos.count; k++) { const t = Math.min(1, -pos.getY(k) / L); const c = 1.0 - 0.9 * t; col[k * 3] = c; col[k * 3 + 1] = c; col[k * 3 + 2] = c; }
      g.setAttribute('color', new THREE.BufferAttribute(col, 3));
      q.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d);
      g.applyMatrix4(m4.compose(o, q, unit));
      g.deleteAttribute('uv');
      (p.pole ? conesPot : cones).push(g);
    }
    const lampes = new THREE.InstancedMesh(new THREE.CircleGeometry(0.3, 16), new THREE.MeshBasicMaterial({ color: new THREE.Color(ph.lampes ?? '#000000').multiplyScalar(2.2), side: THREE.DoubleSide, fog: false }), Math.max(1, lampList.length));
    lampes.frustumCulled = false;
    const lampesPot = new THREE.InstancedMesh(new THREE.PlaneGeometry(1.0, 0.62), new THREE.MeshBasicMaterial({ color: new THREE.Color(ph.lampes ?? '#FFFFFF').multiplyScalar(2.6), side: THREE.DoubleSide, fog: false }), Math.max(1, lampList.length));
    lampesPot.frustumCulled = false; lampesPot.raycast = () => {};
    let nPot = 0;
    lampList.forEach((l, i) => {
      if (l.pole) { const qp = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...l.dir).normalize()); lampesPot.setMatrixAt(nPot++, m4.compose(new THREE.Vector3(...l.pos), qp, unit)); lampes.setMatrixAt(i, m4.compose(new THREE.Vector3(0, -50, 0), qp, unit)); return; }   // lampe de poteau : panneau lumineux visible, pas un disque

      const qd = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...l.dir).normalize());
      lampes.setMatrixAt(i, m4.compose(new THREE.Vector3(...l.pos), qd, unit));
    });
    lampes.count = lampList.length; lampesPot.count = nPot; lampesPot.visible = !!ph.lampes;
    // Faisceau : additif, deux faces (bord net), dégradé le long du cône (attribut color.r), effacé près de la caméra (sinon un cône tout proche remplit l'écran)
    const faisceau = (geos: THREE.BufferGeometry[], op: number, fondu: [number, number]): THREE.Mesh | null => {
      if (!geos.length) return null;
      const m = new THREE.Mesh(mergeGeometries(geos, false)!, new THREE.ShaderMaterial({
        uniforms: { uCol: { value: new THREE.Color(ph.couleur) }, uOp: { value: op }, uFondu: { value: new THREE.Vector2(...fondu) } },
        vertexShader: 'attribute vec3 color; varying float vT; varying float vD; void main(){ vT = color.r; vec4 mv = modelViewMatrix * vec4(position, 1.0); vD = length(mv.xyz); gl_Position = projectionMatrix * mv; }',
        fragmentShader: 'uniform vec3 uCol; uniform float uOp; uniform vec2 uFondu; varying float vT; varying float vD; void main(){ float a = uOp * vT * smoothstep(uFondu.x, uFondu.y, vD); if (a < 0.0015) discard; gl_FragColor = vec4(uCol * a, 1.0); }',
        transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
      }));
      m.frustumCulled = false; m.renderOrder = 5; m.raycast = () => {};
      return m;
    };
    const fv = faisceau(cones, ph.opacite, [12, 30]); if (fv) fv.visible = ph.opacite > 0;
    const fp = faisceau(conesPot, ph.opacitePoteau ?? ph.opacite, [5, 12]); if (fp) fp.visible = (ph.opacitePoteau ?? ph.opacite) > 0;
    lampes.raycast = () => {};
    lampes.visible = !!ph.lampes;
    for (const m of [fv, fp]) if (m) rig.add(m);
    rig.add(lampes, lampesPot);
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

  let actif = false;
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
      pieces.length = 0; u.uNuitContactN.value = 0;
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
      if (v.rim && (++compteur % 20 === 1)) scene.traverse((o) => { if (!o.name.startsWith('fighter-')) return; o.traverse((c) => { const m = (c as THREE.Mesh).material as THREE.Material | undefined; if (m && (m as THREE.MeshToonMaterial).isMeshToonMaterial) liserer(m as THREE.MeshToonMaterial, u); }); });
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
