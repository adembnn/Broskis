// Catalogue des arènes jouables : nom et accroche affichés à l'écran de choix (anciennement src/ui/presets.ts).
import type { MapId } from '../../core/types';

export const ARENES: readonly { id: MapId; name: string; blurb: string }[] = [
  { id: 'archipel', name: 'Crumbling Archipelago', blurb: 'Hex tiles that give up beneath you. The outer ring falls every 2 turns.' },
  { id: 'galion', name: 'Stormy Galleon', blurb: 'A cannon nobody asked for, and a deck that tilts every 3 turns.' },
  { id: 'cuisine', name: 'Giant Kitchen', blurb: "You are tiny. The toaster is not. The sink is the exit." },
  { id: 'gym', name: 'Millbrook High School Gym', blurb: 'Nigel rented it half price. The floorboards around the ring are gone — watch the pit.' },
];
