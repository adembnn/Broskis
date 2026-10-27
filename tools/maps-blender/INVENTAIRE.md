# Free-pack inventory reviewed for ticket #13

Contact sheets: `tools/maps-blender/out/sheet-<pack>.png` (local, gitignored).

## polyfork-school — 60 models, GLB, 28–1618 tris each
Licence (saved as `polyfork-school/LICENCE.html`): "Use in commercial projects, no attribution. No redistribution of the files themselves."
Style: flat-shaded faceted, one shared material, real-world metre scale.
Gym coverage: **gym-floor-mat** (444), **vaulting-horse** (656), **wall-bars** (566), **climbing-rope** (785), **ball-bin** (724), **basketball-backboard** (724), **folding-dining-table** (728), **stacking-pupil-chair** (564), **hall-stage-deck** (322), **pendant-strip-light** (426), **school-wall-module** (608), **school-door-set** (684), **ceiling-bay-module** (316), **school-floor-tile** (172), **internal-partition-wall** (360), **locker-bank** (602), **trophy-cabinet** (671), **wall-clock**, **exit-sign**, **fire-extinguisher**, hand-bell (500, scorer's bell!). Also: pupil/teacher/caretaker figures (~3.9k tris, too heavy/stiff for fans).

## polyfork-stadium — 71 models, GLB, 80–6830 tris (exclude stadium-terrain 25k, equipment-rack 6.8k, figures ~3-5k)
Same licence + style.
Gym coverage: **match-scoreboard** (592, 4.8 m tall — scale down), **ball-cart** (1155), **marker-cone-set** (567), **ground-litter-bin** (618), **water-bottle-crate** (608), **grandstand-seating-run** (836), **terrace-step-run** (740), **advertising-hoarding-run** (214, banner material), **substitutes-bench** (580), **match-ball** (565), **pa-horn-post** (698), **athletics-hurdle**, **tackle-dummy**, **agility ladder/bags**.

## Not downloaded (account/payment wall)
- **KayKit Prototype Bits / Furniture Bits** (kaylousberg.itch.io): free CC0 but itch.io download requires a logged-in account → skipped per instructions. We already ship `packs/restaurant` (18 KayKit parts) + `furniture/shelf_A_big`.
- **One More Rep** (thesidequestshop.itch.io): same wall; glTF format unverified.
- **reodesuxz Low Poly Sports Pack**: licence amber anyway ("do not redistribute the files", no explicit game carve-out) — skipped.

## Verdict
Neither external pack was imported. The two current arena sources are built from project-native Blender geometry so their scale, palette, collision tags, and GLB export stay consistent. The pack inventory remains here as a sourcing reference if the art direction later calls for higher-detail school assets.
