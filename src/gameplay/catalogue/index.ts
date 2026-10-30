// Catalogue du jeu : armes, combattants et arènes prêts à l'emploi. Données pures, lues par l'interface et le jeu.
import type { Category, Weapon } from '../../core/types';
import { ARMES, VOIX_PRESENTATION } from './armes';

export { ARMES } from './armes';
export { PERSOS, PERSO_BAR_MAX } from './persos';
export { ARENES, ARENE_PISCINE } from './arenes';

/** Copie neuve d'une arme du catalogue (stats copiées, recharge à 0) : on ne modifie jamais le catalogue. */
export function copieArme(w: Weapon, id = w.id): Weapon {
  return { ...w, id, stats: { ...w.stats }, cooldown: 0 };
}

/** Toutes les armes du catalogue, en copies. */
export function armesDuCatalogue(): Weapon[] {
  return ARMES.map((w) => copieArme(w));
}

/** Une arme tirée au sort (dans une catégorie si elle est donnée), avec un id unique. */
export function tirerArme(rng: () => number = Math.random, category?: Category): Weapon {
  const pool = category ? ARMES.filter((w) => w.category === category) : ARMES;
  const list = pool.length ? pool : ARMES;
  const w = list[Math.floor(rng() * list.length)];
  return copieArme(w, `${w.id}-${Math.floor(rng() * 1e6)}`);
}

/** Voix enregistrée de la réplique de présentation d'une arme (copies comprises : `<id>-p0-1`), sinon undefined. */
export function voixDePresentation(w: Pick<Weapon, 'id'>): string | undefined {
  for (const [id, url] of Object.entries(VOIX_PRESENTATION)) if (w.id === id || w.id.startsWith(`${id}-`)) return url;
  return undefined;
}
