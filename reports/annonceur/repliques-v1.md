# Répliques de Nigel · script v1 (proposition)

Rien n'est enregistré, rien n'est dépensé. Texte en anglais (voix de Nigel), explications en français. Source : `repliques-v1.json` (même contenu). Les durées sont **estimées** (mots ÷ 2,7 par seconde + 0,4 s), pas mesurées.

**Total : 133 fichiers · 7229 caractères · 1312 mots · environ 539 s de voix.**

Limites de ton (fiche #10) : pas de blague de corps, pas de gros mot, ni alcool ni tabac ; mots de catch : *booked*, *belt*, *heel*, *pop* (4 au plus, jamais « jobber »). « Kid » pour le joueur ; « BROSKY » seulement dans le tout premier combat et les affiches du chapitre 1. Chiffres inventés (14 spectateurs, 112 de capacité) tenus d'une ligne à l'autre.

## Annonce de combat · `fight_intro` (8)
- Déclencheur : Fin du décompte, avant le premier coup. 4 répliques par salle (gym / piscine).
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 7.5 s · règle : Tirée dans les 4 de la salle ; sac mélangé

| id | réplique | ~s |
|---|---|---|
| gym-1 | LADIES AND BROSKIS! Fire code says one hundred and twelve. We have FOURTEEN. LET US RUMBLE! | 6.3 |
| gym-2 | Welcome to Millbrook High, home of the Muskrats! The Muskrats are at a different gym. | 6 |
| gym-3 | Tonight, live, in front of a crowd I would describe as INTIMATE! | 4.8 |
| gym-4 | The floor is under renovation, the snack bar is ALMOST open! LET US RUMBLE! | 5.6 |
| pool-1 | Ladies and Broskis, tonight's show has been cancelled by the county. Which is why we're doing it HERE! | 7.1 |
| pool-2 | No ring! No referee! No permit! But we DO have a deep end, and it is VERY deep! | 7.1 |
| pool-3 | Welcome to the Municipal Pool! Closed for the season! If anyone asks, you were at the library! | 6.7 |
| pool-4 | The pool is empty, the crowd is whispering, and the van is parked around the BACK! Let's go! | 7.1 |

## Tout premier combat (tutoriel, un seul adversaire) · `fight_intro_first` (2)
- Déclencheur : Premier lancement seulement.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 7.5 s · règle : Une seule fois dans la vie de la sauvegarde

| id | réplique | ~s |
|---|---|---|
| first-1 | And in the red corner... a kid! Welcome to the show, BROSKY! Please try not to win. | 6.7 |
| first-2 | Remember the plan, kid: lose, nicely. We've printed the posters already. | 4.5 |

## Premier sang · `first_blood` (3)
- Déclencheur : Premier coup touché dans le combat, quel que soit le camp.
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : 1 fois par combat

| id | réplique | ~s |
|---|---|---|
| fb-1 | FIRST BLOOD! Figure of speech! Nobody is bleeding! | 3.4 |
| fb-2 | First contact! That was NOT in the script, kid! | 3.7 |
| fb-3 | The booked loser lands the first shot! | 3 |

## Bot K.O. · `bot_ko` (5)
- Déclencheur : La barre de vie d'un bot tombe à 0.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 4.2 s · règle : Sac mélangé ; remplacé par gang_cleared si c'est le dernier bot

| id | réplique | ~s |
|---|---|---|
| ko-1 | He's DOWN! Somebody check on him! Not me. I'm announcing. | 4.1 |
| ko-2 | One, two, three! DING! I don't have a bell! | 3.7 |
| ko-3 | And THAT is why we warm up, folks! | 3.4 |
| ko-4 | Out cold! Please stay put, sir! The van's late! | 3.7 |
| ko-5 | Down he goes! Sir, you're still getting paid! | 3.4 |

## Bande entière battue · `gang_cleared` (3)
- Déclencheur : Dernier bot de la bande K.O.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 4.2 s · règle : Remplace bot_ko pour ce K.O.

| id | réplique | ~s |
|---|---|---|
| gc-1 | ALL THREE DOWN! I only booked three! Phew! | 3.4 |
| gc-2 | Gang's out! Kid, that's a POP! A real one! | 3.7 |
| gc-3 | Nobody left standing except the kid! And me! Mostly me! | 4.1 |

## Arme qui tombe · `weapon_drop` (4)
- Déclencheur : Un bot K.O. lâche son arme (événement à créer).
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : Jouée seulement si la file est vide juste après bot_ko, sinon sacrifiée

| id | réplique | ~s |
|---|---|---|
| wd-1 | That weapon is a FREE AGENT! | 2.6 |
| wd-2 | Loose object on the floor! Finders keepers, per the county! | 4.1 |
| wd-3 | Property of the venue, now property of WHOEVER IS FASTEST! | 4.1 |
| wd-4 | Somebody grab that before the janitor does! | 3 |

## Sonnage · `daze` (4)
- Déclencheur : Événement `daze` (#32) : parade parfaite, coup chargé à fond, coup sur un bot qui attaque. Sur un bot seulement.
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : Délai global ; une chance sur deux de parler si un autre sonnage a eu lieu il y a moins de 10 s

| id | réplique | ~s |
|---|---|---|
| dz-1 | He's seeing STARS, folks! I had those printed special! | 3.7 |
| dz-2 | Wobbling! The room is spinning, and honestly, so is mine! | 4.1 |
| dz-3 | He's DAZED! Hit him while he's thinking! | 3 |
| dz-4 | Look at him go! Like a dropped tray! | 3.4 |

## Parade parfaite · `parry_perfect` (5)
- Déclencheur : `parry:result` grade perfect, joueur.
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : Délai global réduit à 2,5 s ; jamais deux fois d'affilée la même

| id | réplique | ~s |
|---|---|---|
| pp-1 | RETURN TO SENDER! No stamp! NO STAMP! | 3 |
| pp-2 | He sent it back! That's what we call a POP! | 4.1 |
| pp-3 | REFUND! The customer wants a refund! | 2.6 |
| pp-4 | Caught it, kid! Like you've done this before! Say no. | 4.1 |
| pp-5 | Handled with care! Fragile! Return to sender! | 3 |

## Un bot touche un autre bot · `friendly_fire` (4)
- Déclencheur : Tir ou coup d'un bot qui blesse un bot (événement à créer).
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : Délai global ; 1 fois par 15 s au plus

| id | réplique | ~s |
|---|---|---|
| ff-1 | FRIENDLY FIRE! These two CARPOOL, folks! | 2.6 |
| ff-2 | He hit his own buddy! Awkward ride home! | 3.4 |
| ff-3 | Team spirit! Everybody's a target! | 2.3 |
| ff-4 | Is that allowed? It is now! I just decided! | 3.7 |

## Élément du décor qui frappe quelqu'un · `trap` (4)
- Déclencheur : Événement piège (planche qui cède, panier, souffleuse…) qui touche un combattant (#13, #32).
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : Délai global ; 1 fois par 12 s

| id | réplique | ~s |
|---|---|---|
| tr-1 | That's coming out of the DEPOSIT! | 2.6 |
| tr-2 | Careful! Tonight the floor is a suggestion! | 3 |
| tr-3 | The venue strikes back! I did warn them, politely! | 3.7 |
| tr-4 | Whoever rigged that is fired! Oh wait. It was me. | 4.1 |

## Joueur en difficulté · `low_hp` (3)
- Déclencheur : Barre de vie du joueur sous 25 %.
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : 1 fois par vie

| id | réplique | ~s |
|---|---|---|
| hp-1 | Get UP, kid! The van leaves at ELEVEN! | 3.4 |
| hp-2 | You're looking a little flat, kid! Do the winning thing! | 4.1 |
| hp-3 | Hang in there, kid! The van has snacks! | 3.4 |

## Joueur mis à terre, première fois (Nigel compte) · `kickout` (3)
- Déclencheur : 1ᵉʳ des 2 « kick-outs » du joueur (#32).
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 5 s · règle : Sac mélangé

| id | réplique | ~s |
|---|---|---|
| kick-1 | That's ONE, kid! Nigel counts to two! Nigel is nice that way! | 4.8 |
| kick-2 | Down! One! ...two! That's all the numbers I know! GET UP! | 4.5 |
| kick-3 | Kid's down! I'd count, but I lost my glasses. GET UP! | 4.5 |

## Défaite · `defeat` (5)
- Déclencheur : 2ᵉ kick-out du joueur : écran de défaite.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 5 s · règle : Sac mélangé ; jingle (#21) d'abord, la voix 1 s plus tard

| id | réplique | ~s |
|---|---|---|
| de-1 | Down for the count, exactly as written! ...Why do I feel bad? | 4.8 |
| de-2 | That's what the ten dollars are for, kid! | 3.4 |
| de-3 | And the crowd goes... quiet! All fourteen of them! Very quiet! | 4.5 |
| de-4 | Lost! Oh, that's wonderful news! For the schedule! | 3.4 |
| de-5 | Nobody's watching, kid. Okay, fourteen are. Try again! | 3.4 |

## Relance · `retry` (4)
- Déclencheur : Appui sur RETRY après une défaite.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 4 s · règle : Sac mélangé

| id | réplique | ~s |
|---|---|---|
| re-1 | Run it back, kid! Same venue, same fourteen people! | 3.7 |
| re-2 | Take two! I've already printed the poster! | 3 |
| re-3 | Again! The van can wait! It's out of gas! | 3.7 |
| re-4 | Back in there, kid! Two people demand it! | 3.4 |

## Victoire de combat · `victory` (5)
- Déclencheur : Dernier ennemi K.O. : écran de victoire.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 5 s · règle : Sac mélangé ; jingle (#21) d'abord, la voix 1 s plus tard

| id | réplique | ~s |
|---|---|---|
| vi-1 | A WIN! Kid, you were booked to lose! Reprints are EXPENSIVE! | 4.5 |
| vi-2 | The crowd is on its feet! Both of them! Thank you! | 4.5 |
| vi-3 | GOODNIGHT, everybody! Stack your own chairs! | 2.6 |
| vi-4 | That's a W! Somebody get this kid a sandwich! | 3.7 |
| vi-5 | Winner! I'll have to write your name on the poster again! BIGGER! | 4.8 |

## Fin de chapitre (boss battu) · `chapter_end` (4)
- Déclencheur : K.O. du boss, écran de fin de chapitre. 2 par chapitre.
- Type : structurel (passe toujours, coupe une réplique réactive) · durée max 5.6 s · règle : Une des 2 du chapitre

| id | réplique | ~s |
|---|---|---|
| ce1-1 | Load the van, kid! Next town, next poster, same fourteen people! | 4.5 |
| ce1-2 | The gym is yours, kid! For one more minute! Then we load the van! | 5.6 |
| ce2-1 | The pool is closed. Again! We were never here! | 3.7 |
| ce2-2 | Kid! Your name is spelled RIGHT on the next poster! I checked twice! | 5.2 |

## Joueur qui ne fait rien · `idle` (3)
- Déclencheur : Aucune entrée pendant 8 s en plein combat.
- Type : réactif (soumis au délai global, jeté s'il attend plus de 1,2 s) · durée max 4.2 s · règle : 1 fois par 20 s, jamais pendant une charge

| id | réplique | ~s |
|---|---|---|
| id-1 | Kid? Hello? The crowd is checking their phones! | 3.4 |
| id-2 | Somebody wake the kid up! Gently! | 2.6 |
| id-3 | Fourteen people came to watch! Okay, three came to watch! | 4.1 |

## Ramassage d'une arme : le faux savoir · `pickup` (40)
- Déclencheur : le joueur ramasse un objet (événement à créer).
- Règle : **a** = le faux savoir complet, la 1ʳᵉ fois que CET objet est ramassé dans la session ; **b** = rappel court, les fois suivantes, une fois sur deux ; sinon silence. Réactif, durée max 5,5 s (a) et 4 s (b).
- *(à confirmer)* = nom de travail de la fiche #15, l'objet réel n'est pas arrêté ; *(boss)* = dépend du choix du boss (#16).

| objet | a (1ʳᵉ fois) | b (rappel) |
|---|---|---|
| Rubber duck (Quack Attack) | The RUBBER DUCK! Invented in 1912 so bathtubs wouldn't feel lonely! | Another duck! Ducks don't have feelings. Ask the duck. |
| Frying pan (Pan of Steel) | A FRYING PAN! Originally a hat for nervous chefs! Don't look it up! | The pan again! Still a hat, technically! |
| Baguette (Crust Buster) | A BAGUETTE! Invented so soldiers could carry lunch AND reach far things! | Bread! Again! This is a lot of bread! |
| Smartphone (Doom Scroller) | A PHONE! Scroll too long and it explodes! Doctors confirm! | Phone's out! Turn it OFF after, folks! |
| Banana (Boomernana) | The BANANA. A boomerang that gave up. | Banana! Rich in potassium and bad decisions! |
| Office chair (Spin Blocker) | A DESK CHAIR! Invented for people who wanted to leave slowly! | The chair! Five wheels, zero plans! |
| Stapler (Crimson Clincher) | THE STAPLER! Invented in 1841 to keep sandwiches from ESCAPING! | The stapler again! Another sandwich saved! |
| Garden gnome (Gnome Wrecker) | A GARDEN GNOME! Scares off burglars and, according to my uncle, taxes! | The gnome! He's watching, and he has OPINIONS! |
| Ref whistle (Ref Whistle) *(à confirmer)* | A WHISTLE! Blow it and everybody stops! I tried it. | The whistle! Nobody stopped last time either! |
| Lunch tray (Lunch Tray) *(à confirmer)* | A LUNCH TRAY! Holds four meals and one grudge! | Lunch tray! Please return to the cafeteria after use! |
| Ball (Air Ball) *(à confirmer)* | A BASKETBALL! Invented by a man who ran out of buckets! | The ball! Slightly flat, like the Muskrats' season! |
| Participation trophy *(à confirmer)* | The PARTICIPATION TROPHY! Everyone gets one! I only brought three! | A trophy! You get a trophy! I have one! |
| Foam (Foam Party) *(à confirmer)* | FOAM! Safe on all surfaces! Probably! I have not read the label! | More foam! Please do not eat the foam! |
| Bingo ball (Lucky Number) *(à confirmer)* | A BINGO BALL! Lucky number seven! It's a nine, it's upside down! | Bingo! Nobody said bingo, but it's happening! |
| Receipt (Paid in Full) *(à confirmer)* | A RECEIPT! Paid in full! A rare sight in this building! | Another receipt! The paperwork never ends! |
| Ladle (Soup's On) *(à confirmer)* | THE LADLE! Official tool of the soup people! Very loud! | Soup's on! Soup is not on! Different soup! |
| Disco ball (Saturday Night) *(à confirmer)* | A DISCO BALL! Invented in 1977, still shiny, still not allowed! | Disco ball! Every night is Saturday night, folks! |
| Folding table (Folding Table) *(à confirmer)* | A FOLDING TABLE! Seats eight, folds into one! Doesn't help the eight! | The table! It folds, it blocks, it doesn't judge! |
| Hubcap (Hubcap Halo, boss) *(boss)* | A HUBCAP! Wheels wear them to look FORMAL! | The halo! A hat for wheels! I said it! |
| Gravy boat (The Gravy Boat, boss) *(boss)* | The GRAVY BOAT! Smallest ship in the Navy. Crew of NONE! | The boat! It sinks everything it touches, mostly floors! |

## Boss · `boss_*` (24, **provisoire**)
Écrit pour les 2 boss que recommande la fiche #16 (Gary the Muskrat, Deputy Dale Purdy), pour montrer le registre. Si Adem garde Big Bill et Captain Keelhaul (lore A), ces 24 lignes sont réécrites ; les 8 du lore A resservent. Type : structurel. Durée max 6 s (entrée : 8 s).

### Gary the Muskrat (ch. 1, provisoire)
| id | réplique | ~s |
|---|---|---|
| poster-1 (affiche) | ONE NIGHT ONLY! The MUSKRAT! He's the mascot! He's furious! He wants his wages! | 5.6 |
| poster-2 (affiche) | Kid, I need you to know the Muskrat has not been told you're winning. | 5.6 |
| in-1 (entrée, lumières éteintes) | Kill the lights! ...Gary? GARY, THE LIGHTS! ...Oh no. That's Gary. THAT'S the Muskrat! Hit the lights ANYWAY! | 7.1 |
| in-2 (entrée, lumières éteintes) | Ladies and Broskis, the Millbrook Muskrat! Seven feet tall, furious, and he has the keys to the SCOREBOARD! | 7.1 |
| in-3 (entrée, lumières éteintes) | He hasn't been paid since March! Please welcome, THE MUSKRAAAT! | 4.1 |
| p2-1 (phase 2 (fausse victoire)) | THE HEAD CAME OFF! That's GARY! Hi, Gary! | 3.4 |
| p2-2 (phase 2 (fausse victoire)) | Is that allowed? That's allowed! I'm making it allowed! | 3.7 |
| p3-1 (phase 3) | The lights are OUT! That's not part of the show! Yes it is! It is now! | 6.3 |
| p3-2 (phase 3) | Spotlight! It's following YOU, kid! Smile! | 2.6 |
| ko-1 (boss K.O.) | GARY'S DOWN! Gary, you were great! Gary, you're fired! Gary, you're rehired! | 4.8 |
| ko-2 (boss K.O.) | The Muskrat has left the building! Somebody call his mother! | 4.1 |
| ko-3 (boss K.O.) | Down goes the mascot! The Muskrats will never recover! | 3.7 |

### Deputy Dale Purdy (ch. 2, provisoire)
| id | réplique | ~s |
|---|---|---|
| poster-1 (affiche) | TONIGHT'S SPECIAL GUEST! The County Deputy! Uninvited! Armed with PAPERWORK! | 4.1 |
| poster-2 (affiche) | Kid, the show is cancelled. The Deputy has not been told we're doing it anyway. | 6 |
| in-1 (entrée, lumières éteintes) | Red and blue lights, folks! That's not the show! That's DEPUTY DALE PURDY! | 5.2 |
| in-2 (entrée, lumières éteintes) | This event is NOT happening! ...Please welcome our special guest, THE LAW! | 4.8 |
| in-3 (entrée, lumières éteintes) | He's got a radar gun and a clipboard! Everyone look relaxed! | 4.5 |
| p2-1 (phase 2 (fausse victoire)) | Handcuffs! That's two violations and a bad idea! | 3.4 |
| p2-2 (phase 2 (fausse victoire)) | Jump, kid! Those cuffs are only rated for ONE of you! | 4.5 |
| p3-1 (phase 3) | He's clocking you, kid! Forty in a twenty! | 3.4 |
| p3-2 (phase 3) | Radar! Slow down! Go slow! Slower! | 2.6 |
| ko-1 (boss K.O.) | DEPUTY DALE IS DOWN! This is NOT on the record! | 4.1 |
| ko-2 (boss K.O.) | He's out! Quick, everybody act natural! | 2.6 |
| ko-3 (boss K.O.) | Down goes the law! I'm told that's illegal! Don't tell my lawyer! | 4.8 |

