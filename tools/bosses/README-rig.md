# Rig complet et animation des boss (fiche #16)

Objectif : n'importe quel boss est **entièrement animé** (visage, queue, oreilles, tissu, mâchoire, toutes les attaques et réactions),
dans le vrai moteur, sur téléphone en paysage. Preuve complète : Gary V1 (corps rigide de test) → `public/assets/bosses/gary_rig.glb`.

## Fichiers (tous dans `tools/bosses/`)

| Fichier | Rôle |
|---|---|
| `rig_full.py` | os en plus du Rig_Medium (chaînes, nappes, visage, accessoires), poids de test, shape keys du visage, échelle de boss |
| `anim_bake.py` | cuisson : clips du jeu + mouvement secondaire (ressort) + visage + clignement + respiration, clips signature, export |
| `inject-morph.mjs`, `strip-static.mjs` | post-traitement du GLB (voir « Pièges de l'exporteur ») |
| `engine-check2.mjs` | preuve dans le vrai moteur (téléphone 915×412, HUD tactile) : séquence vivante + clips forcés + mesures |
| `rig_demo_gary.py`, `build-rig-demo.mjs` | démo de bout en bout sur Gary V1 (n'écrit rien de `gary.py` ni de ses fichiers) |
| `glb-inspect.mjs`, `clips-coverage.mjs`, `glb-track.mjs` | inspection d'un GLB, couverture des clips, valeur d'une piste |

Commande complète : `node tools/bosses/build-rig-demo.mjs [--scale 2.2]` (Blender → optimisation meshopt → `public/assets/bosses/gary_rig.glb`),
puis `node tools/bosses/engine-check2.mjs gary_rig --clips "idle,run:side,hit,boss_slam,boss_roar,cheer" --frames 12`.
Les images vont dans `reports/bosses/moteur2/<nom>/` (planches de contact JPEG archivées dans `reports/bosses/moteur2/planches/`).

## Ce que le moteur fait (lu dans le code, c'est le cahier des charges)

- **Noms de clips** : 13 clips du perso (`idle run hit hitB death cheer jump dodge block throw cast castLong raise`) + 3 de saut
  (`jumpStart jumpAir jumpLand`, `fighters/loader.ts`) + les clips du pack (`animation/pack.ts` `PACK_CLIPS`). Aucun clip de boss n'est appelé par le moteur :
  les attaques propres au boss s'appellent par `animator.play('nom', {loop:false, onFinished})` (à brancher côté gameplay, voir plus bas).
- **Mélange** : `FighterAnimator.addClip` garde le PREMIER clip d'un nom. Les clips du GLB passent avant ceux du pack : un clip du boss nommé comme un clip
  du pack le remplace. Le pack n'est ajouté que si le modèle a un os `hips`. Des clips du pack, seules les pistes `*.quaternion` et `hips.position` sont gardées.
- **Deux couches** : la couche de base (mixeur : locomotion, coups, KO, victoire) joue TOUTES les pistes du clip, os extras compris. La couche haut du corps
  (`playUpper` : tir, lancer, garde) n'évalue que les rotations de 14 os (`UPPER_BONES`). Les os inconnus ne sont jamais touchés par les couches
  procédurales (regard, penché, fouet, respiration) : ils ne suivent que ce que le clip de base leur dit.
- **Matériaux** : `toonify` remplace chaque matériau par un `MeshStandardMaterial` (la texture « palette » est conservée) et ajoute une coque de contour (« vinyl shell »).
- **Échelle** : `LOCAL_TOKENS.fighterScale = 0.7` pour tous les combattants, rien par boss.

## Rig : API (`rig_full.py`, dans Blender : `import rig_full as rf`)

Les 41 os et la pose de repos ne sont jamais modifiés : `rf.snapshot_base(arm)` puis `rf.verify_base_untouched(arm, snap)` (écart mesuré 0.0).
Noms sans point (GLTFLoader supprime les points) : `sec_<chaine>_<nn>` (mouvement secondaire), `face_<nom>`, `acc_<nom>`.

```python
rf.add_chain(arm, "tail", "hips", start=(0,0.22,0.42), direction=(0,1,-0.12), length=0.95, n=5, freq=2.2, zeta=0.22)
rf.add_chain(arm, "ear", "head", start=(0.36,0.05,2.02), direction=(0.45,0,1), length=0.5, n=3, mirror=True)   # _l (+X) et _r
rf.add_cloth(arm, "cape", "chest", top_left=..., top_right=..., drop=(0,0.18,-1), length=0.9, cols=3, rows=3)  # chaînes couplées
rf.add_face_rig(arm, center=(0,0,1.66), radius=0.5, front=-0.5)      # face_jaw, face_lid_up/lo_l/r, face_brow_l/r, face_eye_l/r, face_mouth_l/r
rf.add_accessory_bone(arm, "belly", "spine", head, tail)             # acc_belly : sa respiration (scale) est cuite dans idle
rf.weights_for_chain(mesh, "tail", arm, root_bone="hips", root_len=0.12)   # poids de test (chapeaux le long de la chaîne)
rf.weights_for_cloth(mesh, "cape", arm); rf.weights_single(mesh, "face_jaw", arm); rf.weights_nearest_bones(mesh, bones, arm)
rf.make_tube(...), rf.make_cloth_grid(...), rf.separate_islands(obj), rf.island_center(obj)    # géométrie et découpe de test
rf.add_face_shapes(mesh, landmarks, arm=arm, amplitude=2.0)   # blink mouthA mouthE mouthO mouthOpen smirk angry dazed pain
rf.apply_boss_scale(arm, 2.2)                                 # en dernier (export_boss(scale=2.2) l'appelle)
```
Paramètres de ressort par chaîne : `freq` (Hz), `zeta` (amortissement : < 1 = dépasse puis revient), `gravity`, `limit_deg`, `couple` (nappes).
Tout est enregistré dans la propriété `rig_full` de l'armature (JSON, exporté en extras glTF du noeud `Rig`).
**Règles pour le kit de modélisation** : un mesh à shape keys ne se joint à rien ensuite (le faire AVANT `lib.merge_by_bone_group` en lui donnant un `grp` à part,
puis ajouter les formes APRÈS la fusion, comme `rig_demo_gary.py`) ; max 4 influences par sommet ; chaque os de chaîne doit avoir des sommets pondérés
(sinon la piste est inutile) ; pas de point dans les noms d'os.

## Animation : API (`anim_bake.py`, `import anim_bake as ab`)

```python
ab.bake_game_clips(arm)          # les 24 clips du corps que le moteur demande, queue/oreilles/tissu/visage cuits dedans
ab.bake_face_clips(arm)          # clips « visage seul » face_angry, face_pain... (jouables en parallèle, voir correctif 3)
sig = ab.Signature(arm, "boss_slam", base="idle")           # clip signature pose à pose
sig.key(0, {}); sig.key(10, {"upperarm.l": dict(p=-165), "chest": dict(p=-14), "hips": dict(p=-6, loc=(0,0.05,-0.08))}, ease="out", mark="armé")
sig.key(14, {...}, ease="snap", mark="impact"); sig.key(36, {...}, ease="inout")
sig.expression(0, "effort", 0.6).expression(14, "shout").expression(36, "neutral"); sig.bake()
ab.export_boss("out.glb", arm, scale=2.2)                   # export + pistes de morph + purge des pistes statiques
```
- **Axes des deltas** (degrés, repère de l'armature, +Y = derrière, le perso regarde -Y, sa gauche = +X), appliqués après la pose de base, autour de la
  tête de l'os : `p` pitch autour de X (+ = penche vers l'avant ; pour un bras qui pend, p négatif = le lever devant), `r` roll autour de Y (+ = le haut va vers +X),
  `y` yaw autour de Z (+ = tourne vers la gauche du perso), `loc=(x,y,z)` mètres (hips seulement).
- **Courbes** : `linear in out inout snap` (démarre très vite : frappe) `back` (dépasse puis revient : anticipation/rebond) `bounce` `hold`.
  L'ease est celle de l'ARRIVÉE sur la clé. Cadence 30 i/s (celle du pack : mêmes durées, donc les repères de lâcher mesurés par `pack.ts` restent justes).
  `mark=` imprime le repère en images : à 30 i/s, `armé` 10 = 0,33 s, `impact` 14 = 0,47 s (à donner au gameplay pour la boîte de coup).
- **Mouvement secondaire** : ressort-amorti positionnel (pointe de chaque os suivie par un ressort, longueur d'os conservée, limite d'angle), simulé sur le
  mouvement des os parents du clip, 4 sous-pas par image, réchauffé 3 tours pour les boucles. Cuit en rotations dans CHAQUE clip du corps.
- **Visage** : table `EXPR` (neutral angry shout pain dazed smirk laugh surprise effort blink : os en « intention » + shape keys) et `CLIP_EXPR` (quelle expression
  par clip : grimace sur hit/hitB, rire sur cheer, effort à la course...). Clignement automatique (idle ×4 : 2 clignements par boucle de 4,3 s, cheer, jumpAir, walk).
  Les deux tables se modifient par boss avant `bake_*`. Respiration : `acc_belly` (scale ±3 %) si l'os existe, sinon celle du moteur (procédurale sur la poitrine).
- **Idle** : cuit sur 4 cycles (4,27 s) pour que clignement et mouvement secondaire ne se répètent pas toutes les secondes.

## Preuves (Gary V1 + rig, `reports/bosses/moteur2/planches/`)

Sorties de commande :
```
glb-inspect gary_rig.glb : 1291 Ko · 72 joints (31 supplémentaires) · morph Gary_mascotface_head 9 cibles · 52 clips
clips-coverage : 24 clips du corps, durées IDENTIQUES à l'original (idle ×4 voulu), manquants : aucun   (reports/bosses/moteur2/clips-coverage.txt)
engine-check2 : erreurs console : aucune · appels de dessin 72 · 30 000 triangles (scène complète, 2 combattants)
os extras, déplacement monde sur `run` (m) : queue 0,07 → 0,28 (pointe) · oreilles 0,10 → 0,20 · cape 0,15 → 0,30
morph (déplacement mesuré par three, amplitude 2) : mouthOpen 0,22 m · smirk 0,15 · mouthO 0,13 · mouthA 0,13 · mouthE 0,12 · pain 0,12 · dazed 0,10 · angry 0,09 · blink 0,05
échelle ×2.2 : hauteur mesurée 4,21 m (soit 1,91 m ÷ 2,2) contre 1,74 à 1,92 m à ×1 selon la pose au moment de la mesure (oreilles dressées ou non), clips et hips.position cohérents (planche gary_rig_x22__boss_slam-planche.jpg)
```
Images regardées (planches de 12 images) : `run` (queue qui fouette, oreilles qui retombent en retard, cape), `hit` (grimace : paupières serrées, sourcils, oreilles
projetées), `cheer`, `boss_slam` (bras levés, chute du buste, mâchoire et oreilles suiveuses, retour), `boss_roar` (tête rejetée en arrière, bras écartés, cri),
`morph-planche` (chaque forme à fond), `idle` (clignement visible), `faceextra` (clip `face_pain` joué EN PARALLÈLE d'`idle` : yeux serrés, sourcils).

## Échelle de boss (×1,8 à ×3)

`rf.apply_boss_scale(arm, S)` cuit S dans les sommets (et leurs shape keys), les positions des os et les translations animées de toutes les actions (hips.position) ;
l'armature reste à l'échelle 1 (pas d'échelle de noeud : la coque de contour garde une épaisseur constante) et le facteur est écrit dans les extras du noeud `Rig`
(`bossScale`). Côté moteur, `fighterScale` ne change pas : le boss est simplement plus grand dans son repère. Il manque 4 choses (correctif 2) : cadence de course
(foulée ×S), pivot des vrilles d'éjection, capsule de collision, hauteur des projectiles. Les clips du pack n'ont pas besoin d'être recalés
(`fitClipToRig` ne corrige que le décalage de repos) parce que tous les clips du corps sont cuits dans le GLB, hips.position mis à l'échelle.

## Correctifs moteur proposés (`src/` n'a pas été touché)

1. **Les contours ignorent les morph targets** (preuve : `engine-check2` affiche `shellSharesInfluences:false`). `src/scene/render/toon.ts`, `buildShell`, après la ligne 128
   (`shell.castShadow = false;`) :
   ```ts
   // les morph targets (visage) : la coque doit lire les mêmes poids que le mesh, sinon le contour reste sur la forme de repos
   shell.morphTargetInfluences = mesh.morphTargetInfluences;
   shell.morphTargetDictionary = mesh.morphTargetDictionary;
   ```
   Le `onBeforeCompile` du contour injecte `outlineNormal` après `begin_vertex`, avant les chunks morph/skinning de three : le contour suit donc le morph.
   Sans ce correctif, un visage animé par morph a un liseré immobile qui traverse la bouche ouverte. À vérifier à l'écran après le patch.
2. **Échelle de boss.** Lire le facteur dans le GLB, pas dans le catalogue : `const bossScale = (root: THREE.Object3D) => root.getObjectByName('Rig')?.userData.bossScale ?? 1;`
   - `fighters/rig.ts` ligne 94 : `PIVOT_Y * LOCAL_TOKENS.fighterScale * bossScale(root)` ; ligne 103 : passer `bossScale(root)` au `FighterAnimator` en 6ᵉ paramètre `strideScale`.
   - `animation/animator.ts` ligne 681 : `runSpeed * this.baseScale * this.strideScale` ; `fighters/index.ts` lignes 134 et 595 : multiplier `nat * LOCAL_TOKENS.fighterScale` par `rig.animator.strideScale`.
   - Physique : `gameplay/character.ts:45` (capsule Rapier), `projectiles.ts:111,224`, `ai/sense.ts:81`, `launch.ts:51-105` utilisent `CHARACTER_RADIUS/HALF_HEIGHT` globaux :
     ajouter un `scale` par combattant (`FighterDef.bossScale` = la même valeur) sinon le boss est ×S visuellement mais touchable comme un perso normal (hors de mon périmètre : gameplay).
3. **Jouer le visage à part** (quand l'attaque passe par la couche haut du corps, qui ignore le visage ; ou pour une attaque de boss dont le visage doit réagir à un
   événement). `FighterAnimator` :
   ```ts
   private face: THREE.AnimationAction | null = null;
   playFace(name: string, fade = 0.08): void {           // face_pain, face_shout... (clips « visage seul » du GLB)
     const clip = this.clipsByName.get(name); if (!clip) return;
     const next = this.mixer.clipAction(clip); next.reset().setEffectiveWeight(1).fadeIn(fade).play();
     this.face?.fadeOut(fade); this.face = next;
   }
   ```
   Branchements : `hit` → `face_pain`, `fire` → `face_shout`, `match:end` → `face_smirk` / `face_dazed`, retour à `face_neutral`. Prouvé dans `engine-check2 --face-extra face_pain`
   (les deux clips jouent ensemble, pistes disjointes). Dans ce mode, cuire les clips du corps avec `face=False` (sinon les deux visages se moyennent).
4. **Attaques de boss** : `animator.play('boss_slam', { loop:false, fade:0.1, onFinished: () => resumeLocomotion(rig) })` depuis le gameplay du boss ; la boîte de coup se cale sur le
   repère `impact` du clip (frame ÷ 30). Aucun code moteur actuel ne les déclenche.
5. **Optionnel, plus robuste que le cuit** : un ressort calculé à l'exécution sur les os `sec_*` (≈ 60 lignes, après `applyProcedural`) suivrait aussi les couches procédurales
   et haut du corps (fouet, recul de tir) que le cuit ne voit pas. Le cuit couvre tout ce qui passe par la couche de base, ce qui suffit pour queue, oreilles, tissu sur les os
   des hanches et de la tête ; il ne réagit pas à un tir ou une parade (couche haut du corps) sur un tissu attaché à la poitrine.

## Pièges de l'exporteur (Blender 5.0.1) et contournements

- **Les shape keys d'un mesh skinné ne sont pas exportées en animation** (aucune erreur, aucune piste `weights` ; la morph target elle-même est exportée). Contournement :
  `export_boss` écrit les valeurs en JSON et `inject-morph.mjs` ajoute les pistes `weights` dans les clips du GLB.
- L'exporteur échantillonne translation, rotation et échelle de chaque os dans chaque clip (22 s d'export, 75 % de pistes constantes). `strip-static.mjs` retire les pistes qui
  restent à leur valeur de repos dans TOUS les clips (un os animé dans un seul clip garde sa piste partout, sinon il resterait figé après ce clip).
- `gltf-transform optimize --compress meshopt` (`tools/assets/optimise.mjs`, sans option en plus) **conserve** os extras, morph targets, pistes `weights` et extras (vérifié :
  72 joints, 9 cibles, 52 clips, `rig_full`/`bossScale`). Il crée un skin par mesh (34 ici) comme pour les persos KayKit.
- Le mixeur three n'écrit un os que si la valeur du clip change : un test qui fige le temps doit couper `animator.update` (qui remet les os du haut du corps au repos) ;
  c'est ce que fait `engine-check2`.
- Les os `*IK*`/`control-*` du Rig_Medium ne sont pas animés (le moteur ne les utilise pas).

## Limites

- **Poids de fichier** : `gary_rig.glb` 1,29 Mo (Gary V1 rigide : 0,52 Mo) dont ≈ 0,65 Mo d'animation du corps (24 clips, 72 joints) et ≈ 0,14 Mo de clips de visage.
  Réductions possibles : ne pas exporter `castLong raise cast throw block jump dodge` (clips du perso peu utilisés, 15 %), résampler à 15 i/s les pistes d'oreilles/cape.
- **Appels de dessin** : un mesh = 1 appel + 1 coque de contour. Gary rig : 34 meshes. Garder ≤ 20 meshes par boss (`lib.merge_by_bone_group` fusionne déjà par os et par groupe) ;
  une cape ou des cheveux en nappe = 1 mesh chacun. Chaque mesh skinné a son skin (mise à jour de 72 os par mesh et par image) : un `join` des pièces par matériau ferait gagner du CPU.
- Nombre d'os : 72 ici (41 + 31). Limite de texture d'os three : largement sous les 1024.
- Les clips du haut du corps du pack (`throwP`, `shoot1h`, `guardHit`...) ne sont pas cuits : la couche haut du corps du moteur ne lit que 14 os.
- Le sticker d'arme tenu par le boss (objet jaune sur les captures de gros plan) cache parfois le visage : c'est le moteur (objet attaché à la main), pas le modèle.
- Gary V1 est un corps rigide : ses oreilles/queue/cape/mâchoire de test ont été ajoutées par `rig_demo_gary.py`. Les poids des vrais boss viennent du kit de modélisation.

## Temps de production estimé par boss (hors modélisation et texture)

Estimation (pas une mesure sur 4 boss) : chaînes + visage + poids de test 20 min ; réglage des ressorts (freq/zeta) sur 2 clips 15 min ; 2 à 3 clips signature pose à pose
(chacun : 3 à 5 itérations avec `engine-check2`) 40 à 60 min chacun ; cuisson + export + optimisation 5 min (`build-rig-demo.mjs` : 1 min de cuisson, 22 s d'export) ;
vérification moteur et planches 10 min. **Total ≈ 2 h à 3 h 30 par boss**, la part variable étant les clips signature.
