# Bible · 01 · L'univers actuel de Broskis (audit du 2026-10-25)

Décision débloquée : la base pour polir l'univers cartoon gardé par Adem. Ce qu'il est aujourd'hui, ce qui se contredit, ce qui reste flou.

## L'identité actuelle
- **Palette « Vinyle »** (`src/art/tokens.js`, figée le 26/09) :
  - encre `#2B1D14` (elle remplace le noir), vinyle `#F0E9DC`, papier `#F3E3C3`, carton `#C49A6C` ;
  - alerte `#F7C325` ;
  - rouge P1 `#E0452B`, bleu P2 `#2F7DE1` ;
  - lumière `#FFF6DA`.
  
  Couleurs des catégories d'armes (`src/ui/theme.ts`) : blaster `#D98A3D`, grenade `#7A8F4A`, objet lancé `#B04A32`, bouclier `#3E6E77`.
- **Polices** : Lilita One pour tout ce qui se crie, Nunito 700-800 pour le texte.
- **Rendu** : toon en 3 paliers pour les héros, 2 pour le décor, ACES, bloom. Chaque arène a sa clé de lumière : l'archipel en clé claire, le galion en clé sombre, la cuisine en demi-teinte.
- **Persos** : KayKit Adventurers (barbare, chevalier, mage, rogue, 2 squelettes), donc du médiéval-fantaisie pur.
- **Armes** : des stickers illustrés, détourés puis extrudés avec une tranche en carton.
- **Interface** : tout est un sticker (trait d'encre, marge vinyle, ombre dure, inclinaison de ±3°). Les menus sont en carton à pois, avec deux bandes rouge et bleue, comme un ring vu d'en haut. Les cartes d'armes sont faites à la façon Wacky Packages.
- **Ton** : un annonceur de boxe en anglais, qui crie. Son personnage s'appelle Nigel Crankshaft (`src/ia/commentary.ts`) : il explique à quoi servent « vraiment » les objets et se trompe toujours ; son tic, « and that's the WHOLE SANDWICH! ». Exemples : « ARE YOUUUU READYYYY FOR BRAWWWWL!!! », « GOODNIIIGHT BROSKIIII!!! », « LAAADIES AND BROSKIS, LET US RUMBLEEE!!! ».
- **Noms** :
  - persos : Big Gustav, Sir Clank, Nova Fizzlewick, Whisper Vex ;
  - armes : Quack Attack, Pan of Steel, Crust Buster, Doom Scroller, Gnome Wrecker ;
  - inventés pour les maquettes : Chef Grizz, Cloud Gang, Sky Islands.

## Les incohérences à polir
1. **Des chevaliers qui se battent avec des bananes** : des persos médiévaux tiennent des objets modernes, et rien ne l'explique.
2. **Des arènes qui changent d'échelle et d'époque sans raison** : l'archipel médiéval et le galion pirate sont à taille humaine, alors que dans la cuisine « you are tiny ».
3. **Un animateur qui a une voix mais pas de corps** : à l'écran, c'est un rond générique (`src/ui/commentary.ts`).
4. **Deux esthétiques qui cohabitent** : les stickers illustrés d'un côté, le monde en low-poly désaturé de l'autre, et un HUD « imprimé » plaqué sur la 3D.
5. **Aucun ring dans l'arène** : tout évoque le sport de combat télévisé, mais il n'y a ni tribunes ni public.
6. **Deux catalogues d'armes concurrents, avec des doublons** : `presets.json` et `src/ia/presets.ts`.
7. **Le vocabulaire « Snap » est orphelin**, maintenant que la photo est abandonnée.
8. **Des noms génériques traînent encore** : « Knight » et « Rogue » dans `tuning.ts:314-318`.

## Ce qui est flou
- Qui se bat ?
- Où ?
- Pourquoi ?
- Où se trouve l'animateur dans le monde ?
- D'où viennent les objets, et pourquoi une agrafeuse tire ?
- Garde-t-on le nom BROSKIS (il n'est pas protégé) ?

## Les 5 forces à garder
1. La grammaire sticker, kraft et vinyle.
2. L'animateur de ring, à incarner enfin.
3. Les objets absurdes et les cartes à collectionner (Doom Scroller, Crust Buster).
4. Une clé de lumière propre à chaque arène.
5. Le code rouge et bleu des coins du ring.
