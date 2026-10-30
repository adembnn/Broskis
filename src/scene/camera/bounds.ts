// Limite de cadrage d'une salle fermée (fiche #13, lot caméra). Le décor fixe d'une salle est fusionné en UN seul
// objet (`static_world`) dont la boîte contient aussi le joueur : ni la collision caméra (`cameraInsideDecor` ignore
// toute boîte qui contient déjà le perso) ni l'occlusion (rayon > rayonMax) ne le voient. Résultat mesuré : à 6,5 m
// derrière un joueur dos au mur, la caméra finissait de l'autre côté du mur, écran 100 % brique. Ici la salle déclare
// sa boîte (`MapDef.cameraBounds`) et la caméra n'en sort jamais : elle se rapproche de son joueur, puis monte
// pour garder la vue dégagée au-dessus de lui. Maths pures, aucune dépendance au rendu : testable seule.
import type { Vec3 } from '../../core/types';
import { RTVIEW } from './tokens';

export interface CameraBounds { min: Vec3; max: Vec3 }

interface Pt { x: number; y: number; z: number }

/**
 * Ramène `want` (position voulue de la caméra) dans la boîte `b`, en gardant la direction vers `chest` (le torse) :
 * le recul horizontal est raccourci jusqu'à la paroi la plus proche, puis la caméra monte d'autant (RTVIEW.bornes),
 * dans la limite du plafond. `want` est modifié sur place. Continu en `chest` et `want` (pas de saut de cadre).
 */
export function fitInBounds(chest: Pt, want: Pt, b: CameraBounds): void {
  const [x0, y0, z0] = b.min;
  const [x1, y1, z1] = b.max;
  // Torse collé à la paroi (hors de la boîte) : on part du point de la boîte le plus proche.
  const ox = Math.min(Math.max(chest.x, x0), x1);
  const oz = Math.min(Math.max(chest.z, z0), z1);
  const dx = want.x - ox;
  const dz = want.z - oz;
  let t = 1;
  if (dx > 0 && want.x > x1) t = Math.min(t, (x1 - ox) / dx);
  else if (dx < 0 && want.x < x0) t = Math.min(t, (x0 - ox) / dx);
  if (dz > 0 && want.z > z1) t = Math.min(t, (z1 - oz) / dz);
  else if (dz < 0 && want.z < z0) t = Math.min(t, (z0 - oz) / dz);
  const perdu = (1 - t) * Math.hypot(dx, dz); // m de recul retirés
  want.x = ox + dx * t;
  want.z = oz + dz * t;
  const leve = Math.min(perdu * RTVIEW.bornes.leve, RTVIEW.bornes.leveMax);
  want.y = Math.min(Math.max(want.y + leve, y0), y1);
}
