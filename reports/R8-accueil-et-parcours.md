# R8 · Écran d'accueil et parcours (2026-10-25)

Décision débloquée : la structure de l'écran d'accueil (façon Clash Royale en paysage, voulu par Adem) et la forme de la carte des niveaux.

## Les jeux de référence
| Jeu | Orientation | Accueil | Taps jusqu'au combat | Parcours passé | Suite teasée |
|---|---|---|---|---|---|
| Clash Royale | portrait | onglet Battle : arène, trophées, 4 coffres, gros BATTLE en bas au centre | 1 | Trophy Road verticale, arènes passées visibles | aperçu de toutes les arènes, verrouillées par seuil : « tout montrer, rien donner » |
| Brawl Stars | **paysage** | perso en grand au centre, PLAY en bas à droite, Trophy Road en haut à gauche | 1 | 15 mondes à thème | mondes futurs listés mais verrouillés ; accueil critiqué comme trop chargé |
| Archero | portrait | héros au centre, PLAY | 1 | un simple numéro de chapitre | faible (contre-exemple) |
| Candy Crush, Royal Match | portrait | la carte elle-même, avatar sur le niveau courant | 2-3 | tout le chemin, étoiles par niveau | le niveau suivant toujours à portée, les épisodes futurs flous |
| Mob Control | portrait | Play + îles construites avec les gains | 1 | le décor de l'accueil est la progression | un bouton encore sous cadenas à l'île 61 |
| Shadow Fight 2 | **paysage** | carte d'acte, modes posés sur les lieux | 2-3 | 7 actes | **un démon-boss par acte**, présenté comme une affiche « wanted » |
| Clash of Clans (solo) | **paysage** | village, puis une carte de 90 villages | ~4 | 3 étoiles par niveau | seul le niveau suivant est cliquable |
| Punch Hero | portrait | hub, Arcade = une échelle de ~22-25 boxeurs nommés | ~3 | | le prochain adversaire a un nom et un visage |

Sources : support.clashroyale.com, blog supercell.com (avril 2019, oct. 2022, août 2026), gornicki.me (2017), tonyip.com, samurai-gamers.com, ziniounlimited.com, mobilematters.gg (2025), gamedeveloper.com (Archero 2019, « Rethinking Progression »), mattwarren.co (2014), emerald.com (2015), gamigion.com (2024-25), reversenerf.com (2023), teletype.in, wiki fandom Shadow Fight, support.supercell.com, mymgw.com (2012).

## 11 procédés pour donner envie de la suite
1. **La silhouette** : un challenger en noir (Smash).
2. **Le cadenas avec une condition lisible** : les Level Gates de Clash Royale.
3. **Le ruban défilable** : toutes les récompenses visibles mais pas encore récoltables (Trophy Road).
4. **Le voisin à portée** : le prochain nœud toujours visible et proche (Candy Crush).
5. **L'affiche du boss** : l'adversaire nommé et portraituré avant le combat (Shadow Fight 2, Punch Hero).
6. **La jauge presque pleine** : la progression vers la prochaine récompense toujours affichée (Brawl Pass).
7. **La présence sociale** : des visages d'amis sur la carte. Impossible pour Broskis, faute de serveur.
8. **Le décor promis** : le thème du monde suivant visible au bord de l'écran (Candy Crush).
9. **Le verrou mystérieux permanent** : le bouton de Mob Control.
10. **Le compte à rebours** : un mode qui arrive bientôt (non vérifié).
11. **L'emplacement vide** : une collection à trous.

## Paysage
Brawl Stars (passé du portrait au paysage pour le double joystick, GDC 2019), Clash of Clans et Shadow Fight 2/3 sont en paysage. Chez Supercell, la convention en paysage est le **défilement horizontal** (Brawler Collection, août 2026). Une Trophy Road transposée en paysage devient donc une route horizontale.

## Pièges
- **Trop d'icônes :** l'accueil de Brawl Stars est jugé écrasant. Apple, WWDC 2017 : le bouton d'action principal doit dominer l'écran.
- **Trop de monnaies.**
- **Une carte façon saga qui ne marche que si le jeu accepte d'être rejoué.**
- **Des pics de difficulté trop durs :** Royal Match les plafonne à environ 2,5 essais.
- **Plus d'un niveau de profondeur dans l'interface.**

## Premier lancement : le combat avant le menu
- Clash Royale lance 5 combats d'entraînement avant le moindre menu.
- Brawl Stars commence par un tutoriel obligatoire, puis un match contre des bots.
- Doctrine hypercasual : « le premier toucher est le premier coup ».

Pour Broskis : à l'ouverture, combat direct contre un bot facile, avec un tutoriel posé dans l'arène. L'accueil n'apparaît qu'après la première victoire.

## 3 structures d'accueil pour Broskis (% = probabilité qu'un autre LLM la propose)
1. **Route horizontale** façon Trophy Road en paysage : JOUER en géant sur la position actuelle, les boss en silhouette aux jalons, la suite sous cadenas (85 %).
2. **Carte de quartier sinueuse** façon Candy Crush ou Clash of Clans : l'avatar avance, et toucher un nœud ouvre le niveau (60 %).
3. **Le frigo en plan large** : chaque niveau gagné y pose un objet-trophée aimanté, et le niveau suivant est un sac de courses fermé dont dépasse un manche. JOUER est le bouton de la hotte (10 %).
