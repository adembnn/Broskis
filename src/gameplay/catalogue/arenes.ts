// Catalogue des arènes jouables : nom et accroche affichés à l'écran de choix (anciennement src/ui/presets.ts).
import type { MapId } from '../../core/types';

export const ARENES: readonly { id: MapId; name: string; blurb: string }[] = [
  { id: 'archipel', name: 'Crumbling Archipelago', blurb: 'Hex tiles that give up beneath you. The outer ring falls every 2 turns.' },
  { id: 'galion', name: 'Stormy Galleon', blurb: 'A cannon nobody asked for, and a deck that tilts every 3 turns.' },
  { id: 'cuisine', name: 'Giant Kitchen', blurb: "You are tiny. The toaster is not. The sink is the exit." },
  { id: 'gym', name: 'Millbrook High — Wrestling Night', blurb: 'An official school show staged by Nigel’s crew. Fight across the gym floor and ring.' },
  { id: 'underground', name: 'Basement Fight Room', blurb: 'A cramped, improvised after-hours venue. No ring; the whole floor is in play.' },
];

/** Chapitre 2 (fiche #13) : hors du sélecteur ci-dessus tant que le parcours des chapitres n'existe pas ; se lance par `?map=pool` ou `startMatch({ map: 'pool' })`. */
export const ARENE_PISCINE: { id: MapId; name: string; blurb: string } = {
  id: 'pool', name: 'The Drained Pool', blurb: 'Closed for the season. Rented to Nigel on Tuesdays. Shallow end, deep end, no water.',
};
