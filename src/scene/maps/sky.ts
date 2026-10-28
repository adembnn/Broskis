// Lot LSKY : fond panoramique peint de chaque arène (image générée par tools/sky/generate-panos.mjs).
// Une seule texture par map (≈ 300 Ko en WebP) remplace le ciel dégradé et le décor lointain en 3D : un vrai
// « lieu » derrière l'arène pour 3 appels de dessin (paroi + 2 bouchons), quelle que soit la direction.
// Projection : un grand cylindre centré sur l'arène, vu de l'intérieur, où la peinture fait `repetitions` fois
// le tour (2 = une copie par demi-tour : deux fois plus de détail qu'un équirectangulaire 360°, et les deux
// vues de l'écran scindé, dos à dos, voient le même paysage). Le haut et le bas se ferment sur la couleur
// moyenne de la première et de la dernière rangée (bouchons, `haut` et `bas` dans les tokens).
// Réglages : tokens.js `maps.<map>.panorama`. Ni brouillard, ni raycast, ni occlusion. Le tone mapping (ACES) du jeu
// s'applique quand même : le monde est dessiné dans une cible intermédiaire, puis OutputPass tone-mappe toute l'image, fond compris.
//
// Mode « bande ouverte » (piscine, fiche #13, recherche R-M) : activé par `pied` dans les tokens. Un seul cylindre ouvert (un
// appel de dessin, pas de bouchons) de rayon `rayon` ; la ligne `horizon` de l'image (fraction de sa hauteur depuis le haut) est
// posée à l'élévation `pied` (degrés) vue de la hauteur d'œil ; sous l'image, une jupe étire sa dernière rangée vers le bas et
// un ciel étire sa première rangée vers le haut (bord de texture répété) : rien ne reste vide entre le sol 3D et l'image, ni au-dessus. `vignette` : la vignette de postfx est
// compensée dans le fond (division par le même facteur, calculé avec le viewport de la vue en cours).
// Les éclairs du galion multiplient `intensite` via `setSkyFlash`.
import * as THREE from 'three';
import { maps } from '../../art/tokens.js';
import type { MapId } from '../../core/types';
import { excludeFromOcclusion } from '../registry';

interface PanoramaTokens {
  image: string; rotation: number; intensite: number; repetitions: number;
  horizon: number; haut: string; bas: string; // horizon : fraction de la hauteur de l'image, depuis le haut
  chroma: number; // saturation visée À L'ÉCRAN (1 = celle de la peinture), après l'étalonnage de postfx
  brume: number;  // part de la couleur du brouillard mêlée à la peinture : le fond et la 3D lointaine se fondent
  // Mode « bande ouverte » (tous facultatifs ; `pied` seul l'active) :
  rayon?: number;       // m (défaut 300)
  pied?: number;        // degrés : élévation de la ligne `horizon` de l'image, vue de `hauteurOeil`
  hauteurOeil?: number; // m (défaut 3,6 : caméra de jeu)
  jupe?: number;        // m de jupe sous l'image (défaut 120)
  ciel?: number;        // m de ciel au-dessus de l'image : sa première rangée est étirée (défaut 150)
  vignette?: number;    // `decor.vignette` de postfx à compenser dans le fond (0 ou absent = pas de compensation)
}
/** Candidats de fond de la piscine : `?fond=c1..c8`, développement seulement (comparaison dans le moteur). */
interface FondsDev { commun: Partial<PanoramaTokens>; candidats: Record<string, Partial<PanoramaTokens> & { image: string }> }
type MapSkyTokens = {
  panorama?: PanoramaTokens; fond?: FondsDev; decor?: { saturation?: number }; brouillard?: { couleur: string };
  eclair?: { fond: string; facteur: number };
};
/** Plafond du flash d'éclair sur le panorama (au-delà, le bloom lave l'image). */
const ECLAIR_MAX = 1.8;

/** Rayon du cylindre (m) : loin devant l'arène (parallaxe faible), dans le plan lointain de la caméra (400). */
const RAYON = 300;
const loader = new THREE.TextureLoader();
let root: THREE.Mesh | null = null;
let demande = 0; // ignore une image arrivée après un changement de map
let base = 1;

function tokens(mapId: MapId): MapSkyTokens | undefined {
  return (maps as unknown as Record<string, MapSkyTokens>)[mapId];
}

/** Panorama de la map ; en développement, `?fond=c4` (piscine) choisit un candidat de `maps.pool.fond.candidats`. */
function panoramaDe(t: MapSkyTokens | undefined): PanoramaTokens | undefined {
  if (import.meta.env.DEV && t?.fond) {
    const q = new URLSearchParams(location.search);
    const c = q.get('fond');
    // Candidat connu des tokens (c4) ou, sinon, fichier posé par convention dans public/assets/sky/piscine/fond-<cN>.webp : ses réglages
    // viennent alors de l'URL (`&horizon=` fraction de la hauteur de l'image depuis le haut, `&rep=`, `&pied=`, `&intensite=`, `&chroma=`).
    const cand = c ? (t.fond.candidats[c] ?? (/^c\d+$/.test(c) ? { image: `/assets/sky/piscine/fond-${c}.webp`, repetitions: 4, horizon: 0.95 } : undefined)) : undefined;
    if (cand) {
      const p = { ...(t.fond.commun as PanoramaTokens), ...cand } as PanoramaTokens;
      // Réglage à l'œil : `&rep=` (copies sur un tour), `&pied=` (degrés), `&rot=` (degrés), `&intensite=`, `&chroma=`, `&vig=`.
      const num = (k: string): number | null => { const v = q.get(k); return v !== null && v !== '' && Number.isFinite(+v) ? +v : null; };
      p.repetitions = num('rep') ?? p.repetitions;
      p.horizon = num('horizon') ?? p.horizon;
      p.pied = num('pied') ?? p.pied;
      p.rotation = THREE.MathUtils.degToRad(num('rot') ?? THREE.MathUtils.radToDeg(p.rotation));
      p.intensite = num('intensite') ?? p.intensite;
      p.chroma = num('chroma') ?? p.chroma;
      p.vignette = num('vig') ?? p.vignette; // 0 = pas de compensation (essai A/B)
      return p;
    }
  }
  return t?.panorama;
}

/** L'étalonnage final (postfx) désature toute l'image de `decor.saturation` : la peinture est compensée ici
 *  (même formule inversée, luminance conservée) pour arriver à `chroma` à l'écran. Avec `vignette` > 0, la vignette de
 *  postfx est aussi compensée ; renvoie alors le viewport (pixels) que `onBeforeRender` doit mettre à jour à chaque vue. */
function compenser(mat: THREE.MeshBasicMaterial, sat: number, brume: THREE.Color, part: number, vignette = 0): THREE.Vector4 | null {
  const vp = vignette > 0 ? new THREE.Vector4(0, 0, 1, 1) : null;
  if (vp) mat.customProgramCacheKey = () => 'lsky-vignette'; // un programme distinct de celui des autres maps
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uSkySat = { value: sat };
    shader.uniforms.uBrume = { value: brume };
    shader.uniforms.uPart = { value: part };
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uSkySat;\nuniform vec3 uBrume;\nuniform float uPart;')
      .replace('#include <map_fragment>', `#include <map_fragment>
  diffuseColor.rgb = max(mix(vec3(dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114))), diffuseColor.rgb, uSkySat), 0.0);
  diffuseColor.rgb = mix(diffuseColor.rgb, uBrume, uPart);`);
    if (vp) {
      // Même formule que la vignette de render/postfx.ts (décalage 1, centrée sur la vue), inversée : le fond arrive à l'écran tel que peint.
      shader.uniforms.uVigVp = { value: vp };
      shader.uniforms.uVigDark = { value: vignette };
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec4 uVigVp;\nuniform float uVigDark;')
        .replace('#include <map_fragment>', `#include <map_fragment>
  vec2 vgUv = (gl_FragCoord.xy - uVigVp.xy) / uVigVp.zw - vec2(0.5);
  diffuseColor.rgb /= max(1.0 - dot(vgUv, vgUv) * uVigDark, 0.3);`);
    }
  };
  return vp;
}

function fondMat(color: THREE.ColorRepresentation, map: THREE.Texture | null = null): THREE.MeshBasicMaterial {
  return new THREE.MeshBasicMaterial({ color, map, side: THREE.BackSide, fog: false, toneMapped: false, depthWrite: false });
}

/** Pose le panorama de la map (asynchrone) ; libère le précédent. */
export function applySky(scene: THREE.Scene, mapId: MapId): void {
  clearSky();
  const t = tokens(mapId);
  const p = panoramaDe(t);
  if (!p) return;
  const sat = p.chroma / Math.max(0.2, t?.decor?.saturation ?? 1);
  const n = ++demande;
  loader.load(p.image, (tex) => {
    if (n !== demande) { tex.dispose(); return; }
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = THREE.RepeatWrapping;
    tex.repeat.x = -p.repetitions; // vu de l'intérieur : on retourne l'image pour qu'elle se lise à l'endroit
    const ouvert = p.pied !== undefined;
    tex.anisotropy = ouvert ? 2 : 4; // le mur est presque perpendiculaire au regard : 4 ne sert à rien ici (R-M §8)
    const img = tex.image as { width: number; height: number };
    const rayon = p.rayon ?? RAYON;
    // Hauteur du cylindre : garde les proportions de la peinture (un tour = `repetitions` largeurs d'image).
    const h = (2 * Math.PI * rayon / p.repetitions) * (img.height / img.width);
    const brume = new THREE.Color(t?.brouillard?.couleur ?? '#ffffff');
    base = p.intensite;
    let vp: THREE.Vector4 | null = null;
    if (!ouvert) {
      const geo = new THREE.CylinderGeometry(rayon, rayon, h, 96, 1, false);
      const mats = [fondMat(0xffffff, tex), fondMat(p.haut), fondMat(p.bas)];
      for (const m of mats) compenser(m, sat, brume, p.brume);
      for (const m of mats) m.color.multiplyScalar(base);
      mats[0].userData.teinte = 0xffffff;
      mats[1].userData.teinte = p.haut;
      mats[2].userData.teinte = p.bas;
      root = new THREE.Mesh(geo, mats);
      // L'horizon peint tombe à hauteur de l'arène (y = 0).
      root.position.y = (p.horizon - 0.5) * h;
    } else {
      // Bande ouverte : la ligne `horizon` de l'image est posée à l'élévation `pied` ; la jupe répète la dernière rangée vers le bas.
      const jupe = p.jupe ?? 120;
      const ciel = p.ciel ?? 150;
      const hTot = h + jupe + ciel;
      const geo = new THREE.CylinderGeometry(rayon, rayon, hTot, 96, 1, true);
      tex.repeat.y = hTot / h; // v' = v·hTot/h − jupe/h : v' = 0 au bas de l'image, 1 à son haut ; < 0 ou > 1 : bord répété (jupe, ciel)
      tex.offset.y = -jupe / h;
      const mat = fondMat(0xffffff, tex);
      vp = compenser(mat, sat, brume, p.brume, p.vignette ?? 0);
      mat.color.multiplyScalar(base);
      mat.userData.teinte = 0xffffff;
      root = new THREE.Mesh(geo, [mat]);
      const oeil = p.hauteurOeil ?? 3.6;
      const yPied = oeil + rayon * Math.tan(THREE.MathUtils.degToRad(p.pied!));
      root.position.y = yPied + p.horizon * h - jupe - h + hTot / 2; // le haut de l'image est à `horizon · h` au-dessus de la ligne des pieds
    }
    root.name = 'lsky-panorama';
    root.rotation.y = p.rotation;
    root.renderOrder = -1000;
    root.frustumCulled = false;
    root.raycast = () => {};
    // Éclairs (galion) : render/environment.ts passe le fond à `eclair.fond` pendant le flash ; le fond étant
    // caché par le panorama, on reporte ce flash sur la peinture elle-même.
    const eclair = t?.eclair ? new THREE.Color(t.eclair.fond) : null;
    const flash = Math.min(ECLAIR_MAX, t?.eclair?.facteur ?? 1);
    let actif = 1;
    root.onBeforeRender = (renderer, sc) => {
      if (vp) renderer.getCurrentViewport(vp); // viewport (pixels) de la vue en cours, pour compenser la vignette
      const f = eclair && sc.background instanceof THREE.Color && sc.background.equals(eclair) ? flash : 1;
      if (f !== actif) { actif = f; setSkyFlash(f); }
    };
    excludeFromOcclusion(root);
    scene.add(root);
  });
}

/** Éclair : multiplie la luminosité du panorama (1 = normal). */
export function setSkyFlash(facteur: number): void {
  if (!root) return;
  for (const m of root.material as THREE.MeshBasicMaterial[]) m.color.set(m.userData.teinte).multiplyScalar(base * facteur);
}

/** Retire et libère le panorama courant (changement de map). */
export function clearSky(): void {
  demande++;
  if (!root) return;
  root.removeFromParent();
  root.geometry.dispose();
  for (const m of root.material as THREE.MeshBasicMaterial[]) { m.map?.dispose(); m.dispose(); }
  root = null;
}
