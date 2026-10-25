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

**Road**:
The home screen path showing finished fights, the next one, and the rest partly hidden.
_Avoid_: map, journey, level select

## Fighters

**Gang**:
A group of 3 bots fought at the same time, able to hurt each other.
_Avoid_: band, wave, squad

**Boss**:
A dedicated entity with its own attacks and phases, fought alone at the end of a chapter.
_Avoid_: elite bot, big bot

**Weapon**:
A real-world object a fighter shoots or charges; one bot drops its weapon on K.O.
_Avoid_: item, power-up, object card
