// Chargement KayKit : GLTFLoader + décodeur meshopt (obligatoire, EXT_meshopt_compression), SkeletonUtils.clone
// pour instancier plusieurs fois le même perso (public/assets/characters, voir manifest.json).
import * as THREE from 'three';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import type { FighterDef, ModelId, PlayerId } from '../../core/types';
import { addVinylShells, type VinylShells } from '../render/toon';
import { teamColor } from '../team';
import { loadGltf } from '../gltf-cache';

/** modèle 'custom' + glbUrl (vedettes LP2) → ce GLB ; 'custom' sans glbUrl (photo en direct, LP) → corps par défaut. */
export function resolveModelUrl(fighter: Pick<FighterDef, 'model' | 'glbUrl'>): string {
  if (fighter.model === 'custom' && fighter.glbUrl) return fighter.glbUrl;
  const model: ModelId = fighter.model === 'custom' ? 'knight' : fighter.model;
  return `/assets/characters/${model}.glb`;
}

// Clips de déplacement du pack KayKit Rig_Medium (même squelette que les persos) : le saut en 3 temps
// (impulsion → en l'air → réception) que les GLB persos n'ont pas (ils n'ont qu'un « jump » complet).
// Même fichier que celui du pack (animation/pack.ts) : le cache partagé ne le télécharge qu'une fois.
const MOVEMENT_PACK_URL = '/assets/packs/animations/Rig_Medium_MovementBasic.glb';
const MOVEMENT_CLIPS: Record<string, string> = { Jump_Start: 'jumpStart', Jump_Idle: 'jumpAir', Jump_Land: 'jumpLand' };
let movementClips: Promise<THREE.AnimationClip[]> | null = null;

/** Charge une fois les clips de saut du pack. On ne garde que les rotations (+ la translation des hanches pour
 * l'accroupi) : les translations des autres os et de `root` décaleraient le corps ou doubleraient la physique. */
export function loadMovementClips(): Promise<THREE.AnimationClip[]> {
  if (!movementClips) {
    movementClips = loadGltf(MOVEMENT_PACK_URL)
      .then((gltf) => gltf.animations
        .filter((c) => MOVEMENT_CLIPS[c.name])
        .map((c) => {
          const clip = c.clone();
          clip.name = MOVEMENT_CLIPS[c.name];
          clip.tracks = clip.tracks.filter((t) => t.name.endsWith('.quaternion') || t.name === 'hips.position');
          return clip;
        }))
      .catch((e) => { console.error('[fighters] clips de saut', e); return []; });
  }
  return movementClips;
}

/** Masque les armes/boucliers d'origine (mesh attaché à handslot.l/handslot.r) : le sticker les remplace. */
export function hideHandAccessories(root: THREE.Object3D): void {
  root.traverse((obj) => {
    const parentName = obj.parent?.name;
    // noms assainis par GLTFLoader (handslot.l → handslotl) ; les deux formes par sécurité
    if (parentName === 'handslotl' || parentName === 'handslotr' || parentName === 'handslot.l' || parentName === 'handslot.r') obj.visible = false;
  });
}

export interface VinylMeshEntry { mesh: THREE.Mesh; shells: VinylShells }

/**
 * Convertit les matériaux d'origine (PBR texturé) en toon + les 3 coques vinyle (règle 2 de la DA).
 * Teinte le buste (`*_Body`, présent sur les 6 modèles — manifest.json) à la couleur d'équipe du joueur
 * (règle 4 : ≥30 % de la silhouette). `applyLook` (recoloration fine par bande de teinte) reste à faire :
 * voir le rendu du lot.
 */
function toonify(root: THREE.Object3D, player: PlayerId): VinylMeshEntry[] {
  const team = teamColor(player);
  // Lueur d'équipe (émissif) : 0,15 pour tous ; un modèle peut la couper en portant `teamGlow` dans les extras de son noeud `Rig`
  // (The Local Kid : sa couleur est son identité, la lueur rouge ferait virer sa peau, ses jeans et son papier).
  const rigGlow = root.getObjectByName('Rig')?.userData.teamGlow;
  const teamGlow = typeof rigGlow === 'number' ? rigGlow : 0.15;
  const rigInk = root.getObjectByName('Rig')?.userData.inkScale;
  const inkScale = typeof rigInk === 'number' && rigInk > 0 ? rigInk : 1; // épaisseur du contour d'encre, 1 pour tous sauf The Local Kid
  const entries: VinylMeshEntry[] = [];
  // On liste d'abord : addVinylShells ajoute des coques enfants que traverse() visiterait (et contourerait) à l'infini.
  const meshes: THREE.Mesh[] = [];
  root.traverse((obj) => { if ((obj as THREE.Mesh).isMesh && !obj.userData.isOutline) meshes.push(obj as THREE.Mesh); });
  for (const mesh of meshes) {
    const src = mesh.material as THREE.MeshStandardMaterial;
    if (Array.isArray(src)) continue; // props/persos KayKit : jamais de multi-matériau
    const isTorso = /_Body$/.test(mesh.name);
    
    // Rendu stylisé premium façon Smash
    const baseColor = new THREE.Color(isTorso ? team : (src.color ?? '#ffffff'));
    const hsl = { h: 0, s: 0, l: 0 };
    baseColor.getHSL(hsl);
    // Plus saturés et plus lumineux que le décor (luminance >= 1.5)
    baseColor.setHSL(hsl.h, Math.min(1.0, hsl.s * 1.5 + 0.15), Math.min(1.0, hsl.l * 1.5 + 0.25));
    
    const mat = new THREE.MeshStandardMaterial({
      color: baseColor,
      map: src.map ?? null,
      roughness: 0.7, // slightly rougher for better rim light visibility
      metalness: src.metalness ?? 0.1,
    });
    
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uTeamColor = { value: new THREE.Color(team) };
      shader.uniforms.uTeamGlow = { value: teamGlow }; // uniforme (pas une constante) : le programme compilé reste partagé par tous les combattants
      
      shader.fragmentShader = `uniform vec3 uTeamColor;\nuniform float uTeamGlow;\n` + shader.fragmentShader;
      shader.fragmentShader = shader.fragmentShader.replace(
        '#include <emissivemap_fragment>',
        `#include <emissivemap_fragment>
         
         // Rim light / Fresnel léger
         float dotNV = max(dot(normalize(vNormal), normalize(vViewPosition)), 0.0);
         float rimLight = smoothstep(0.6, 1.0, 1.0 - dotNV);
         
         // Émissif discret de l'équipe + rim light
         totalEmissiveRadiance += uTeamColor * uTeamGlow;
         totalEmissiveRadiance += vec3(1.0) * rimLight * 0.4;
        `
      );
    };
    mesh.material = mat;
    mesh.castShadow = true;
    mesh.receiveShadow = false;
    entries.push({ mesh, shells: addVinylShells(mesh, inkScale) });
  }
  return entries;
}

export interface LoadedFighterModel {
  root: THREE.Object3D;
  animations: THREE.AnimationClip[];
  vinylMeshes: VinylMeshEntry[];
}

/** Charge (cache réseau) puis clone (squelette indépendant) une instance du modèle KayKit demandé. */
export async function instantiateFighterModel(fighter: Pick<FighterDef, 'model' | 'glbUrl'>, player: PlayerId): Promise<LoadedFighterModel> {
  const url = resolveModelUrl(fighter);
  const gltf = await loadGltf(url);
  const root = SkeletonUtils.clone(gltf.scene) as THREE.Object3D;
  // Pas de mise à l'échelle ici : elle est portée par le groupe de squash & stretch (fighters/animator.ts),
  // pour que k=1 corresponde bien à LOCAL_TOKENS.fighterScale (voir manifest.json : unités KayKit ≠ mètres).
  hideHandAccessories(root);
  const vinylMeshes = toonify(root, player);
  return { root, animations: gltf.animations, vinylMeshes };
}
