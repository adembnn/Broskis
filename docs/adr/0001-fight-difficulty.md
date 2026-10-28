# ADR 0001: fight difficulty = one intensity per fight; bot stats fixed per type

Status: **accepted** (2026-10-28, decided by Claude on Adem's delegation, ticket #18). Numbers are a model (only fight 1 is measured): re-measure when the engine runs 3 bots (#22).

## Context
v1 has 10 fights (2 chapters x 4 gangs + 1 boss). The bot already has 4 reflex levels (`src/gameplay/ai/levels.ts`) and the rule "the bot never gets stat bonuses". The road needs a finer dial, a sawtooth (easy gang after each boss, R9) and a first fight under 60 s. Comparable games: `reports/difficulte/references.md`.

## Decision
1. **Shape: sawtooth.** Each fight of a chapter is a little harder up to the boss; the gang right after a boss is easy. First-try win targets for the average player follow Royal Match's tries per level (1.2 / 1.6 / 2.5, about 80 / 60 / 40 %) and the ">90 % on the first levels" rule: 100 / 95 / 92 / 90 / **60** (Gary) / 95 / 85 / 70 / 60 / **40** (Rhonda).
2. **One intensity per fight** (-25..100) sets the bot reflexes by interpolating the 4 existing levels (0 / 35 / 70 / 100) plus a Tutorial step at -25 (`tools/difficulte/courbe.ts`, `reflexAt`).
3. **Levers = reflexes + composition + attack tokens (1 or 2) + telegraph length (0.7 s down to 0.4 s)**, gang enrage at 60 s. **Health and damage are fixed per bot type**: Charger 60, Shooter 45, Heavy 120 (front shield), Lobber 55, a gang bot has no kick-out; only the tutorial softens damage (x0.6).
4. **Gang reflexes stay at or below Medium (35):** three bots at once already are the difficulty. A new bot type is introduced on a fight of intensity 35 or less.
5. **Player: 2 kick-outs = 3 bars of 100 HP** in every fight (clarifies #32).
6. **Fight 1 cannot be lost**; the gang walking in closes it. Fight 9 has 3 bots.
7. **Silent assist ("rebooking")**: from the 2nd loss in a row on a fight, -8 intensity per loss, -24 at most, never below -25; the player is not told.

## Considered and rejected
- Stat scaling per fight (Robo Rumble): a Heavy would stop reading as a Heavy, and it contradicts levels.ts.
- Plateaus (Punch-Out), mid-chapter breather (Archero), adaptive intensity (Smash Classic), "tonight's contract" (player picks the card), constant bots: board `reports/difficulte/planche-1-formes.png`.
- An announced assist (Brawl Stars "underdog"): kept silent like Crash and Mario Kart, so a loss never reads as a handout.
- 4 bots in fight 9 (R9 "4 at the end of the road"): 2-attacker cap makes a 4th bot mostly waiting time.

## Consequences
- One number to tune per fight; `tools/difficulte/banc-duel.mjs` replays any intensity on the current bot today.
- When #22 lands, `courbe.ts` moves to `src/gameplay/` and gang bots read `reflexAt(intensity)`; the gang model is then replaced by real 3-bot measures.
- A type always has the same health, so the player learns each type's toughness once.
