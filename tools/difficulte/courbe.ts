// Difficulty curve of the 10 v1 fights (ticket #18). PROPOSAL, nothing is decided: Adem picks the shape and the levers.
// Pure data + functions, no engine import: it is meant to move to src/gameplay/ once the N-fighter engine (#22) and
// the gang bots (#14) exist. Until then the duel bench (tools/difficulte/banc-duel.mjs) feeds `reflexAt()` to the
// existing bot through `window.__botOverride`.
//
// One number drives a fight: its INTENSITY (-25..100). Intensity sets the bot reflexes by interpolating the 4 existing
// levels of src/gameplay/ai/levels.ts (Facile = 0, Moyen = 35, Difficile = 70, Hardcore = 100) plus one softer
// "Tutorial" anchor at -25. Everything else (gang, attack tokens, telegraph, enrage) is set per fight in FIGHTS.

export type BotType = 'charger' | 'shooter' | 'heavy' | 'lobber' | 'sparring';
export type FightKind = 'tutorial' | 'gang' | 'boss';
export type Rarity = 'Common' | 'Rare' | 'Epic' | 'Legendary';

/** Same fields and meaning as BotLevel in src/gameplay/ai/levels.ts (minus `level`, `parrySigmaMs`, `stance`). */
export interface Reflex {
  reactionMs: number;
  defendRate: number;
  blockShare: number;
  perfectTry: number;
  aggression: number;
  hesitationS: number;
  precision: number;
  edgeMargin: number;
  recovery: number;
  idlePerTenS: number;
  strafe: number;
}

/** Anchors: the 4 rows of levels.ts TABLE (copied, checked by courbe.test.ts) + a softer Tutorial row (new). */
export const ANCHORS: readonly { intensity: number; name: string; reflex: Reflex }[] = [
  { intensity: -25, name: 'Tutorial', reflex: { reactionMs: 600, defendRate: 0.15, blockShare: 0.6, perfectTry: 0.05, aggression: 0.2, hesitationS: 1.8, precision: 0.1, edgeMargin: 1.2, recovery: 0.5, idlePerTenS: 3.5, strafe: 0.2 } },
  { intensity: 0, name: 'Facile', reflex: { reactionMs: 450, defendRate: 0.3, blockShare: 0.6, perfectTry: 0.1, aggression: 0.3, hesitationS: 1.2, precision: 0.15, edgeMargin: 1.2, recovery: 0.6, idlePerTenS: 2.5, strafe: 0.3 } },
  { intensity: 35, name: 'Moyen', reflex: { reactionMs: 300, defendRate: 0.55, blockShare: 0.65, perfectTry: 0.25, aggression: 0.5, hesitationS: 0.45, precision: 0.5, edgeMargin: 1.8, recovery: 0.85, idlePerTenS: 1, strafe: 0.7 } },
  { intensity: 70, name: 'Difficile', reflex: { reactionMs: 200, defendRate: 0.8, blockShare: 0.7, perfectTry: 0.55, aggression: 0.75, hesitationS: 0.2, precision: 0.8, edgeMargin: 2.2, recovery: 1, idlePerTenS: 0.2, strafe: 0.9 } },
  { intensity: 100, name: 'Hardcore', reflex: { reactionMs: 130, defendRate: 0.9, blockShare: 0.75, perfectTry: 0.7, aggression: 0.9, hesitationS: 0.12, precision: 0.95, edgeMargin: 2.5, recovery: 1, idlePerTenS: 0, strafe: 0.95 } },
];

export const MIN_INTENSITY = -25;
export const MAX_INTENSITY = 100;

/** Bot reflexes at an intensity: linear interpolation between the two surrounding anchors (clamped). */
export function reflexAt(intensity: number): Reflex {
  const i = Math.min(MAX_INTENSITY, Math.max(MIN_INTENSITY, intensity));
  let k = 0;
  while (k < ANCHORS.length - 2 && i > ANCHORS[k + 1].intensity) k++;
  const a = ANCHORS[k], b = ANCHORS[k + 1];
  const t = (i - a.intensity) / (b.intensity - a.intensity);
  const out = {} as Reflex;
  for (const key of Object.keys(a.reflex) as (keyof Reflex)[]) out[key] = +(a.reflex[key] + (b.reflex[key] - a.reflex[key]) * t).toFixed(3);
  return out;
}

/** Health of each bot type (player = 100). Fixed per type in this proposal: a Heavy always reads as a Heavy. */
export const BOT_HP: Record<BotType, number> = { sparring: 60, charger: 60, shooter: 45, heavy: 120, lobber: 55 };
/** Weapon each type holds and drops on K.O. (#14, #15). */
export const BOT_WEAPON: Record<BotType, 'throwable' | 'blaster' | 'shield' | 'grenade'> = { sparring: 'throwable', charger: 'throwable', shooter: 'blaster', heavy: 'shield', lobber: 'grenade' };

export interface FightRow {
  /** 1..10 on the road. */
  index: number;
  chapter: 1 | 2;
  kind: FightKind;
  intensity: number;
  /** Bots fought at once (empty for a boss). The tutorial's single sparring bot is followed by the gang's entrance. */
  gang: BotType[];
  boss?: 'gary' | 'rhonda';
  /** R9 attack token: how many bots may attack at the same time (rule says at most 2). */
  attackTokens: 1 | 2;
  /** Telegraph length (s); R9/#14 floor is 0.4 s. */
  telegraphS: number;
  /** Gang enrage after this many seconds (#14: about 60 s); null = none. */
  enrageS: number | null;
  /** Damage dealt by bots, x player's normal. Only the tutorial is softened in this proposal. */
  botDamageMult: number;
  /** Best rarity a bot can drop in this fight (bots drop their held weapon, valid for this fight only). */
  dropRarity: Rarity;
  /** Target share of first-attempt wins, per player profile (weak / average / good). */
  target: { weak: number; average: number; good: number };
  /** Target duration of a won attempt (s). */
  targetS: [number, number];
  note: string;
}

const T = (weak: number, average: number, good: number) => ({ weak, average, good });

/** The curve "A · sawtooth" (recommended shape, not decided). Gang intensities are the CALIBRATED values: the highest
 * intensity at which the gang model (modele-bande.mjs, built on measured duels) still gives the average player his
 * target; the first draft had 20 / 35 / 15 / 35 / 50 / 62 and the model put the average player at 30-68 % there.
 * Boss intensities come from boss PROXIES (a 300-HP generic bot measured at 30/45/55/72): Gary 40, Rhonda 48.
 * Difficulty felt = composition + attack tokens + reflexes, so the sawtooth lives in `target`, not in `intensity`. */
export const FIGHTS: readonly FightRow[] = [
  { index: 1, chapter: 1, kind: 'tutorial', intensity: -25, gang: ['sparring'], attackTokens: 1, telegraphS: 0.7, enrageS: null, botDamageMult: 0.6, dropRarity: 'Common', target: T(0.95, 1, 1), targetS: [35, 60], note: 'One sparring bot, buttons appear one by one (#19); the gang walks in at the end.' },
  { index: 2, chapter: 1, kind: 'gang', intensity: 5, gang: ['charger', 'charger', 'shooter'], attackTokens: 1, telegraphS: 0.6, enrageS: 60, botDamageMult: 1, dropRarity: 'Common', target: T(0.85, 0.95, 1), targetS: [40, 70], note: 'First gang; one attacker at a time; tap-to-lock taught here (#19).' },
  { index: 3, chapter: 1, kind: 'gang', intensity: -10, gang: ['charger', 'shooter', 'heavy'], attackTokens: 2, telegraphS: 0.55, enrageS: 60, botDamageMult: 1, dropRarity: 'Common', target: T(0.75, 0.9, 1), targetS: [45, 75], note: 'Heavy introduced (new type = small step up only).' },
  { index: 4, chapter: 1, kind: 'gang', intensity: 10, gang: ['heavy', 'shooter', 'shooter'], attackTokens: 2, telegraphS: 0.5, enrageS: 60, botDamageMult: 1, dropRarity: 'Common', target: T(0.6, 0.8, 0.95), targetS: [50, 80], note: 'Hardest gang of chapter 1: the Heavy shields two Shooters.' },
  { index: 5, chapter: 1, kind: 'boss', intensity: 40, gang: [], boss: 'gary', attackTokens: 1, telegraphS: 0.5, enrageS: null, botDamageMult: 1, dropRarity: 'Legendary', target: T(0.35, 0.6, 0.9), targetS: [90, 150], note: 'Gary the Muskrat, 2 phases; drops the T-Shirt Cannon (kept).' },
  { index: 6, chapter: 2, kind: 'gang', intensity: 5, gang: ['charger', 'charger', 'lobber'], attackTokens: 1, telegraphS: 0.55, enrageS: 60, botDamageMult: 1, dropRarity: 'Common', target: T(0.85, 0.95, 1), targetS: [40, 70], note: 'Sawtooth drop after the boss; new arena and Lobber introduced on an easy fight.' },
  { index: 7, chapter: 2, kind: 'gang', intensity: -5, gang: ['charger', 'heavy', 'lobber'], attackTokens: 2, telegraphS: 0.5, enrageS: 60, botDamageMult: 1, dropRarity: 'Rare', target: T(0.65, 0.85, 1), targetS: [45, 75], note: 'Heavy + Lobber combo appears.' },
  { index: 8, chapter: 2, kind: 'gang', intensity: 20, gang: ['shooter', 'heavy', 'lobber'], attackTokens: 2, telegraphS: 0.45, enrageS: 60, botDamageMult: 1, dropRarity: 'Rare', target: T(0.5, 0.75, 0.95), targetS: [50, 80], note: 'Two ranged bots behind a shield.' },
  { index: 9, chapter: 2, kind: 'gang', intensity: 25, gang: ['heavy', 'shooter', 'lobber'], attackTokens: 2, telegraphS: 0.4, enrageS: 60, botDamageMult: 1, dropRarity: 'Rare', target: T(0.4, 0.65, 0.9), targetS: [55, 90], note: 'Hardest gang of v1 (option: a 4th bot, see questions).' },
  { index: 10, chapter: 2, kind: 'boss', intensity: 48, gang: [], boss: 'rhonda', attackTokens: 1, telegraphS: 0.45, enrageS: null, botDamageMult: 1, dropRarity: 'Legendary', target: T(0.2, 0.45, 0.8), targetS: [90, 150], note: 'Rink Rat Rhonda, 2 phases; drops the Roller Skate.' },
];

export interface FightSettings extends FightRow {
  reflex: Reflex;
  /** Health of each gang bot, same order as `gang`. */
  gangHp: number[];
  /** Intensity actually used after the assist (losses). */
  intensityUsed: number;
}

export interface AssistOptions {
  /** Consecutive losses on this fight. */
  losses?: number;
  /** Proposal: from the 2nd loss in a row, -8 intensity per loss, at most -24, never under the Tutorial step (-25). */
  assist?: boolean;
}

export const ASSIST = { fromLoss: 2, stepPerLoss: 8, maxDrop: 24 } as const;

/** Settings of fight `index` (1..10): gang, reflexes, tokens, telegraph, drops, targets. */
export function fightSettings(index: number, opts: AssistOptions = {}): FightSettings {
  const row = FIGHTS.find((f) => f.index === index);
  if (!row) throw new RangeError(`fight ${index} is not in v1 (1..10)`);
  const losses = Math.max(0, Math.floor(opts.losses ?? 0));
  let intensity = row.intensity;
  if ((opts.assist ?? true) && losses >= ASSIST.fromLoss && row.kind !== 'tutorial') {
    const drop = Math.min(ASSIST.maxDrop, (losses - ASSIST.fromLoss + 1) * ASSIST.stepPerLoss);
    intensity = Math.max(MIN_INTENSITY, row.intensity - drop);
  }
  return { ...row, intensityUsed: intensity, reflex: reflexAt(intensity), gangHp: row.gang.map((t) => BOT_HP[t]) };
}

/** The whole road, for the board and the bench. */
export function road(opts: AssistOptions = {}): FightSettings[] {
  return FIGHTS.map((f) => fightSettings(f.index, opts));
}
