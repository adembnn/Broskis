# Ce que les HUD mobiles de référence font, et que le HUD A3 ne fait pas

Décision débloquée : le dessin des boutons et des armes du HUD A3, choisi par Adem le 2026-10-25.
Sources regardées une par une : `img/` (25 captures, Brawl Stars, Squad Busters, Pokémon UNITE,
Stumble Guys, Shadow Fight 4, Genshin, Clash Royale, CoD Mobile, Fortnite, Wild Rift, Archero).

## Les 7 constats

1. **Aucun bouton n'a de nom écrit dessous.** Ni Brawl Stars, ni Squad Busters, ni Stumble Guys, ni
   Shadow Fight 4. Le dessin suffit. A3 écrit FIRE, JUMP, BLOCK, BRO en petit : à retirer.
2. **Les boutons au repos sont presque invisibles.** Joystick de Brawl Stars, Squad Busters, Stumble
   Guys : un anneau translucide, le pouce opaque seulement. Shadow Fight 4 : des anneaux fins
   translucides. A3 pose des disques gris opaques, qui mangent l'arène.
3. **Ce qui est prêt explose en couleur, le reste se tait.** Le super de Brawl Stars est le seul
   rond plein, jaune, qui pulse. Squad Busters fait jaillir des étincelles dorées autour du sort
   prêt. Le rechargement se lit par un anneau qui se remplit, pas par du texte.
4. **Un bouton d'objet montre l'objet, dessiné dans le style du jeu.** Squad Busters : un canon, une
   basket bleue, une flèche enflammée, peints comme les persos, dans un rond à gros contour sombre.
   Pokémon UNITE : chaque compétence est une petite peinture. A3 met un glyphe minuscule au bout
   d'une barre de texte : c'est ce qui rend les armes « atroces ».
5. **Les actions secondaires tournent en arc autour du gros bouton.** Pokémon UNITE et Wild Rift
   placent 2 à 4 ronds en arc autour de l'attaque. Aucun jeu regardé ne met ses armes en liste de
   texte en haut à droite : A3 est un choix rare, gardé parce qu'Adem l'a choisi, mais ses lignes
   doivent devenir des objets dessinés avec leur nom, pas des barres grises.
6. **Peu de boutons.** Stumble Guys 1, Squad Busters 3, Brawl Stars 3 à 4, Pokémon UNITE 5 à 6.
   Le HUD dense (CoD Mobile, Fortnite) est réservé aux tireurs, avec des joueurs qui le règlent.
7. **Le haut de l'écran parle en étiquettes collées.** Stumble Guys : des cartons inclinés (rouge
   puis blanc) pour l'objectif et le compteur. Brawl Stars : des badges hexagonaux. Ce langage
   d'étiquettes est déjà celui de Broskis (stickers, carton) : à pousser.

## Ce qui change dans le HUD A3

- Plus aucun nom sous les boutons.
- Joystick et boutons au repos en anneaux translucides à contour d'encre ; seul FIRE reste plein.
- Rechargement : un anneau sombre qui se vide. Prêt : le bouton grossit d'un coup et brille.
- BRO : gris et petit tant qu'il se charge, il éclate en jaune quand il est prêt.
- Liste d'armes : chaque ligne porte l'objet dessiné (pas un glyphe) et son nom ; l'arme en main est
  grande et rouge, les deux autres plus petites, sur papier.
- Le style des objets dessinés est à choisir sur la planche des 5 styles (`reports/boutons-hud/`).
