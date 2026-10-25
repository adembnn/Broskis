# Brainstorm combat d'arène · liste unique (2026-10-25)

Décision débloquée : quelles features construire autour des trois structures retenues par Adem (tournoi par ligues, vagues, armes qui tombent), sans sortir du combat d'arène.
Source : 5 angles indépendants (contraintes, inversion, avantage injuste, rétention, transfert), 82 idées, fusionnées ici en 46 idées distinctes. % = probabilité estimée qu'un autre LLM propose l'idée (moyenne des angles quand elle revient). Coût : F faible, M moyen, E élevé.

## Faits du code qui pèsent sur le choix (vérifiés par les 5 angles)
- Le moteur est écrit pour exactement 2 combattants (`PlayerId = 0 | 1`, `players` tuple, `otherPlayer()`, projectiles qui visent l'unique adversaire, ~136 références). Plusieurs adversaires **en même temps** = refonte élevée. Contournement bon marché : changer le combattant dans le même emplacement (relais, intrus scripté hors `players`).
- La caisse (`src/gameplay/crate.ts`) fait déjà ombre, chute, ramassage au contact et remplacement d'arme : les armes qui tombent la réutilisent (`stock:lost` porte `exitPos`).
- La parade renvoie un vrai projectile, re-parable, ×1,15 qui se compose (`projectiles.ts:140-169`), `parry:result` porte `deltaMs`.
- Le bot n'agit que par entrées (`gameHooks.input`), 4 niveaux, 4 postures, **aucun bonus de stats** : un boss doit être différent, pas plus fort.
- L'animateur hors ligne existe : `barks.ts`, répliques par événement, `setVoiceOverride`, « Knocked out by… a {object}! ».
- `StartMatchOptions` (armes, vies, difficulté, map, graine) et `tuning.ts` rendent beaucoup de variantes gratuites.

## Ligues
| # | Idée | Ce que vit le joueur | % | Coût |
|---|---|---|---|---|
| L1 | Enchaînement sans menu | Le challenger suivant saute dans l'arène pendant ton cri de victoire, 3-2-1-GO repart | 20 | F-M |
| L2 | % qui te suit (winner stays) | Ton % de dégâts se garde d'un combat à l'autre, soin partiel ; « je banque ou je continue » | 20 | F |
| L3 | Ceinture à défendre | Tu es champion, chaque combat est une défense de titre, la ceinture posée au bord du ring | 55 | F |
| L4 | Couronne de série | Après 2 victoires une couronne flotte sur ta tête, elle se brise au sol si tu perds | 15 | F |
| L5 | Tale of the tape | Carte poids/record face à face et promo de 5 s du challenger avant le combat | 40 | F |
| L6 | Ligues par matière | Ligue du Verre (tout éclate), des Poids Lourds, du Caoutchouc (tout rebondit) | 10 | F |
| L7 | Plat du jour | Les deux combattants portent la même arme unique, la ligue fait défiler les objets | 30 | F |
| L8 | Ligue un-coup | Pas de %, chaque coup propre éjecte : pur placement et parade | 15 | F |
| L9 | Pieds au sol | Ligue sans saut : le bord est une sentence, toute la défense passe par la parade | 18 | F |
| L10 | Manche de 15 s | Chrono géant, à zéro le plus haut % perd | 40 | F |
| L11 | Rival qui revient | Le bot écrasé revient plus loin, bandage au front, un cran plus fort, « toi, encore toi » | 15 | M |
| L12 | Aux points | Si le chrono expire, trois cartons de juges notent parades, rebonds, sauvetages | 12 | F |
| L13 | Trois étoiles par combat | Finir sur un coup qui éjecte, toucher après rebond, sauver un bord : les étoiles ouvrent la ligue suivante | 25 | M |
| L14 | Reprends ta run | La ligue en cours survit à la fermeture de l'appli, l'animateur dit « welcome back » | 25 | F |
| L15 | Tournoi du jour | Graine = date : même échelle de bots et mêmes armes pour tous, ton record de temps en local | 30 | F-M |
| L16 | Piste du jour | Condition quotidienne : parquet gras, sol rebondissant, vent de travers | 12 | F-M |
| L17 | L'offre de l'animateur | « Prends cette arme et saute le prochain combat, ou refuse et je double l'enjeu » | 18 | F |

## Vagues
| # | Idée | Ce que vit le joueur | % | Coût |
|---|---|---|---|---|
| V1 | Relais d'adversaires | À chaque vie perdue, un coéquipier différent (autre perso, armes, voix) saute à sa place | 12 | M |
| V2 | L'arène garde ses cicatrices | Les dalles tombées ne reviennent pas : la 5e vague se joue sur un îlot | 8 | M |
| V3 | Arène qui rétrécit par vague | Dangers plus tôt et couronne extérieure qui tombe plus vite à chaque vague | 20 | F |
| V4 | Pop-corn 50 | Des dizaines de bots fragiles (1 coup = éjecté) sautent par grappes | 35 | E |
| V5 | Carte de la vague | L'animateur annonce une règle : pas de blocage, gravité légère, armes géantes | 20 | M |
| V6 | Anneaux multiplicateurs | Un projectile qui traverse un anneau ×2 se dédouble | 12 | M |
| V7 | Bonus à ramasser en courant | Vague finie : trois objets lumineux dans l'arène, tu choisis en courant dessus | 12 | M |
| V8 | Bank ou Risk | Deux portails : BANK enregistre, RISK continue avec drops doublés | 10 | M |
| V9 | Météo de batterie | Les objets pleuvent en continu, ombre puis crash : le sol devient l'arsenal | 20 | F-M |
| V10 | Météorite à ramasser | L'objet géant de mort subite se ramasse : un coup unique pour qui ose son ombre | 12 | M |
| V11 | L'intrus | Musique, un troisième combattant traverse l'arène, lance un objet sur le meneur, repart sous les huées | 14 | M |

## Armes qui tombent
| # | Idée | Ce que vit le joueur | % | Coût |
|---|---|---|---|---|
| A1 | Parer = voler | Une parade parfaite sur un objet lancé l'attrape : il entre dans ton slot | 8 | F-M |
| A2 | Un seul objet pour deux | Une chaise au centre ; seul son porteur blesse, l'autre ne peut que parer pour la lui arracher | 8 | F-M |
| A3 | Mains nues | Personne ne démarre armé, le premier K.O. lâche le seul objet | 25 | F-M |
| A4 | Drop qui s'évapore | L'arme lâchée reste 8 s au sol avec un anneau qui rétrécit | 15 | F |
| A5 | Butin nommé au bord | L'animateur hurle « il lâche… LA POÊLE ! », elle tombe là où le bot est sorti, au ras du vide | 10 | F |
| A6 | Attrape en vol | L'arme lâchée rebondit vraiment ; attrapée avant le sol, elle tire sans recharge | 7 | M |
| A7 | Les bots ramassent aussi | La course au drop devient un duel | 18 | F-M |
| A8 | Drop doré | Un drop sur huit arrive doré, stats gonflées, l'animateur le hurle | 25 | F |
| A9 | Objet rancunier | Renvoyée sur son ancien propriétaire, l'arme fait +50 % | 7 | F |
| A10 | Vaisselle précieuse | Les armes s'usent et cassent, il faut piller chaque K.O. | 10 | F-M |
| A11 | Le ventre lourd | Les armes s'empilent mais leur masse ralentit | 7 | M |
| A12 | Caisse du perdant | Quand tu es mené, la caisse tombe près de toi | 10 | F |
| A13 | Objet fétiche du jour | L'arme de ton premier K.O. du jour retombe plus souvent | 12 | F |

## Boss
| # | Idée | Ce que vit le joueur | % | Coût |
|---|---|---|---|---|
| B1 | Le fantôme | Le boss rejoue tes propres entrées enregistrées lors de ton dernier combat gagné | 6 | M |
| B2 | Le rallye | Le boss pare tout ; seule faille, son propre tir renvoyé en chaîne jusqu'à ce que l'un craque | 12 | M |
| B3 | Boss à phases | 3 vies, une posture et une arme par phase, narrées par l'animateur | 20 | M |
| B4 | Boss tag-team | À mi-vie il tape dans la main de son partenaire qui entre avec d'autres armes | 18 | M |
| B5 | Le boss casse son ring | À chaque vie perdue, il frappe le sol et fait tomber un anneau de dalles | 8 | M |
| B6 | Le Commissaire | Il se bat peu : c'est l'arène qui attaque, deux fois plus vite | 8 | F-M |
| B7 | Le glisseur | Il ne lance que des liquides, l'arène devient patinoire | 9 | F |
| B8 | Arène cabine | Le boss se joue sur une arène de 3 m | 15 | M |
| B9 | Rançon du boss | S'il te bat, il garde ton arme et revient avec à la session suivante | 10 | M |
| B10 | Il t'a regardé jouer | Il arrive avec un bouclier orienté contre ton arme préférée et la nomme | 9 | F-M |

## Combat et animateur (transverses)
| # | Idée | Ce que vit le joueur | % | Coût |
|---|---|---|---|---|
| C1 | Premier combat calibré | Bot maladroit de façon visible (trébuche, lâche son arme), 1 vie, première éjection vers 40 s | 20 | F |
| C2 | Chrono de parade crié | L'animateur crie ton timing : « pile poil ! », « de justesse ! » | 20 | F |
| C3 | Le silence mérité | L'animateur ne parle que sur exploit, sa voix devient une récompense | 8 | F |
| C4 | Carambole | Un coup après rebond affiche CARAMBOLE et frappe ×1,5 | 20 | F-M |
| C5 | Jonglerie | Toucher un adversaire en vol ajoute +20 % et un jingle qui monte | 30 | F |
| C6 | La valise | Une mallette suspendue, qui la décroche encaisse un BRO SMASH quand il veut | 9 | M-F |
| C7 | Lumberjack | Des sbires au bord te renvoient d'une claque vers le plateau, une fois par combat | 8 | M |
| C8 | Le public t'aide | Jauge de foule nourrie par le beau jeu ; pleine, la foule jette une arme ou un soin pour toi | 15 | M |
| C9 | Deuxième souffle | Sur ta dernière vie, la fenêtre de parade s'élargit d'un cran | 8 | F |
| C10 | Le cochonnet | En mort subite, une boule tombe au centre : le plus proche au sifflet gagne | 5 | F |
| C11 | Zone soldée | Une bande s'illumine 8 s : tout coup reçu dedans éjecte deux fois plus loin | 8 | F |
| C12 | Le bot abandonne | Dominé, le bot regarde le bord et saute tout seul, l'animateur l'annonce | 8 | F |
| C13 | K.O. vu par le perdant | Une seconde de ralenti dans les yeux de l'autre | 12 | F |
| C14 | Ennui de l'animateur | Tu campes 8 s derrière ton bouclier : l'animateur s'ennuie à voix haute, ta jauge gèle | 9 | F-M |
