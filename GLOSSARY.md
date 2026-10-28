# BROSKIS

A real-time 3D cartoon arena brawler for Android: the player knocks bots off collapsing arenas, offline and solo.

## Release

**v1**:
The first release ready to submit to Google Play: 2 chapters, no ads, no in-app purchases. Same content as the Voodoo test build.
_Avoid_: MVP, demo, test build

**Ready to submit**:
State where the signed AAB, store listing and content forms are complete and only Google's closed test and review remain.
_Avoid_: published, live, shipped

## Structure

**Chapter**:
A sequence of 4 gang fights then 1 boss fight, played in one arena.
_Avoid_: league, world, level pack

**Fight**:
One match on the road, from the first bell to a win or a loss.
_Avoid_: level, round, match

**Arena**:
The venue where a fight takes place, as rigged by Nigel's crew; a ring is optional.
_Avoid_: map, level, stage

**Jobber**:
The player's role: a wrestler hired to lose every night, who wins instead.
_Avoid_: champion, hero, rookie

**Road**:
The home screen path showing finished fights, the next one, and the rest partly hidden.
_Avoid_: map, journey, level select

## Fighters

**Gang**:
A group of 3 bots fought at the same time, able to hurt each other.
_Avoid_: band, wave, squad

**Bot type**:
The fixed behaviour of a gang bot: Charger, Shooter, Heavy or Lobber. Read from the weapon it holds, oversized, plus its body proportions; the costume comes from the venue.
_Avoid_: class, archetype, family

**Charger**:
Fast, light bot that telegraphs then dashes in a straight line it cannot steer; holds a throwable.

**Shooter**:
Fragile bot that keeps its distance and shows a red aim line before each shot; holds a blaster.

**Heavy**:
Slow, heavy bot that holds a shield and stands between the player and the Shooter.

**Lobber**:
Bot that stays behind the Heavy and shows a red circle on the floor before each throw; holds a grenade, so grenades can drop on K.O. (behaviour still to be detailed in #14).

**Boss**:
A dedicated entity with its own attacks and phases, fought alone at the end of a chapter.
_Avoid_: elite bot, big bot

**Weapon**:
A real-world object a fighter shoots or charges; one bot drops its weapon on K.O.
_Avoid_: item, power-up, object card

**Rarity**:
One of four tiers of a weapon, Common, Rare, Epic or Legendary (about 8 / 6 / 4 / 2 of 20), shown by colour, shine and an aura when the weapon lies on the floor. Fusion level is a separate axis.
_Avoid_: grade, quality

**Weapon category**:
What a weapon does: blaster (burst of 3), grenade (lobbed arc with splash), throwable (straight shot that bounces) or shield. Shown by the shape of the weapon's plate; colour shows rarity and a small glyph shows the trait.

## Moves

**Block**:
Holding the guard button: incoming hits deal less damage and push less, but the fighter moves slowly.
_Avoid_: shield (a shield is a weapon category), guard

**Perfect parry**:
A block started just before a hit lands; the projectile flies back to whoever fired it.
_Avoid_: counter, deflect, reflect

**Shove**:
A weak, close-range push with no reload, done with the fire button when no weapon is ready.
_Avoid_: melee, punch, grab

**BRO SMASH**:
A fully charged shot fired while the BRO gauge is full; it hits and launches far harder.
_Avoid_: super, ultimate, special

**Drop-through**:
Down + jump on a thin platform to fall through it.
_Avoid_: drop, fall-through

## Economy

**Tape**:
The single currency: rolls of grey gaffer tape Nigel pays instead of cash, spent only on fusion. A won fight pays 30 + 10 per star (80 + 20 per star against a boss); a lost one pays the jobber fee.
_Avoid_: coins, gold, money, cash

**Jobber fee**:
The 15 tape paid for a lost fight: booked to lose, paid to lose.
_Avoid_: consolation prize

**Collection**:
The weapons the player owns between fights, each with its copies and fusion level. A fight starts with 2 weapons from the collection; weapons dropped by bots never join it.
_Avoid_: inventory, deck, arsenal

**Duplicate**:
An extra copy of a weapon already in the collection, the input of fusion.
_Avoid_: card, shard

**Fusion**:
Taping duplicates onto a weapon, for tape, to raise its fusion level. Rarity never changes.
_Avoid_: upgrade, merge, craft

**Fusion level**:
Plain, Taped, Double Taped or Gold Tape; shown by the tape on the weapon, worth at most +20% damage. Fights are tuned for Plain.
_Avoid_: weapon level, power level

**Lost & Found box**:
A delayed reward box (Shoebox, Carton or Boss carton) placed in advance on a road node, holding duplicates, tape and one `???` slot; its label lists the rest. One unlocks at a time, and every fight played takes 15 min off.
_Avoid_: chest, loot box, crate

**Box slot**:
One of the 2 places in Nigel's van where a Lost & Found box waits or unlocks; a box that finds no free slot waits on the road.
_Avoid_: inventory slot

**Stars**:
0 to 3 per fight: win the fight, never stay down (no kick-out used), one showstopper. The best result is kept; stars never gate the road.
_Avoid_: rating, grade, score

**Showstopper**:
A perfect parry or a K.O. by BRO SMASH, the condition of the third star.
_Avoid_: combo, highlight

**Outfit**:
A cosmetic set of Nigel's print-shop merch worn by The Local Kid, always keeping the red hoodie or the mask; it changes the look, the cardboard fans' signs and the road poster, never the stats. v1 has 4: two at 8 and 16 stars, one tee per boss beaten.
_Avoid_: skin, costume
