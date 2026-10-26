# Free 3D packs for the high-school GYM arena (kitbash survey)

**Decision this unblocks:** which free asset packs we kitbash into the cartoon gym arena (glTF/GLB,
low-poly, whole arena <= ~60k tris, <= ~30 draw calls after merging), and what we must model in Blender.
Surveyed 2026-10-25 from the web pages only (nothing downloaded). Triangle counts are what the authors state;
everything marked "verify" must be checked after download.

## Licence rule applied
- **Green:** CC0, or a licence that *explicitly* says the files may ship inside a game.
- **Amber:** commercial use allowed, but "do not redistribute the files" with no explicit game carve-out.
  A web game serves the GLB files to any browser, so get a one-line written OK from the author first.
- **Red:** CC-BY-SA / GPL (share-alike) or unclear. CC-BY is usable but forces a credits screen.

## Candidate table

| # | Pack (author) | URL | Licence (quoted) | Formats | Tris | Style | Gym items covered |
|---|---|---|---|---|---|---|---|
| 1 | **School kit** (Polyfork) | polyfork.dev/api/kits/school-456eda | Green. Asset API: "Use in commercial projects, no attribution. No redistribution of the files themselves." Licensing page: "Your game can ship the models inside it; the files as standalone assets stay here." | GLB, FBX, OBJ, USD, + three.js ES module | 28 to 1,618 per part (most 300 to 750) | Flat-shaded faceted, **one shared material** (named, retintable), no texture | Gym Floor Mat 444, Vaulting Horse 656, Wall Bars 566, Climbing Rope 785, Ball Bin 724, Basketball Backboard 724, Folding Dining Table 728, Stacking Pupil Chair 564, Hall Stage Deck 322, Pendant Strip Light 426, School Wall Module 608, Internal Partition Wall 360, School Door Set 684, Ceiling Bay Module 316, Pitched Roof Bay 454, School Floor Tile 172, Locker Bank 602, Exit Sign 339, Trophy Cabinet 671, Wall Clock 408, Fire Extinguisher 596, Wall Display Board 332, Flagpole 666 |
| 2 | **Stadium kit** (Polyfork) | polyfork.dev/api/kits/stadium-5db167 | Same as #1 | Same as #1 | 80 to 1,600 (Equipment Rack 6,830: avoid) | Same as #1 | Match Scoreboard 592, Ball Cart 1,155, Marker Cone Set 567, Ground Litter Bin 618, Water Bottle Crate 608, Grandstand Seating Run 836, Terrace Step Run 740, Advertising Hoarding Run 214 (banners), Substitutes' Bench 580, Tactics Board 597, Match Ball 565, Athletics Hurdle 468, Kit Bag 757, PA Horn Post 698 |
| 3 | Other Polyfork parts (same material) | polyfork.dev | Same as #1 | Same | per part | Same | Bleacher Stand Run 341 (University kit), Proscenium Curtain Bay 646 (Casino kit), buckets, wheelie bin 568, Wastepaper Bin 336, Wooden Crate 308 |
| 4 | **KayKit Prototype Bits** (Kay Lousberg) | kaylousberg.itch.io/prototype-bits | Green. "Free for personal and commercial use, no attribution required. (CC0 Licensed)" | OBJ, FBX, glTF | not stated ("low poly optimized… including mobile") | **Gradient atlas** (one 1024 texture, downsizable to 128), soft bevels: same look as our KayKit characters | Walls, floors, doors, boxes/crates, barriers, targets: generic knock-around props (verify list) |
| 5 | KayKit Furniture Bits (Kay Lousberg) | kaylousberg.itch.io/furniture-bits | Green. "(CC0 Licensed)"; free tier 50+ models | OBJ, FBX, glTF | not stated | Gradient atlas | Chairs, tables, lamps, shelves, rugs (home look, not school). We already ship `shelf_A_big` |
| 6 | KayKit Restaurant Bits (Kay Lousberg) | kaylousberg.itch.io (Bits Bundle 1 page) | Green. "Licensed for personal and commercial use, no attribution required. (CC0 License)" | OBJ, FBX, glTF | not stated | Gradient atlas | Crates, stools, tables, wall with window, floor tiles. Already in repo (`packs/restaurant`) |
| 7 | KayKit Platformer Pack (Kay Lousberg) | kaylousberg.itch.io/kaykit-platformer | Green. "(CC0 Licensed)"; free tier 120+ models | FBX, glTF, OBJ | not stated | Gradient atlas, 4 team colours | Hoops, goals, a ball, barriers, flags, signage. Arcade look, reads as a toy, not a school gym |
| 8 | **One More Rep: Gym & Fitness Props** (The SideQuest Shop) | thesidequestshop.itch.io/one-more-rep-gym-fitness-props | Green. "One More Rep is CC0 at the base tier: public domain, no attribution, redistribute it however you like." | not stated on the page excerpt (verify glTF) | 21 props, 15,214 total (~720 avg) | Gradient atlas 1024 (KayKit-style method) | Punching bag, yoga mats, medicine/slam/stability balls, chalk bucket, water cooler, kettlebells, benches, power rack (heavy-looking, weight-room more than school gym) |
| 9 | **Low Poly Sports Pack** (reodesuxz) | reodesuxz.itch.io/low-poly-sports-pack | **Amber.** "Free for personal and commercial projects. No attribution required. Please do not resell or redistribute the files." Not CC0. | FBX, GLB, OBJ, .blend | 30 models, 7,880 total | Flat-shaded, colour per material, no textures | **Boxing ring**, **bleachers**, scoreboard, basketball hoop, volleyball net, training cone, punching bag, boxing gloves, all balls, trophy |
| 10 | Kenney Building Kit / Prototype Kit / Mini Market / Furniture Kit (Kenney) | kenney.nl/assets/building-kit etc. | Green. Each page: "License: Creative Commons CC0" | GLB, FBX, OBJ | very low, not stated | Flat colours via a small shared colormap, angular, simpler than KayKit | Walls, windows, doors, roof pieces, shelves, crates, chairs. **No sports content** (Kenney "sports" tag is 2D only). Mini Arena is Roman, not a gym |
| 11 | Quaternius Ultimate House Interior / Ultimate Furniture | quaternius.com/packs/ultimatehomeinterior.html | Green. Poly Pizza: "Licence: Public Domain (CC0)" | FBX, OBJ, Blend (+GLB on Poly Pizza) | not stated | Flat colour per material (several materials per model = more draw calls before merging) | Doors, windows, ceiling lights, trash cans (3 sizes), tables, stools. No sports pack exists on quaternius.com |
| 12 | Poly Pizza single models | poly.pizza/m/5Qu-jk1CZby, /m/52-2oyc8wzE, /m/26j2bQ3zuUL | Per model. Boxing Rings (Ian MacGillivray, Zaw Imagineering) and Sports Stands (Cole Brenner): "Creative Commons Attribution" | OBJ/glTF | not stated | Mixed Google-Poly era styles | Boxing ring, stands. Usable only with a credits screen; styles will not match |
| 13 | Small CC0 one-offs | pixor.art/library/sports/basketball-hoop, dleom.itch.io/basketballs, ks-gameassets.itch.io/sport | Green. pixor: "CC0, no credit needed"; dLeom: "CC0 1.0 Universal"; KS: "Creative Commons Zero v1.0 Universal" | GLB (+blend) | hoop 452 | Varied | Hoop (452 tris), basketballs, balls |
| 14 | Grab3D "Cozy Sports Kit" | grab3d.com/models/sports/basketball-hoop | Green. "Free under CC0 for personal and commercial use, no attribution" | GLB, FBX, BLEND, OBJ | **17,840 for one hoop**, 2K PBR textures | Stylised but PBR | Too heavy for our budget; reference only |
| 15 | OpenGameArt "Bleachers" (flavio) | opengameart.org/content/bleachers | **Red.** "CC-BY-SA 4.0, CC-BY-SA 3.0, GPL 3.0, GPL 2.0" | Blend, glTF | not stated | PBR textures | Avoid (share-alike) |
| 16 | Poly Haven | polyhaven.com | Green (CC0) | glTF, blend, FBX | high (photoscan) | Photoreal PBR | **Not usable for a toon look** as models; at most a source for a wood-floor albedo we would posterize |

## Style coherence

Three visual "families" exist. Mixing inside a family is safe; mixing across families needs our own unifying pass.

1. **KayKit gradient-atlas family**: KayKit Prototype / Furniture / Restaurant / Platformer + One More Rep
   (same 1024 gradient-atlas method). Soft bevels, chunky proportions, **matches the KayKit characters
   and animations already in Broskis.** Weakness: almost no school-gym items.
2. **Polyfork family**: School + Stadium + University + Casino kits all share **one identical material**,
   real-world metre scale, origin on the ground. Covers most of the gym list. Weakness: faceted
   flat shading, more "realistic proportions" than KayKit's toy look; young site (2026), assets are
   generated in code (their tagline: "AI-native 3D assets made with code").
3. **Flat-colour-per-material family**: Kenney, Quaternius, reodesuxz. Simple, angular. Kenney and
   Quaternius mix well with each other; reodesuxz is close to them.

**The unifier that makes cross-family mixing work:** on load, throw away every source material and assign
our own toon material + palette from `src/art/tokens.js` (by Polyfork material name, by KayKit atlas
swap, by material name for flat packs). Then recompute smooth vs flat normals once for all props so
shading matches. With that pass, Polyfork shells + KayKit props read as one game. Without it, they do not.

## Recommended shortlist (max 5)

| Rank | Pack | Role | Why |
|---|---|---|---|
| 1 | **Polyfork School kit** | Backbone: shell (walls, doors, ceiling, floor), mats, vaulting horse, wall bars, rope, backboard, chairs, tables, stage deck, lights, lockers | Only free source with real school-gym content; licence explicitly lets a game ship the files; one material = trivially mergeable to 1 draw call |
| 2 | **Polyfork Stadium kit** (+ Bleacher Stand Run, Proscenium Curtain Bay) | Scoreboard, ball cart, cones, bins, bottle crates, banners (hoardings), seating runs, curtain | Same material and scale as #1, so zero coherence cost |
| 3 | **KayKit Prototype Bits** | Knock-around props (crates, boxes, barriers) | CC0, same look as our characters; physics props are what the player touches most, so they should match the fighters |
| 4 | **One More Rep** (base tier) | Fitness clutter: punching bag, mats, medicine balls, chalk bucket, water cooler | CC0, gradient atlas like KayKit, light (~720 tris/prop) |
| 5 | **reodesuxz Low Poly Sports Pack** (only after written OK) | Boxing ring (placeholder), bleachers, balls, volleyball net | Very light (7,880 tris for 30 models). Amber licence: email the author "may we ship the GLBs inside a web/mobile game?" before use. If no answer, drop it; nothing on the gym list depends only on it except the ring, which we model anyway |

Fallback if Polyfork is refused (licence risk, or Adem rejects code/AI-generated assets): Kenney Building
Kit for the shell + Quaternius Interior for doors/lights/bins + KayKit for props, and the gym-specific items
below move to "model ourselves".

### Budget sanity check (Polyfork-backboned gym)
12 wall modules 7.3k + 6 ceiling bays 1.9k + 4 doors 2.7k + 2 backboards 1.4k + 8 bleacher runs 2.7k +
scoreboard 0.6k + 10 chairs 5.6k + 3 tables 2.2k + 4 mats 1.8k + vaulting horse 0.7k + 4 wall bars 2.3k +
ball bin 0.7k + ball cart 1.2k + cones 0.6k + 2 bins 1.2k + 8 strip lights 3.4k + 4 stage decks 1.3k +
curtain 0.6k + 10 crates ~3k = **~41k tris**, leaving ~19k for the ring, banners and pickups.
Draw calls: static Polyfork set merged = 1; KayKit props = 1 atlas (instanced per type); One More Rep = 1
atlas; ring + banners + floor decal ~3 to 5. Well under 30.

## Gaps we model ourselves in Blender

1. **Wrestling/boxing ring**: the hero prop of the lore (Tuesday Night Territory, Nigel's show). Must be
   ours: turnbuckles, ropes that react, apron with Nigel's print. Nothing free matches in style or licence.
2. **Indoor telescopic bleachers** (wall-mounted, fold-out): Polyfork/reodesuxz stands are outdoor-style runs.
3. **Roof trusses / exposed steel beams** and **high clerestory windows with wire grilles**: only off-theme
   trusses exist (Casino, WW2 kits). Simple boxes + bevels, ~1 hour.
4. **Ceiling-hung swing-up basketball hoop**: Polyfork backboard is likely wall/post-mounted (verify).
5. **Gym floor with court lines**: a texture/decal of ours on a plane (2 triangles), not a model.
6. **Banners, pennants, posters** (school colours, Nigel's show bills): planes + our own textures.
7. **Stage curtain** in our palette if the Casino proscenium bay looks too ornate.
8. **Mop bucket / janitor cart, folding gym-mat stacks, scorer's table**: small, fast to make.
9. **Breakable variants** (chair that folds, crate that splits) for juice: none of the packs ship pre-fractured pieces.

## Actions before downloading
- Adem to choose: Polyfork backbone (best coverage, code/AI-generated, young licence) vs KayKit/Kenney
  fallback (more modelling work, rock-solid CC0).
- When downloading Polyfork, save a PDF of polyfork.dev/licensing next to the files (the licence is new and could change).
- Email reodesuxz for written permission, or skip #5.
- Check One More Rep ships glTF (page excerpt did not say).

## Sources
- Kenney: kenney.nl/assets/mini-arena, /furniture-kit, /category:3D (pages 1 to 4), /tag:sports
- KayKit: kaylousberg.itch.io/furniture-bits, /prototype-bits, /bits-bundle-1, /kaykit-platformer, /kay-kit-mini-game-variety-pack
- Quaternius: quaternius.com/packs/ultimatehomeinterior.html, /ultimatefurniture.html; poly.pizza/bundle/2SXnFbwFzm
- Polyfork: polyfork.dev/llms.txt, /licensing, /api/kits/school-456eda, /api/kits/stadium-5db167, /asset/bleacher-stand-run-1627c2
- itch.io: reodesuxz.itch.io/low-poly-sports-pack, thesidequestshop.itch.io/one-more-rep-gym-fitness-props, dleom.itch.io/basketballs, ks-gameassets.itch.io/sport
- Poly Pizza: /search/boxing ring, /m/5Qu-jk1CZby, /m/52-2oyc8wzE, /m/26j2bQ3zuUL
- Others: pixor.art/library/sports/basketball-hoop, grab3d.com/models/sports/basketball-hoop, opengameart.org/content/bleachers, polyhaven.com
- Repo state: `public/assets/packs/` holds KayKit restaurant (18 parts), furniture (`shelf_A_big`), hexagon, and Kenney Pirate Kit GLBs
