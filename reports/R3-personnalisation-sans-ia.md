# R3 · Remplacer le cœur IA de BROSKIS (cartographie, recherche du 2026-10-25)

**Décision débloquée** : matière du brainstorm sur l'alternative à l'IA. Rien n'est choisi ici.

## 0. Ce que l'existant permet déjà
- La physique des armes est déjà paramétrée (chaise 32 % de dégâts et 7,2 s de recharge, canette 12 % et 3,6 s : `plan/NOUVELLES.md:74`). `src/scene/weapons/` gère l'objet en main, en vol et à l'impact : tout objet d'un catalogue en hérite.
- Le bot `RealtimeBot` (4 niveaux, `src/gameplay/ai/bot.ts`) est solide.
- 252 répliques d'animateur pré-enregistrées (`src/audio/barks.ts`) : un animateur écrit à l'avance reste possible.
- À jeter : tout `api/`. Plus besoin de serveur, atout pour le Play Store (pas de compte, pas de modération).

## 1. « Mon arme est unique » sans IA : ce qui marche

| Mécanique | Exemple | Pourquoi ça marche |
|---|---|---|
| Dessiner sa machine | Draw Joust! (Voodoo) : 144 M d'installations, encore +410 k/mois en 2026 (appbrain, playstoreradar) | Le geste du joueur crée l'unicité, coût nul |
| Collection + fusion | Merge Anything (SayGames, 10 M+) : objets du quotidien fusionnés en combattants | Boucle de découverte infinie avec un catalogue fini |
| Sac à dos, placement | Bag Fight (Voodoo), Backpack Battles (100 k ventes en 2 j), Backpack Brawl (3,7 M) | L'emplacement des objets crée les combinaisons |
| Objets du quotidien en combattants | Socket Fighters (frigo, grille-pain, aspirateur) | Le comique du décalage quotidien/arène, la promesse de Broskis |
| Photo vers texture sans IA | Scan2Skin 3D, créateurs de skins Minecraft : photo collée sur l'appareil, hors ligne | Caméra vers texture locale, prouvé |
| On construit, on regarde | Buster Hamster, Backpack Brawl | Le joueur crée, la physique fait le spectacle |

## 2. Hybridcasual 2025-2026 chez Voodoo
- Seuils : J1 ≥ 45 %, J7 ≥ 15 % sur le cœur de jeu seul (gameworldobserver.com 07/2023, wnhub.io).
- « Build for year two » : la question devient « à quoi ressemble le niveau 500 ? » ; pas de pubs plein écran au début ; rentabilité visée 150 % à J120 (deconstructoroffun.com, 06/2025).
- Ce qui retient : collections, multiplicateurs, déblocages, séries de victoires, classements (AppMagic LiveOps 2025, Sensor Tower Playbook 2025).
- Pour Broskis : le combat de 40 s est le cœur ; il lui faut une progression autour (armes à débloquer ou fusionner) pour exister aux yeux de Voodoo.

## 3. Garder « les objets réels deviennent des armes » sans IA
- Catalogue fait main de 30 à 60 objets (chaise, canette, poêle, parapluie, guitare) ; la physique existante donne la variété.
- La forme décide la physique (déjà vrai : gros = lent et fort, petit = rapide et faible).
- La photo sans IA : couleur dominante et silhouette en local, pour choisir et teinter l'objet le plus proche du catalogue.
- Le dessin : le contour tracé au doigt devient l'arme (preuve : Draw Joust).

## 4. Pistes (10 premières secondes · coût · risque · probabilité qu'un autre LLM la propose)
1. **Collection + fusion façon cuisine** (~60 %) : 3 emplacements, bibliothèque, chaise + chaise = chaise dorée. Coût et risque faibles. Évident.
2. **Tirage d'objets du quotidien** (~55 %) : « You won: LEGENDARY TOILET PLUNGER ». Coût faible, risque : générique.
3. **Photo vers l'objet le plus proche du catalogue, repeint aux couleurs de la photo** (~15 %) : on garde le geste « snap », tout en local, nom par combinaison (« Adem's Chair »). Risque : la reconnaissance rate (mais l'erreur est drôle).
4. **Dessine ton arme au doigt** (~10 %) : contour tracé, extrudé en 3D, physique selon la forme (long = lance, large = bouclier). Très différenciant, coût moyen, qualité des dessins variable.
5. **Sac de 3 emplacements, le placement fait le style** (~15 %) : l'ordre et le voisinage des 3 objets changent les combinaisons. Peu vu dans le combat.
6. **L'arène fournit les armes** (~8 %) : on ramasse ce que le décor donne (cuisine : poêles ; bureau : claviers). Simplifie tout, mais moins de rétention.
7. **Arme fétiche liée au combattant** (~12 %) : elle évolue avec lui (niveaux, usure).
8. **Photo collée en texture sur un objet générique** (~10 %) : plus faible que 3, trivial à coder.
9. **Animateur écrit à l'avance qui « connaît » tes armes** (~10 %) : réutilise les 252 répliques, variantes par catégorie d'objet.
10. **Objets qui s'usent et gardent leurs cicatrices d'un match à l'autre** (~5 %) : attachement par l'histoire, risque de frustration.

Sous 20 % : 3, 4, 5, 6, 9, 10. Combinaison forte signalée : 3 + 5.

## 5. Questions pour Adem
1. La promesse du store reste-t-elle « photographie tes objets » ? Si oui, la piste 3 s'impose presque ; sinon un catalogue pur suffit.
2. Combien d'objets 3D peut-on produire ou acheter (30 ? 60 ?) ?
3. Le test Voodoo juge-t-il aussi la progression (rétention) ou seulement le cœur de jeu ?
4. Monétisation prévue (pub récompensée, achats cosmétiques) ?
5. Si la photo reste ouverte à n'importe quelle image, faut-il un filtre local de contenu choquant ?

Non vérifié : `physics.ts`, `tokens.ts` et `demo/SCRIPT.md` pas lus en détail ; chiffres des stores = estimations tierces.
