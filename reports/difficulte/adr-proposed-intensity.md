# ADR (proposed): fight difficulty is one intensity per fight; bot stats stay fixed per type

Status: **proposed** (ticket #18, 2026-10-28). Becomes `docs/adr/0001-fight-intensity.md` only if Adem accepts it.

## Context
v1 has 10 fights (2 chapters x 4 gangs + 1 boss). The bot already has 4 reflex levels (`src/gameplay/ai/levels.ts`) and the rule "the bot never gets stat bonuses". The road needs a finer dial than 4 levels, a sawtooth (easy gang after each boss, R9) and a first fight under 60 s. Gangs (#14), bosses (#16) and the N-fighter engine (#22) are not built yet, so whatever we pick must be tunable later without re-deciding.

## Decision (proposed)
1. Each fight carries one **intensity** (-25..100). Bot reflexes are a linear interpolation of the 4 existing levels (0 / 35 / 70 / 100) plus a softer Tutorial step at -25 (`tools/difficulte/courbe.ts`, `reflexAt`).
2. **Bot health and damage are fixed per bot type**, the same in every fight (Charger 60, Shooter 45, Heavy 120, Lobber 55; player 100 x 2 bars). Only the tutorial softens damage (x0.6).
3. The other per-fight dials are **composition** (which 3 types), **attack tokens** (1 or 2, R9 cap 2), **telegraph length** (0.7 s down to the 0.4 s floor) and the **gang enrage** (60 s).
4. A new bot type is always introduced on a fight of intensity 35 or less.
5. **Gang reflexes stay at or below Medium (intensity 35)**: the gang model says three bots at once already are the difficulty (a first draft at 20-62 left the average player 30-68 % of wins). Bosses sit at 40 (Gary) and 48 (Rhonda), from 300-HP duel proxies.

## Considered
- Stat scaling per fight (Robo Rumble: health and damage climb): rejected because a Heavy would stop reading as a Heavy and it contradicts levels.ts; kept as a lever only if the measures say reflexes alone cannot spread the fights.
- Keeping the 4 levels only: too coarse (the duel bench shows the average player wins >90 % at Easy and Medium alike).
- Adaptive intensity (Smash Classic) as the main mechanism: makes the road unpredictable to tune for the Voodoo test; kept as option D for Adem.

## Consequences
- One number to tune per fight; the bench (`tools/difficulte/banc-duel.mjs`) can replay any intensity on the current bot today.
- When #22 lands, `courbe.ts` moves to `src/gameplay/` and the gang bots read `reflexAt(intensity)`.
- Readability: a type always has the same health, so the player learns how tough each type is once.
