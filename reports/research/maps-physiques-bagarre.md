# Physics brawler maps: what makes a venue fun, readable and stable

Date: 2026-10-26 · Decision it unblocks: how to design the first real arena (16 m wrestling ring in a high-school gym, you vs 3 bots, every set piece physical, things move and break but the map is never left wrecked, K.O. by hits not ring-outs) on mobile web (three.js + Rapier).

Legend: **[src N]** = source in §4. "Proposal" = our own arithmetic for Broskis, not a measurement.

## 1. Twelve design rules

1. **One sentence, three words.** Fall Guys only shipped a level if it could be explained in three words ("if you can't explain the level in three words, it's too complex") and played without a tutorial [src 1, 2]. Party Animals' producer: the best rule is one you never explain; it should already be taught by real life or by another game [src 3]. *Broskis:* each gym set piece = one verb a 13-year-old already knows (the hoop falls, the bleachers fold, the ball cart spills).

2. **Escalate on a clock, in 2–3 phases.** Fall Guys' Block Party runs ~45 s of plain walls, ~42 s of walls + jump bars, then a "cramped" phase where the floor shrinks and gaps tighten [src 4]. Party Animals' Last Stand maps all escalate on a timer: gas rises (Ichiban), bonfires die one by one (Winter Is Coming), the submarine sinks after 3 missiles (Typhoon), ropes snap over time (Beat-Up Bridge) [src 5, 6]. *Proposal:* a 60–90 s band fight → phase 1 (0–25 s) static props only, phase 2 (25–55 s) first moving hazard, phase 3 (55 s+) one big set piece. Boss fights use their own phase triggers.

3. **Telegraph with the terrain, then strike.** Sakurai: a terrain change that signals incoming damage is "fun to anticipate and react to while fighting" [src 7]. Smash's transforming stages raise the new layout from the floor so nobody is caught off guard [src 8]. Fall Guys' Hex-a-Gone tile turns white, then drops exactly 1 s later [src 9, 10]. Brawl Stars launch pads wait 1 s before launching and then cool down 3 s [src 11]. *Rule:* warning ≥ 1 s (≥ 1.5 s on mobile, since the thumb is slower than a pad), visible from the camera (colour + shake + sound), then a cooldown ≥ 3 s before the same hazard fires again.

4. **A hazard is a weapon both sides can aim.** Gang Beasts' Grind and Incinerator are about *throwing* opponents into the grinder or furnace; the grinders turn slowly and take force to escape [src 12, 13]. Party Animals' Typhoon: throw enemies into open missile hatches [src 5]. Smash's Boxing Ring light (125 HP) drops on whoever is under it when it is hit or jumped on enough [src 14]. *Broskis:* hazards deal **damage + stun** (K.O. comes from hits), and the player can trigger them on purpose (hit the hoop's support → it swings down on the bot under it). Rule from R12: bots can hurt each other, so hazards hit bots too.

5. **Three size classes of props, and nothing in between.** Stick Fight mixes crates that players and bullets push, destructible blocks, and weapons that fall from the sky [src 15, 16]. Rumbleverse lets you rip street furniture (stop signs, mailboxes) out of the ground to swing it [src 17]. Party Animals' Black Hole Lab is about grabbing *heavy* objects to stay put [src 6]. *Proposal for Broskis (character ≈ 1 unit tall):* **pick-up** (< 0.5× character, light, becomes a weapon: ball, cone, water bottle); **pushable** (0.5–1.5×, can be shoved or knocked over by a hit, never picked up: ball cart, vaulting box, folding bench); **set piece** (> 2×, jointed or kinematic, only moves when the script or a big hit says so: hoop, bleachers, scoreboard). A prop that is ambiguous ("can I lift this?") breaks Human: Fall Flat's promise "if you think you could move something, you probably can" [src 18].

6. **Props must never trip the characters.** Gang Beasts removed the characters' feet "because the feet were getting caught on things" and put an invisible ball between the legs to slide over ground clutter [src 19]. *Rule:* debris and small pick-ups do not collide with fighters' feet (collision groups), only with the floor and with weapons; only pushables and set pieces block bodies.

7. **Colour = function, one code for the whole game.** Fall Guys built a colour/pattern system so players recognise interactive elements at a glance, and kept levels "visually clean and simple" with primary colours because so many characters are on screen [src 2, 20]. Knockout City used simple primitive shapes and colours to separate spaces [src 21]. Sakurai keeps stage colours muted so fighters stay readable [src 8]. *Proposal:* one accent (e.g. hazard yellow-black stripes) reserved for "this will move/hurt", one for "you can pick this up"; the gym floor and walls stay desaturated so the 4 fighters pop.

8. **Size the ring for encounters, not for the crowd.** Fall Guys capped at 60 players because 100 did not change what any player felt; what matters is how many people share the same space [src 22]. Brawl Stars counts everything in tiles (1 tile ≈ projectile width; "close range" < 4.67 tiles) and forbids long narrow corridors in its editor (min. gap between obstacles) [src 11, 23, 24]. *Proposal:* 16 × 16 m = 256 m², 4 fighters → 64 m² each (≈ 8 × 8 m). Keep ≥ 60 % of the ring floor open; cover (posts, a pushed cart) in islands ≥ 2 m apart so a bot can never pin you in a dead end.

9. **Break gradually, never all at once, and the map heals.** Party Animals' Wind Tunnel levers "gradually break with increased use"; Beat-Up Bridge ropes snap one by one [src 6]. Brawl Stars walls and boxes are destructible but the map has a fixed lifetime (one match) [src 11]. In Smash, the hazards switch exists exactly because overwhelming, unpredictable breakage decides matches [src 25, 8]. *Rule:* each breakable has HP and 2–3 visual states; a broken set piece is reset (re-hung, rolled back, swapped to intact) after N seconds or between waves, so the arena is playable at second 90 as at second 0.

10. **Anti-jam rules for every moving piece.** In Party Animals' Typhoon you cannot stall the round by wedging an object in a closing hatch: the next hatch opens anyway [src 5]. *Rule:* any kinematic set piece follows its timeline whatever is in its way; it pushes or crushes (damage + knock-back), it never waits on a physics contact.

11. **Slapstick comes from timing, weight and sound, not from complexity.** Fall Guys: "falling over is basically their superpower", "as soon as you lose the ragdoll-ness, you lose the comedy"; a level must have room for "epic one-in-a-million impacts" [src 26, 2]. Party Animals generates sounds from drag speed and collision force rather than canned clips [src 27]. TRDS's joke is that the character's balance shifts with the weight of what it carries [src 28]. *Broskis:* a bot flattened under the falling scoreboard, a ball cart that spills 20 balls, a bench that see-saws — each with an impact sound scaled by velocity and a commentator bark.

12. **Cut physics you can't afford rather than fake it badly.** Human: Fall Flat cut cloth sails when porting to consoles that lacked CPU, and made unsupported actions "unattractive to try" [src 18]. Party Animals had 16 ms per frame for rendering, logic, network and sound on old consoles; saving 2 ms was "1/8 of the performance" [src 27]. Fall Guys had to pull back ragdoll simulation to scale to 60 players [src 26]. *Rule:* if a set piece costs more than its share of the budget below, it becomes kinematic (animated, still collides) instead of dynamic.

## 2. Physics performance practices for mobile web (Rapier + three.js)

Budget frame (proposal for a Galaxy A55-class phone, to be measured with `tools/perf/telephone.mjs`): 16.6 ms at 60 fps, target physics ≤ 3 ms p95 including sync to three.js.

- **Fixed step + accumulator + interpolation.** Step at 1/60 s, cap at 5 steps per frame (or clamp delta to 0.1–0.25 s), interpolate render transforms with lerp/slerp. A variable step changed final positions by up to 42 m and pushed a body through a 20 cm floor in a measured test [src 29, 30]. Unity gives the same advice on mobile: match the step to the target rate and lower the max allowed step so a hitch slows physics instead of spiralling [src 31].
- **Let things sleep, wake them on purpose.** Rapier excludes resting bodies from the sim; sleep is decided per *island* (bodies touching or jointed), and waking one body wakes the whole island [src 32, 33]. Consequence: don't stack 20 balls touching a jointed hoop that moves every 10 s; keep idle props physically separated from kinematic set pieces. Wake pick-ups explicitly when a hit lands near them.
- **Count active bodies, not total bodies.** Proposal: ≤ 40 *awake* dynamic bodies during a fight (4 fighters + ~10 props + ~20 debris), any number asleep. Rapier JS handles thousands of simple bodies on desktop [src 34], but per-body JS↔WASM reads used to create garbage: 1,000 bodies cost 52.8 ms/frame on Chrome before a scratch-buffer API dropped it to 14.1 ms [src 35]. Read `translation()/rotation()` once per awake body per frame, skip sleeping ones, reuse objects.
- **Primitive colliders only.** Boxes, capsules, spheres, convex hulls; no trimesh on dynamic bodies. Unity's mobile guide gives the same advice and also says to prune layer pairs that never need to collide [src 31, 36]. In Rapier, use collision groups (debris ↔ floor only; pick-ups ↔ floor/weapons/fighters' hands).
- **Mass ratios ≤ 10:1 in anything jointed or stacked.** PhysX: solvers converge badly when a light body sits between heavy ones; avoid ratios above 10 [src 37]. Fake "heavy" with damping, kinematic phases or scripted impulses rather than a 500 kg scoreboard on a 2 kg chain.
- **Solver iterations: default 4, raise per object, not globally.** Rapier's default is 4 iterations; more is more accurate and slower [src 38]. Use soft CCD for fast thrown props, full CCD only for the few fastest projectiles [src 39].
- **Breakables are pre-fractured and swapped.** Swap the intact mesh for an authored broken version + a pooled set of debris bodies. Runtime fracture measured 5.0 ms vs 0.18 ms for a swap [src 40]; a Unity dev measured 8–14 ms per runtime Voronoi cut and found the real killer was garbage collection, so every debris body is pre-allocated in a pool at load [src 41].
- **Debris lifetime and global cap.** Debris turns kinematic/fixed once settled, then fades or sinks after a delay, under a global cap that removes the oldest first [src 42]. Proposal: cap 24 debris bodies, settle → freeze after 1 s, fade at 4–6 s. Set pieces reset (rule 9) rather than accumulate.
- **Kinematic for scripted motion.** Moving hazards are kinematic bodies driven by `setNextKinematicTranslation/Rotation` on a timeline: deterministic, cheap, they push dynamic bodies, they can't be jammed (rule 10). Unity: move physics bodies through physics methods, never teleport them [src 31].
- **Mobile touch readability.** Camera stays far enough to show the whole 16 m ring in landscape; hazards telegraph on the floor (decals, shadows of falling objects) because a top-down/three-quarter mobile camera reads the ground better than heights. Brawl Stars spent a year-long beta reworking its touch controls to suit mobile [src 43]; any hazard that demands precise dodging must leave ≥ 1.5 s (rule 3).

## 3. Five set pieces for the high-school gym

1. **The basketball hoop on a swing arm** (Smash Boxing Ring light + Gang Beasts Gondola cables) [src 14, 13]. The backboard hangs from two cables/joints with HP. Hit the supports or jump-slam the ring ropes nearby → one cable snaps, the backboard swings like a pendulum across a marked lane (floor shadow grows 1.5 s before), then the second snap drops it. Hits whoever is under it, bots included. Reset: janitor's winch re-hoists it after 20 s.
2. **Folding bleachers that close in** (Fall Guys Block Party walls + Party Animals timed escalation) [src 4, 6]. Phase 3: the telescopic bleachers along one side motor in, 1 row per 3 s, shrinking the ring-side walkway; anything in the way is pushed (kinematic, can't be jammed). Players can climb the top row for height. Reset: they retract between waves.
3. **The ball cart avalanche** (Stick Fight crates + Fall Guys "one-in-a-million") [src 15, 2]. A pushable cart of 12–20 dodgeballs. Knock it over → balls scatter (light pick-ups, become throwable weapons for 8 s, then fade and the cart refills). Cheap physics: balls are spheres, debris group, cap applies.
4. **The scoreboard / shot clock** (Rumbleverse ripped-out street furniture + Smash hazard on a timer) [src 17, 7]. Each time the shot clock hits 0 the buzzer sounds and the scoreboard shakes (warning); on the third buzzer it falls on a floor zone marked in hazard stripes. Its broken chunks are pre-fractured, swapped, and cleared by the next phase.
5. **Gym mats and vaulting box as see-saws** (TRDS weight comedy + Gang Beasts slapstick) [src 28, 19]. A springboard and a stacked vaulting box near the ring apron: land a heavy hit on the board end and whatever stands on the other end is launched up (stun, comedic arc, not a ring-out). A gym bench on a rolled mat works as a see-saw. Pure dynamic props, no script, mass ratio ≤ 10:1.

Each passes the three-word test: "hoop swings down", "bleachers close in", "balls go everywhere", "buzzer drops scoreboard", "board launches bro".

## 4. Sources

1. GamesBeat, Fall Guys interview (three-word rule) — https://gamesbeat.com/fall-guys-ultimate-knockout-how-mediatonic-crafted-a-cute-battle-royale/
2. PC Games Insider, Mediatonic on Fall Guys levels (one sentence, one-in-a-million impacts, clean primary colours) — https://www.pcgamesinsider.biz/feature/69833/how-mediatonic-made-the-takeshis-castle-of-video-games-in-fall-guys/
3. Party Animals producer Luo Zixiong (don't explain rules; cut map ideas) — https://mp.weixin.qq.com/s/cOlnkAILjmHN_p5X0Ym1Yg
4. Fall Guys wiki, Block Party phases — https://fallguysultimateknockout.fandom.com/wiki/Block_Party
5. Party Animals wiki, Typhoon (hatches, anti-jam) — https://partyanimals.wiki.gg/wiki/Typhoon
6. Party Animals launch press release, all 20 maps — https://www.gamespress.com/Party-Animals-the-1-Most-Wishlisted-Upcoming-Game-Launches-on-Steam-an
7. Sakurai on Smash ("terrain change signals incoming damage") — https://nintendoeverything.com/sakurai-on-essance-of-smash-bros-wii-u3ds-customization-fighting-genre-more/
8. Source Gaming, stage design in Melee (readability, transforming stages) — https://sourcegaming.info/2017/07/22/melee_stage_design/
9. Fall Guys wiki, Hex-A-Gone (tile turns white) — https://fallguysultimateknockout.fandom.com/wiki/Hex-A-Gone
10. Steam guide, Hex-a-Gone 1 s delay — https://steamcommunity.com/sharedfiles/filedetails/?id=2242108266
11. Brawl Stars wiki, Map Maker (destructibles, launch pad 1 s / 3 s) — https://brawlstars.fandom.com/wiki/Map_Maker
12. Gang Beasts wiki, Grind — https://gangbeasts.fandom.com/wiki/Grind
13. Giant Bomb, Gang Beasts stages (Gondola cables, Incinerator) — https://giantbomb.com/wiki/Games/Gang_Beasts
14. SmashWiki, Boxing Ring (light fixture 125 HP, ropes) — https://www.ssbwiki.com/Boxing_Ring
15. Stick Fight wiki, level types (crates, destructibles) — https://stickfightgame.fandom.com/wiki/Stick_Fight:_The_Game
16. GameMite, Stick Fight review (box towers, weapons from the sky) — https://www.gamemite.com/games/stick-fight-the-game/review/
17. GamesBeat, Rumbleverse (environmental weapons) — https://gamesbeat.com/rumbleverse-slams-onto-the-scene-with-melee-mayhem/
18. TheGamer, Tomas Sakalauskas (cut cloth on consoles; make unsupported actions unattractive) — https://www.thegamer.com/human-fall-flat-interview-tomas-sakalauskas/ · PS4Blog ("if you think you could move something…") — https://www.ps4blog.net/2017/04/ps4blog-net-interview-tomas-sakalauskas-on-human-fall-flat/
19. MCV/Develop, Boneloaf (no feet, invisible ball) — https://mcvuk.com/business-news/when-we-first-started-we-didnt-really-know-what-we-were-doing-how-gang-beasts-became-an-international-success/
20. GameSpot, Fall Guys colour/pattern system — https://www.gamespot.com/articles/fall-guys-heres-how-the-developers-make-its-levels/1100-6481433/
21. Willem Kranendonk, Knockout City level design — https://kranendonk-willem.medium.com/knockout-city-conception-to-execution-of-an-original-multiplayer-level-9fbb816dfc40
22. GamesRadar, Fall Guys 60 vs 100 players — https://www.gamesradar.com/fall-guys-interview/
23. NamuWiki, Brawl Stars tile units — https://en.namu.wiki/w/%EB%B8%8C%EB%A1%A4%EC%8A%A4%ED%83%80%EC%A6%88/%EB%B8%8C%EB%A1%A4%EB%9F%AC/%EC%84%B8%EB%B6%80%EC%82%AC%ED%95%AD
24. Brawl Stars map creator rules (no narrow corridors, no traps) — https://en.androidayuda.com/games/Tutorials/brawl-stars-map-creator/
25. SmashWiki, stage hazards and the hazard switch — https://www.ssbwiki.com/Stage_hazard
26. GamesBeat (as 1), "falling over is their superpower", ragdoll at scale
27. GCORES, Party Animals (16 ms budget, physics-driven sound) — https://www.gcores.com/articles/194833
28. Xbox Wire, TRDS origin (weight of carried boxes) — https://news.xbox.com/en-us/2020/04/01/totally-reliable-delivery-service-arrives-today-with-xbox-game-pass/
29. Rapier + three.js course, fixed vs variable step measured — https://spareilleux.github.io/learn/threejs/10-physics-rapier-wasm/
30. Fixed-step accumulator for three.js — https://salivity.github.io/three.js/article/three-js-game-loop-with-fixed-timestep-physics
31. Unity, mobile physics optimisation — https://unity.com/blog/games/optimize-your-mobile-game-performance-get-expert-tips-on-physics-ui-and-audio-settings
32. Rapier docs, IslandManager (sleep per island) — https://docs.rs/rapier2d/latest/rapier2d/dynamics/struct.IslandManager.html
33. Rapier docs, RigidBodyBuilder (can_sleep, CCD, soft CCD) — https://docs.rs/rapier3d/latest/rapier3d/dynamics/struct.RigidBodyBuilder.html
34. DEV, Rapier vs Matter active bodies FPS — https://dev.to/jerzakm/this-little-known-javascript-physics-library-blew-my-mind-57oo
35. rapier.js PR #337, GC cost of translation()/rotation() — https://github.com/dimforge/rapier.js/pull/337
36. Unity docs, layer collision matrix — https://docs.unity.com/en-us/engine/6000.0/manual/physics-section/physics-overview/physics-optimization/cpu/collision-layers
37. PhysX docs, joints and mass ratios — https://nvidia-omniverse.github.io/PhysX/physx/5.4.2/docs/Joints.html
38. Rapier docs, IntegrationParameters (4 solver iterations) — https://docs.rs/rapier3d/latest/rapier3d/dynamics/struct.IntegrationParameters.html
39. Same as 33 (soft CCD vs full CCD)
40. Springer, real-time vs pre-fracturing (5.00 ms vs 0.18 ms) — https://link.springer.com/article/10.1007/s11042-022-13049-x
41. Polylusion, destructible buildings (swap + pools, 8–14 ms runtime cut) — https://polylusion.com/blog/how-we-built-destructible-buildings
42. Debris despawn / settle / global cap pattern — https://engine.arthonier.com/docs/services/destruction-service
43. GDC Vault, Brawl Stars controls redesign — https://www.gdcvault.com/play/1025751/Designing-Two-Tasty-Cores-Three

Gaps: no public GDC talk found specifically on Gang Beasts or Party Animals map building; no published physics budget for mid-range Android in web games. The 3 ms / 40 awake bodies / 24 debris figures are proposals to be measured on our phone profile before they become rules.
