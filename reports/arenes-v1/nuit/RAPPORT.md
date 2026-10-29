# Piscine #13 : passe d'éclairage de nuit, variantes A / B / C / D (rien de visuel n'est retenu)
Branche `proto/ar-nuit`. Lancer : `npm run dev`, puis `/?map=pool&fond=c4&nuit=D` (aussi A, B, C) ; avec le vrai héros (autre branche) ajouter `&hero=localkid`. Le paramètre `nuit` n'existe qu'en développement. Chiffres : `mesures.md`.

## D, itération 3 : défauts d'abord (captures ouvertes à 100 %)
1. **Le vrai héros perd ses couleurs dans D** : en jour il est orange-brun avec un sweat rouge ; en D le sweat tourne au bordeaux presque noir et les cheveux au brun foncé (planche `planche-nuit-D3-1600.png`, colonne de droite). Il se lit très bien contre l'aqua (3,4 à 4,3:1) mais ce n'est plus le « sweat rouge » de la fiche #12. Il manque une lumière de remplissage sur le héros seul ; non faite, à décider.
2. **Lampes visibles seulement dans les coins hauts** : à 30 m de la caméra, un poteau de 3,2 m dépasse déjà le haut du cadre ; les 6 lampes ne se voient pas toutes, la moitié des cônes naissent hors cadre.
3. **Cônes** : fins et pâles comme demandé, mais ils ressemblent encore à des pyramides allongées dans les coins ; bord net conservé ; ils n'atteignent plus le centre ni le dos du héros au cap 270.
4. **Contre le fond** : panorama presque entièrement caché par le décor proche, donc contraste héros / fond non mesurable.
5. **Appels de dessin** : D 153 à 160 (p95), référence 123 à 137 ; le budget de 60 appels n'est tenu par personne (liste de 5 gains dans `mesures.md`). Mesure sur serveur de développement.
6. **Doublure** : avec le Knight repeint le contraste deutan retombe à 3,2 (le réglage est fait pour le vrai héros). Voitures en blocs de loin, rétroviseurs invisibles à 832×384.

## Fait
(1) Projecteurs : poteaux de 3,2 m hors des axes de caméra, cône fin (0,085 rad), pâle, bord net, lampe en panneau lumineux, aucune lumière dynamique en plus (3). (2) Sol à **152,8/255** (ombrage des parois 0,45, ombres de contact 0,3, gain 0,8) ; héros/sol deutan **3,4** avec le vrai héros. (3) Perf alternée réf/D ×3, charge CPU relevée : **D 74 000 à 75 000 triangles p95 (budget 80 000 tenu)**, 6 verdicts PASSE. (4) Planche avec `The Local Kid` depuis un worktree jetable (rien de la branche héros dans `proto/ar-nuit`).
`npm run verifier` : exit 0 (`verifier-d3.log`). Images : `planche-nuit-D3-832.png`, `planche-nuit-D3-1600.png`.

**Décisions pour Adem** : 1) lumière de remplissage sur le héros pour garder son sweat rouge (recommandé) ; 2) viser 60 appels : quels gains de `mesures.md` ? 3) lampes de poteaux plus hautes mais cônes plus longs, ou on garde la lampe dans le cadre.
