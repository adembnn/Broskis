// Paramètre d'URL de développement `?hero=localkid` (fiche #36) : remplace le héros par défaut (joueur 1) par The Local Kid.
// `?hero=localkid-up` : masque relevé sur le front ; `?hero=localkid-girl` : version fille (même corps, queue de cheval). Sans le paramètre, rien ne change : ni les autres persos,
// ni les autres maps. Sert aux captures et aux mesures (tools/heros/*) tant que le catalogue des persos n'a pas décidé.
import type { FighterDef } from './types';

const HEROES: Record<string, string> = {
  localkid: '/assets/characters/local-kid.glb',
  'localkid-up': '/assets/characters/local-kid-up.glb',
  'localkid-girl': '/assets/characters/local-kid-girl.glb',
};

export function devHeroUrl(): string | null {
  if (typeof location === 'undefined') return null;
  const id = new URLSearchParams(location.search).get('hero');
  return (id && HEROES[id]) || null;
}

/** Remplace le modèle du joueur 1 (le reste de sa fiche : nom, PV, force, agilité, devise, ne bouge pas). */
export function applyDevHero<T extends readonly FighterDef[]>(fighters: T): T {
  const glbUrl = devHeroUrl();
  if (!glbUrl) return fighters;
  return [{ ...fighters[0], model: 'custom', glbUrl }, ...fighters.slice(1)] as unknown as T;
}
