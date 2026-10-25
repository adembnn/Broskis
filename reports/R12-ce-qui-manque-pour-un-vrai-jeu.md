# R12 · Ce qui manque pour un vrai jeu (inventaire du 2026-10-25)

Décision débloquée : la liste complète des systèmes et contenus à concevoir avant de figer la version, avec leur priorité. **P0** = indispensable au test Voodoo · **P1** = sortie publique · **P2** = plus tard.

## Déjà là
- **Combat 1 contre 1 complet :** double saut, rattrapage au bord, éjection au %, 2 vies et mort subite, parade à 150 ms, super coup BRO SMASH (`src/gameplay/tuning.ts`).
- **Armes :** 4 catégories et 8 traits ; 8 armes réelles plus 8 de secours, pour environ 30 visées.
- **Persos et arènes :** 4 persos, 3 arènes avec leurs dangers.
- **Bot :** 4 niveaux et des postures.
- **Caisse :** elle fait tomber une arme bonus en match, mais appelle encore l'IA (`crate.ts:45,61`).
- **Son :** bruitages synthétisés, 3 musiques, 252 répliques d'animateur.
- **Persistance :** seulement les réglages. **Aucune sauvegarde de progression.**

## Ce qui manque
| Famille | Manque | Prio |
|---|---|---|
| Combat | Commandes tactiles (lot en cours) ; HUD téléphone (maquettes A/B/C) ; moteur à N combattants (R11) ; bouton pause tactile ; premier combat sous 60 s et courbe de difficulté ; descente à travers les plateformes (boguée) et animations de garde (perdues) | P0 |
| Contenu | Structure des chapitres (bandes, arène, difficulté) ; système de boss (vie, signes avant-coureurs, phases, enragement, affiche) ; environ 20 armes de plus, modèles 3D compris ; armes qui tombent au K.O. ; arme du boss gagnée | P0 |
| Contenu | Archétypes de bots nommés (charge, tir, lourd) ; variété d'arènes | P1 |
| Progression | Sauvegarde locale versionnée ; parcours à l'accueil ; arme suivante grisée ; coffre à ouverture différée | P0 |
| Progression | Récompense de demain annoncée | P1 |
| Progression | Monnaie et amélioration ; succès Play Games | P2 |
| Premier lancement | Combat direct avant tout menu ; tutoriel tactile dans l'arène, sans texte | P0 |
| Retours | Vibrations (aucune aujourd'hui) ; finir les effets de K.O. et les animations notées 2/10 | P0 |
| Retours | Animateur visuel synchronisé aux répliques | P1 |
| Son | Curseurs de volume musique et effets | P0 |
| Son | Thème par boss, jingles de victoire et de défaite | P1 |
| Interface | Réglages complets (volume, qualité, vibration, crédits) ; écrans solo sans IA (lot en cours) | P0 |
| Reprise | Reprendre au niveau en cours après une interruption | P0 |
| Reprise | Sauvegarde dans le cloud | P2 |
| Accessibilité | Glyphes par archétype, effets réduits, sous-titres | P1 |
| Performance | Mesure sur un vrai Android ; chargement en moins de 3 s ; Rapier en base64 (4,3 Mo) | P0 |
| Store | Icône 512, bannière 1024×500, captures, 3 à 5 vidéos de 15 à 30 s ; fiche en anglais ; classification IARC ; build AAB signé avec Capacitor | P0 |
| Données | SDK Voodoo (pensé pour Unity, compatibilité WebView à confirmer) ou GameAnalytics ; événements : session, match, niveau, coffre | P0 |
| Stabilité | Remontée des plantages (Crashlytics ou SDK Voodoo) | P0 |
| Localisation | Extraire les textes | P1 |
| Juridique | Politique de confidentialité (URL obligatoire) et Data safety ; écran de crédits en jeu (la musique est sous licence CC-BY) ; contrat Voodoo (qui publie) | P0 |
| IA | Sortir les armes par défaut de `src/ia/`, puis supprimer `src/ia/` et `api/` | P0 |

## Questions de design pour Adem
1. La forme du parcours sur l'accueil : maquettes en cours.
2. La promesse « photographie tes objets » : abandonnée, photo repeinte en local, ou dessin au doigt.
3. Combien de chapitres pour le test : 2 (10 combats), 3 (15), ou un mode vagues en bonus.
4. Les arènes : les 3 existantes, des variantes qui rétrécissent, ou une nouvelle par chapitre.
5. La monnaie : aucune, une seule pour améliorer les armes, ou une monnaie plus la fusion de doublons.
6. Le public déclaré sur le store : 13 ans et plus, ou tout public.
(Le boss en type à part est déjà tranché.)
