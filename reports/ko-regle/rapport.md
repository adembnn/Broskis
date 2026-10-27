# K.O. sans chute (fiche #32) : rapport pour Adem

Planches : `planche-regles.png` (7 règles) et `planche-top3.png` (A, C, D en 3 moments). Maquettes de principe : rien de visuel n'est retenu. Aucun test dans le moteur n'a été fait ; les durées ci-dessous sont des estimations tirées de `tuning.ts`, pas des mesures.

## Ce que le code fait aujourd'hui
- Un coup ajoute des % et éjecte à une vitesse qui grandit avec les %. Le K.O. = sortir de la zone d'explosion (`blastZoneHit`, `stocks.ts`). Le % n'a donc aucun autre rôle : sans bord, il perd son sens.
- Armes : recharge de 1,2 s (blaster) à 4 s (objet lancé), 8 s (bouclier). On ne peut donc pas enchaîner : un K.O. repose sur peu de coups, chacun compte.
- Un bot « Charger » qui sort seul de l'arène (fiche #14) n'est plus possible tel quel : il doit s'écraser dans le décor et rester étourdi.

## Les 7 règles
A. Barre de vie. B. % + K.O. par la force du coup (on garde tout le code). C. Jauge de sonnage : plein = étourdi, coup suivant = K.O. D. Compte de 3 (Nigel compte à terre). E. K.O. par choc contre mur, décor ou autre bot. F. Costume en pièces visibles. G. K.O. par enchaînement (à écarter : recharges trop longues).

## Ma recommandation : C, avec le compte de Nigel (D) pour le joueur
- Une seule jauge à lire par bot, sur trois bots, au pouce.
- La parade parfaite devient l'outil du jeu : elle remplit beaucoup la jauge du tireur renvoyé.
- Un boss = 3 sonnages = 3 phases (l'étourdissement est le « faux K.O. » du point médian).
- Les tirs perdus entre bots remplissent aussi leurs jauges.
- Heavy = grande jauge, le bouclier absorbe le remplissage (il faut le contourner). Charger = petite jauge.
- Joueur : 2 « relevés » (comme les 2 vies actuelles), annoncés par Nigel : « booked to lose, kicks out at two ».
- L'option la plus forte écartée : A (barre de vie), la plus lisible et la moins chère, mais la plus générique.

## Questions (réponds « 1. a / 2. a »)
1. Règle de K.O. : a. C sonnage + compte pour le joueur (reco, défaut) · b. A barre de vie · c. D compte de 3 sur barre de vie · d. B % conservés · e. autre.
2. Le recul : a. reste un vrai recul + courte étourdie, bonus si le bot tape un mur ou un autre bot, jamais K.O. seul (reco, défaut) · b. supprimé.
3. Tomber dans un piège du décor : a. petit dégât de sonnage + 1 s étourdi, pas de K.O. (reco, défaut) · b. rien · c. gros dégât.
4. Joueur : a. même règle que les bots avec 2 relevés (reco, défaut) · b. une vraie barre de vie pour le joueur seulement.
5. Ensuite : a. je prototype la règle choisie dans le moteur (jauge, étourdi, K.O.) et on la sent avant de figer (reco, défaut) · b. on fige sur planches.
