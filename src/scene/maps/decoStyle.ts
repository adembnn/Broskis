// Lot style #13 : variantes de style du décor du gymnase, derrière ?deco=A|B|C (TEMPORAIRE, pour la planche de choix d'Adem).
//  A : décor peint calme (PBR mat, sans contour), moins saturé que les combattants (défaut)
//  B : tout le décor en toon 3 tons + contour d'encre
//  C : toon + contour d'encre seulement sur les pièces interactives (phys_/break_/move_), le reste en A
import * as THREE from 'three';
import { rendu } from '../../art/tokens.js';
import { addOutline, makeGradientMap } from '../render/toon';

export type DecoVariant = 'A' | 'B' | 'C';

export function decoVariant(): DecoVariant {
  const v = new URLSearchParams(location.search).get('deco')?.toUpperCase();
  return v === 'B' || v === 'C' ? v : 'A';
}

const DECOR_SAT = 0.8; // le décor reste en retrait des combattants (saturation écran ≈ 0,95 après postfx)
const TOON_FLOOR = 0.7; // palier sombre de la rampe toon du décor (0,35 des persos rendait la salle noire : le toon ne reçoit pas l'environnement)
const TOON_GAIN = 2.6; // le toon ne reçoit pas l'environnement (PBR : 0,3) ni l'hémisphère de la même façon : on compense pour garder la luminosité de A
const TAGGED = /^(phys|break|move)_/;

/** Désature le matériau après les couleurs de sommet (color_fragment), ce que `applyGrade` de materials.ts ne fait pas. */
function calm(mat: THREE.MeshStandardMaterial, sat: number): THREE.MeshStandardMaterial {
  const uSat = { value: sat };
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uSat = uSat;
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uSat;')
      .replace('#include <color_fragment>', `#include <color_fragment>
        { float l = dot(diffuseColor.rgb, vec3(0.299, 0.587, 0.114)); diffuseColor.rgb = mix(vec3(l), diffuseColor.rgb, uSat); }`);
  };
  mat.customProgramCacheKey = () => `deco-calm-${sat.toFixed(2)}`;
  mat.needsUpdate = true;
  return mat;
}

const toonCache = new Map<string, THREE.MeshToonMaterial>();
function toToon(src: THREE.Material): THREE.MeshToonMaterial {
  const b = src as THREE.MeshStandardMaterial;
  const hit = toonCache.get(b.uuid);
  if (hit) return hit;
  const m = new THREE.MeshToonMaterial({
    color: (b.color ? b.color.clone() : new THREE.Color(0xffffff)).multiplyScalar(TOON_GAIN),
    vertexColors: b.vertexColors === true,
    map: b.map ?? null,
    gradientMap: makeGradientMap(rendu.paliers.heros, TOON_FLOOR),
    transparent: b.transparent, opacity: b.opacity ?? 1, side: b.side ?? THREE.FrontSide, alphaTest: b.alphaTest ?? 0,
  });
  if (b.emissive) { m.emissive.copy(b.emissive); m.emissiveIntensity = b.emissiveIntensity ?? 1; }
  m.name = `deco-toon(${b.name})`;
  toonCache.set(b.uuid, m);
  return m;
}

const calmCache = new Map<string, THREE.MeshStandardMaterial>();
function toCalm(src: THREE.Material): THREE.Material {
  const b = src as THREE.MeshStandardMaterial;
  if (!b.isMeshStandardMaterial) return src;
  const hit = calmCache.get(b.uuid);
  if (hit) return hit;
  const m = calm(b.clone(), DECOR_SAT);
  calmCache.set(b.uuid, m);
  return m;
}

function insideTagged(o: THREE.Object3D, root: THREE.Object3D): boolean {
  for (let p: THREE.Object3D | null = o; p && p !== root; p = p.parent) if (TAGGED.test(p.name)) return true;
  return false;
}

/** Applique la variante au sous-arbre du glb du gymnase (appelé après `instantiate`). */
export function applyDecoVariant(root: THREE.Object3D, variant: DecoVariant = decoVariant()): void {
  const inks: THREE.Mesh[] = [];
  root.traverse((o) => {
    const mesh = o as THREE.Mesh;
    if (!mesh.isMesh || mesh.userData.isOutline) return;
    const interactive = insideTagged(mesh, root);
    const toon = variant === 'B' || (variant === 'C' && interactive);
    const swap = (m: THREE.Material) => (toon ? toToon(m) : toCalm(m));
    mesh.material = Array.isArray(mesh.material) ? mesh.material.map(swap) : swap(mesh.material);
    if (toon) inks.push(mesh);
  });
  for (const m of inks) addOutline(m, rendu.contour.epaisseur.prop);
}
