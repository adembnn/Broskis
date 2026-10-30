// Pictogrammes de catégorie d'arme et de map : SVG trait encre, pas d'emoji (règle anti-slop). Une pastille ronde
// de la couleur de catégorie (LOCAL_TOKENS.category) sert de fond ; le pictogramme reste à 2 tons (encre + fond).
import type { Category, MapId, Weapon } from '../core/types';
import { LOCAL_TOKENS } from './theme';

const PATHS: Record<Category, string> = {
  // rafale : 3 traits convergents vers une pointe
  blaster: '<path d="M3 12h9M8 7l6 5-6 5" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/><circle cx="19" cy="12" r="2" />',
  // grenade : corps rond + goupille
  grenade: '<circle cx="12" cy="14" r="7"/><path d="M12 7V4m-2.5 0h5M9 6l-1.5-2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
  // objet lourd à lancer : losange épais
  throwable: '<path d="M12 3 20 12 12 21 4 12z"/>',
  // bouclier
  shield: '<path d="M12 2.5 19.5 5.5v6c0 5-3.2 8.4-7.5 10-4.3-1.6-7.5-5-7.5-10v-6z"/>',
};

/** Pas de couleur en dur : hérite `color` de l'élément englobant (ink pour un badge, --accent pour un pip HUD…). */
export function categoryIconSvg(category: Category): string {
  return `<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">${PATHS[category]}</svg>`;
}

export function categoryBadge(category: Category, accent: string): HTMLSpanElement {
  const span = document.createElement('span');
  span.className = 'cat-badge';
  span.style.background = accent;
  span.innerHTML = categoryIconSvg(category);
  span.title = category;
  return span;
}

/** Ce que fait l'arme, en 3 mots : un débutant ne sait pas ce qu'est un « throwable ». */
export const CATEGORY_DOES: Record<Category, string> = {
  blaster: 'Straight shot',
  grenade: 'Lob + blast',
  throwable: 'Heavy throw',
  shield: 'Place a wall',
};

/** Pictogramme de catégorie + mot : `does` = ce que fait l'arme (HUD), sinon le nom de catégorie (BLASTER…). */
export function categoryTag(weapon: Pick<Weapon, 'category'>, does = false): HTMLSpanElement {
  const accent = LOCAL_TOKENS.category[weapon.category];
  const tag = document.createElement('span');
  tag.className = `cat-tag${does ? ' does' : ''}`;
  tag.style.setProperty('--accent', accent);
  const word = document.createElement('span');
  word.className = 'cat-word';
  word.textContent = does ? CATEGORY_DOES[weapon.category] : weapon.category;
  tag.append(categoryBadge(weapon.category, accent), word);
  return tag;
}

const MAP_PATHS: Record<MapId, string> = {
  // hexagones dont un s'effrite (ligne de fracture)
  archipel:
    '<path d="M12 3 20 7.5v9L12 21 4 16.5v-9z" fill="none" stroke="currentColor" stroke-width="1.6"/>' +
    '<path d="M12 3v6l-4 2.5M12 9l4 2.5M4 16.5l8-5" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/>',
  // coque de galion + mât
  galion:
    '<path d="M3 14h18l-2.5 6h-13z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>' +
    '<path d="M12 14V3m0 3 6 2.5-6 2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>',
  // damier de plan de travail
  cuisine:
    '<rect x="3.5" y="3.5" width="17" height="17" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/>' +
    '<path d="M12 3.5v17M3.5 12h17" stroke="currentColor" stroke-width="1.4"/>',
  // ring de catch sur palettes, vide sanitaire hachuré autour
  gym:
    '<rect x="7" y="7" width="10" height="10" fill="none" stroke="currentColor" stroke-width="1.6"/>' +
    '<path d="M4.5 4.5h15v15h-15zM7 4.5V7m10-2.5V7M7 17v2.5m10-2.5v2.5M4.5 7H7m10 0h2.5M4.5 17H7m10 0h2.5" fill="none" stroke="currentColor" stroke-width="1.3" stroke-dasharray="2 1.6"/>',
  // salle étroite en sous-sol, lampe suspendue et aucun ring
  underground:
    '<path d="M4 20V7h16v13M2.5 20h19M8 7V4h8v3M12 4V2m-2 0h4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>' +
    '<path d="M7 13h3v4H7zm7-1h3v5h-3z" fill="none" stroke="currentColor" stroke-width="1.4"/>',
  // bassin vu de dessus : 5 lignes de nage
  pool:
    '<rect x="3" y="5" width="18" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/>' +
    '<path d="M3 9.5h18M3 14.5h18" stroke="currentColor" stroke-width="1.4" stroke-dasharray="2 2"/>',
};

export function mapIconSvg(id: MapId): string {
  return `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none">${MAP_PATHS[id]}</svg>`;
}
