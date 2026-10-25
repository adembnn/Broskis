// Catalogue des combattants prêts à l'emploi : données pures (anciennement src/ui/presets.ts).
import type { FighterDef } from '../../core/types';

export const PERSOS: readonly FighterDef[] = [
  {
    id: 'preset-barbarian',
    name: 'Big Gustav',
    model: 'barbarian',
    hpMax: 120,
    power: 9,
    agility: 2,
    trait: 'heavy',
    catchphrase: 'Subtlety is for other guys.',
  },
  {
    id: 'preset-knight',
    name: 'Sir Clank',
    model: 'knight',
    hpMax: 110,
    power: 7,
    agility: 4,
    trait: 'loud',
    catchphrase: "I announce every attack. It's tradition.",
  },
  {
    id: 'preset-mage',
    name: 'Nova Fizzlewick',
    model: 'mage',
    hpMax: 85,
    power: 6,
    agility: 5,
    trait: 'healing',
    catchphrase: 'I read the manual. All of it.',
  },
  {
    id: 'preset-rogue',
    name: 'Whisper Vex',
    model: 'rogue_hooded',
    hpMax: 90,
    power: 5,
    agility: 9,
    trait: 'slippery',
    catchphrase: "You won't see the second hit either.",
  },
];

/** Max d'affichage des barres de perso (HP relatif à 80-120, Power/Agility sur une échelle 1-10). */
export const PERSO_BAR_MAX = { hp: 120, power: 10, agility: 10 };
