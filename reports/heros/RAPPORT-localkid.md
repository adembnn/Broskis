# The Local Kid, modèle 3D du héros (fiche #36) · branche `hero/local-kid`, non fusionnée

## Critique d'abord (défauts vus en ouvrant chaque image à 100 %)
- **Le sweat est brique, pas vermillon.** Affiché dans le moteur : `#9C3C24` (médiane de 35 mesures) contre la référence `#AF430B` : écart de couleur ΔE 7,7, luminance 0,104 contre 0,132. Je l'ai assombri exprès : à la référence, le contraste tombe sous 3:1 sur le sol olive de l'archipel. Albédo stocké `#862A05` (l'albédo, c'est la couleur de la texture avant éclairage).
- **Les mains** (gants sans doigts) ne se lisent comme des poings qu'à 100 % ; 10 facettes, contour un peu anguleux. **Le nez** est un bouton rond cerné d'encre (effet nez de clown). **La poche kangourou** fait coussin. **La capuche vue de dos** fait sac à dos rond. **Les épis** font un peu hérisson.
- **Le masque en gros plan** : texture livrée en 512 px, les traits d'encre s'adoucissent ; les trous d'yeux (polygones de 14 points) montrent la tranche blanche du papier, ça fait « lunettes ».
- **Peau (poids)** : arête la plus étirée sur 42 clips = ×2,52 (Knight : ×2,81), p99 ×2,17 (Knight : ×2,16). Mais mon seuil d'alerte ×1,6 flagge aussi le Knight sur 42/42 clips : il ne tranche pas. Sur 15 clips mon pire bord dépasse celui du Knight de plus de 15 % (épaule, coude). Visible : léger pincement au coude sur `cheer`.
- **Contraste** (4 modes de vision, 28 mesures en 7 poses, 2 cartes, 2 tailles) : minimum normal 3,37 · protanopie 4,07 · deutéranopie 3,04 · tritanopie 3,35. Archipel : 3,4 à 3,7 (deutéranopie 3,0 à 3,4) ; piscine : 4,2 à 4,7. Marge mince en deutéranopie sur l'archipel.
- **Perf** : à palier de qualité imposé (`?q=bas`, 2 runs chacun), le héros fait aussi bien ou mieux que le Knight (1 % bas 89/79 contre 82/17 i/s, appels de dessin 84/86 contre 94/91). **À surveiller** : en palier automatique (3 runs chacun), les 3 runs héros ont basculé en charge haute (~58 000 triangles, ombres) contre 1 run Knight sur 3 ; le coût du modèle seul ne l'explique pas (il est plus léger), mais l'échantillon est trop petit pour conclure : à rejouer.
- **Moteur touché** (3 retouches, défauts inchangés pour tous les autres) : le héros porte dans son nœud `Rig` les extras `teamGlow: 0` (coupe la lueur rouge d'équipe, qui faisait virer peau, jean et papier) et `inkScale: 1.8` (contour d'encre épais, `loader.ts`, `toon.ts`). Plus `core/devHero.ts` pour `?hero=localkid`.

## Livré
`public/assets/characters/local-kid.glb` (masque porté, 411 Ko) et `local-kid-up.glb` (masque relevé). 4 434 triangles, 4 meshes sur 1 matière, 41 os identiques au Knight dont `handslot.l/.r`, les 13 clips du Knight (durées identiques sauf `raise` : 2,067 s contre 2,1 s). Garçon seulement ; `VARIANTS['girl']` est le point d'entrée (tête, cheveux, silhouette) et refuse de tourner tant que rien n'est décidé. Sources : `assets-src/heros/local-kid/` (`node tools/heros/build-localkid.mjs`). Texture style B : audit `tex_cartoon_audit.py` (copie inchangée) **13 PASS / 0 FAIL** sur la source 1024 et sur la texture livrée 512. Mémoire vidéo 1,3 Mo contre 5,3 Mo pour le Knight ; 8 appels de dessin contre 12 ; 4 434 triangles de géométrie contre 4 148.

## Preuves (dans `reports/heros/`)
`planche-masque-AB.png` · `planche-inventaire.png` + `inventaire/` (10 vues 768×768) · `planche-poses.png` (8 poses × 2) · `planche-moteur-avant-apres.png` · `moteur/` (832×384 et 1600×900, archipel et piscine) · `moteur/contraste.txt` · `etirement-localkid.txt` / `etirement-knight.txt` · `audit-textures.txt` · `perf-telephone.txt` · `perf-modele.txt` · `verifier.txt` (`npm run verifier` : sortie 0, aucune erreur console).
Piscine : captures prises sur une copie jetable de `proto/ar-fond-jeu` + mon commit (la piscine n'est pas dans `main`).

## Questions pour Adem (réponse type « 1. a / 2. a / 3. a / 4. a »)
1. **Masque.** a) porté sur le visage (ma reco : c'est le concept #12, étoile rouge sur papier, lisible de face et dans les portraits) · b) relevé sur le front (on voit le visage, plus d'expression, mais l'étoile se perd) · c) porté en combat, relevé à la victoire (animation, plus tard). Défaut : a. Option écartée la plus forte si tu dis oui : b, parce qu'il donne un héros plus expressif. Note : la caméra du jeu voit surtout le héros de dos, donc le masque se voit peu en combat dans les deux cas.
2. **Sweat.** a) brique actuelle, contraste ≥ 3 partout (ma reco) · b) vermillon plein `#AF430B` affiché, contraste 2,5 à 3 sur l'archipel. Défaut : a.
3. **Fille.** même corps, tête et cheveux différents : a) deux têtes + coupe de sweat · b) un seul modèle avec cheveux interchangeables. À cadrer avec toi avant tout code.
4. **Moteur.** Garder les deux extras (`teamGlow`, `inkScale`) dans `loader.ts` ? a) oui (ma reco) · b) non, on règle les couleurs avec la lueur rouge. Défaut : a.

## Pas fait
Version fille, tenues (merch), animations propres au héros (victoire sans masque, etc.), LOD, textures KTX2, entrée au catalogue `persos.ts` (le héros passe pour l'instant par `?hero=localkid`), test avec le héros en joueur 2.
