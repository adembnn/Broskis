# 0001 · Economy: one currency, spent only on duplicate fusion; delayed boxes placed on the road

- **Status**: accepted, 2026-10-28 (ticket #17). Adem delegated the choice to a study of comparable games and the market; the defaults of `reports/maquettes-monnaie/RAPPORT-17.md` were taken, except outfits (4 in v1, not 6).
- **Date**: 2026-10-28
- **Boards**: `reports/maquettes-monnaie/economie/planche-1` to `planche-6` (PNG + HTML, rebuilt by `node reports/maquettes-monnaie/outils/economie.mjs`).

## Context

v1 is the Voodoo test build: 2 chapters, 10 fights, no ads, no in-app purchases, audience 13+, fully offline. Already decided: one currency plus fusion of duplicates (R12), 4 rarities fixed per weapon (#15), weapons dropped by bots last for the fight only, the collection comes from boxes and bosses, the boss weapon is won, the next weapon is greyed on the road, boxes open after a delay, 2 box slots (bible 3.4). The economy must give a reason to come back on day 1 without any lever that pushes towards spending real money.

## Decision

1. **One currency, one sink.** The currency is **Tape**, a roll of grey gaffer tape Nigel pays instead of cash. It is spent only on fusion. No premium currency, no shop, no paid or ad-based speed-up, no energy, no streak that resets.
2. **Fusion = 4 tape levels.** Plain → Taped (1 duplicate + 50) → Double Taped (2 + 150) → Gold Tape (4 + 400). +10 % damage, then +10 % damage and −10 % reload, then a stronger trait; total bonus capped at +20 % damage. Rarity never changes. The tape is visible on the weapon. Difficulty (#18) is tuned for level 1: no fusion is ever required to win.
3. **Lost & Found boxes placed on the road.** Each fight node shows its box before it is played (5 Shoeboxes 15 min, 3 Cartons 1 h, 2 Boss cartons 3 h over the 10 fights; the very first opens in 10 s). A box waits on the road while both slots are full; it is never lost. One box unlocks at a time; every fight played, won or lost, removes 15 min. The box label lists its contents except one `???` slot (a venue weapon not yet owned: always in a Carton, 1 in 4 in a Shoebox). Copies lean towards weapons used in the previous fight.
4. **New weapons**: every gang win unlocks the greyed next weapon on the road; boss wins give the boss weapon (Legendary) at once; the other venue weapons come from `???` slots.
5. **Stars ("clean show")**: win the fight · never stay down (no kick-out used) · one showstopper (perfect parry or BRO SMASH K.O.). Same 3 lines for all fights; best result kept; won fights can be replayed. Stars add tape (+10 each, +20 vs a boss) and unlock outfits; they never gate the road.
6. **Pay**: gang win 30 + 10 per star, boss win 80 + 20 per star, loss 15 ("jobber fee").
7. **Outfits** (Nigel's print-shop merch, cosmetic only): **4 in v1** besides The Local Kid: Misprint Tee (8 stars), Poster Kid (16 stars), Gary Tee (beat Gary), Rink Rat Tee (beat Rhonda). Each changes the look, the cardboard fans' signs and the road poster; no stat effect. A Nigel entrance line per outfit waits for the next voice session. 6 outfits later.
8. **Loadout**: a fight starts with 2 weapons from the collection; the 3rd HUD line stays free for pickups.

## Consequences

- Save data must store: currency, owned weapons with copy count and fusion level, box slots and road boxes with start times, stars per fight, unlocked outfits.
- Each weapon needs 3 tape strips and a gold variant (art); each outfit is a KayKit-rig model in boy and girl versions (8 models for 4 outfits).
- A pre-fight loadout choice (2 weapons) is needed on the home screen or the boss poster.
- A fight must report: kick-outs used, perfect parries, BRO SMASH K.O.s, weapons used.
- Risk: estimates (27 copies, about 1,060 tape, 6 to 8 level-2 fusions over 10 fights) come from arithmetic, not simulation; to measure once the engine handles 3 bots (#22).

## Alternatives considered (boards)

Currency: Comps, Bolts, Pops, Gas Money, Quarters (and the earlier pre-lore set: socks, punches, staples, buttons, teeth). Fusion: look only, levels 1-9, rarity climb, duplicates melted into currency, mash-up of two different weapons (v2 idea). Box arrival: every win if a slot is free, 3-star wins only, carried by a bot, daily box, janitor's cart. Stars: health left, per-fight poster objectives, crowd meter, clock, Nigel's contract. Outfits: 6 in v1, merch stand, inside boxes, feats, loser's tee.

## Glossary

The entries below are in `GLOSSARY.md`, section Economy.

- **Tape**: the single currency, a roll of gaffer tape Nigel pays instead of cash; spent only on fusion. _Avoid_: coins, gold, money.
- **Duplicate**: an extra copy of a weapon already in the collection, the input of fusion. _Avoid_: card, shard.
- **Fusion**: taping a duplicate onto a weapon at the tape table to raise its fusion level. _Avoid_: upgrade, merge, craft.
- **Fusion level**: Plain, Taped, Double Taped or Gold Tape; separate from rarity, shown by the tape on the weapon. _Avoid_: weapon level, power level.
- **Collection**: the weapons the player owns between fights, with copies and fusion levels; dropped weapons never join it. _Avoid_: inventory, deck.
- **Lost & Found box**: a delayed reward box (Shoebox, Carton, Boss carton) holding duplicates, tape and one `???` slot. _Avoid_: chest, loot box, crate.
- **Box slot**: one of the 2 places in Nigel's van where a box waits or unlocks. _Avoid_: inventory slot.
- **Stars**: 0 to 3 per fight (win, never stay down, one showstopper); best result kept. _Avoid_: rating, grade.
- **Showstopper**: a perfect parry or a K.O. by BRO SMASH, the third star's condition. _Avoid_: combo, highlight.
- **Jobber fee**: the small tape payment for a lost fight. _Avoid_: consolation prize.
- **Outfit**: a cosmetic set of Nigel's merch worn by The Local Kid, always keeping the red hoodie or the mask. _Avoid_: skin, costume.
