// Point de préhension (grip) d'une arme tenue : où la main attrape l'objet, dans l'espace du modèle
// normalisé (plus grande dimension = 1, centré ; face du sticker vers +z, +y en haut). Pur : pas de THREE,
// testable sans scène. Consommé par visual.ts (pose du root) et hand.ts (bout du canon).
import type { Category } from '../../core/types';
import { WEAPON_FX } from './tokens';

export type V3 = [number, number, number];

/** Grip par défaut de la catégorie (unités normalisées) : copie, jamais le token. */
export function defaultGrip(category: Category): V3 {
  const g = WEAPON_FX.grip[category] ?? WEAPON_FX.grip.throwable;
  return [g[0], g[1], g[2]];
}

/**
 * Grip retenu pour un modèle : le nœud `grip` du glb s'il existe (position déjà exprimée en unités
 * normalisées par le pipeline), sinon le défaut de la catégorie.
 */
export function gripOf(category: Category, nodePos?: V3): V3 {
  return nodePos ? [nodePos[0], nodePos[1], nodePos[2]] : defaultGrip(category);
}

/**
 * Position monde du nœud `grip` (si le modèle en a un) convertie en unités normalisées :
 * (posMonde - centre) × k, avec k = 1 / plus grande dimension.
 */
export function nodeGripNormalized(worldPos: V3, center: V3, k: number): V3 {
  return [(worldPos[0] - center[0]) * k, (worldPos[1] - center[1]) * k, (worldPos[2] - center[2]) * k];
}

/**
 * Offset à soustraire à `obj.position` (objet encore non mis à l'échelle, bbox centrée sur `center`)
 * pour que le grip normalisé tombe à l'origine du groupe parent mis à l'échelle k.
 */
export function gripOffset(grip: V3, center: V3, k: number): V3 {
  return [center[0] + grip[0] / k, center[1] + grip[1] / k, center[2] + grip[2] / k];
}

/**
 * Longueur main → bout de l'objet (muzzle, éclair de bouche, casings) en unités normalisées :
 * le bout est le bord opposé au grip sur l'axe vertical (poignée en bas → bout en haut +0,5).
 */
export function tipLength(grip: V3): number {
  return 0.5 - Math.min(0, grip[1]);
}
