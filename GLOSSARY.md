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
