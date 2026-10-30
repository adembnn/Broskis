// TOKENS : seule source de vérité visuelle de Broskis. Direction « Vinyle », figée le 26/09.
// Hiérarchie du trait : rien = décor · encre = objet interactif · encre + vinyle = en jeu
// (combattants, armes, projectiles, messages). Aucune valeur visuelle ne s'écrit ailleurs.

const ENCRE = '#2B1D14';  // remplace le noir partout : contours, texte, ombres dures
const VINYLE = '#F0E9DC'; // marge blanche des stickers ; luminance linéaire 0,82, sous le seuil de bloom
const PAPIER = '#F3E3C3'; // face imprimée des panneaux et des cartes
const CARTON = '#C49A6C'; // kraft : fond des menus, tranche des stickers
const ALERTE = '#F7C325'; // danger uniquement, toujours rayé d'encre
const P1 = '#E0452B';     // coin rouge
const P2 = '#2F7DE1';     // coin bleu

export const palette = {
  fond: CARTON,       // menus : la planche de kraft où l'on colle les stickers
  matiere: PAPIER,    // panneaux, cartes
  lumiere: '#FFF6DA', // éclat : cœur des flashs et étincelles, seul à franchir le bloom (en émissif)
  joueur: VINYLE,     // tout ce qui est en jeu porte la marge vinyle
  danger: ALERTE,
};

export const rendu = {
  exposition: 1.1,     // slightly higher for brightness
  toneMapping: 'ACES', // AgX mesuré : -35 à -41 % de chroma sur J1/J2, vinyle grisé (L* 93 -> 79)
  environnement: 0.3,  // RoomEnvironment : n'agit que sur Standard/Lambert/Phong, jamais sur le toon
  bloom: { force: 0.4, rayon: 0.3, seuil: 0.85 }, // seuls émissifs et VFX additifs le franchissent
  pixelRatioMax: 1.5,
  pixelRatioTactile: 2, // écran tactile : min(devicePixelRatio, cette valeur) — A55 = 2.8125 → 2 (net sans laisser le GPU de secours exploser)
  paliers: { heros: 3, decor: 2, plancher: 0.35 }, // rampe toon ; le palier sombre garde la teinte
  contour: {
    encre: ENCRE,
    vinyle: VINYLE,
    // unités monde (perso KayKit ≈ 2,5) : trait d'encre, marge vinyle, liseré d'encre extérieur
    epaisseur: { encre: 0.015, vinyle: 0.015, lisere: 0.015, prop: 0.035, sticker: 0.03 },
    // par combattant, du plus loin au plus proche (+rang) : liseré, vinyle (depthWrite false), corps + encre
    ordre: { lisere: 1, vinyle: 2, perso: 3, rang: 3 },
  },
  sticker: { profondeur: 0.06, bord: 0.025, tranche: CARTON }, // bord = 2,5 % de la taille du sticker
  ruban: { largeur: 0.25, bord: 0.05 },       // anneau de déplacement = ruban adhésif couleur joueur, bord vinyle
  traces: { max: 16, taille: 2.0, alea: 20 }, // onomatopées collées au décor (m, rotation aléatoire en deg)
  rayures: { largeur: 0.3, angle: 45 },       // zones d'alerte : bandes ALERTE / ENCRE (m, deg)
  ombres: { taille: 2048, biais: -0.0005, biaisNormal: 0.01, tache: 0.35 }, // ombre plus nette
  // Combattants KayKit (fighters/loader.ts) : l'armure du Knight est grise et noire, elle ne doit pas virer au rose.
  // lueurEquipe = part de la couleur d'equipe ajoutee en emissif (0,15 teintait tout le corps : rose-mauve mesure sur le Knight
  // du lot 5) ; teinteCorps = part de la couleur d'equipe melee au buste (le reste de l'equipe passe par la cape et l'anneau).
  combattant: { lueurEquipe: 0.04, teinteCorps: 0.2 },
};

export const polices = {
  titre: '"Lilita One", "Arial Rounded MT Bold", "Trebuchet MS", sans-serif', // 400 seulement
  texte: '"Nunito", "Segoe UI", system-ui, sans-serif',                      // 700 et 800
  imports: ['@fontsource/lilita-one/latin-400.css', '@fontsource/nunito/latin-700.css', '@fontsource/nunito/latin-800.css'],
};

export const durees = { // ms
  snap: 120,          // claque d'un sticker, chiffre qui saute, anticipation
  glisse: 280,        // carte qui se retourne, panneau qui entre
  dramatique: 900,    // lumière de victoire, révélation de map
  decolle: 180,       // un sticker qui sort se décolle, jamais un simple fondu
  bandeau: 1000,      // « P2 — YOUR TURN! » tenu à l'écran
  camera: 700,        // bascule vers la vue du défenseur au lâcher (validée par Adem)
  fantome: 300,       // la barre fantôme attend...
  vidange: 400,       // ...puis rattrape la vraie valeur
  segment: 200,       // un segment de PV perdu s'arrache
  pastille: 60,       // remplissage des pastilles de stats, une par une
  mot: 90,            // sous-titre mot à mot quand il n'y a pas d'audio
  lectureParMot: 280, // tenue d'une réplique = max(tenueMin, mots × lectureParMot)
  tenueMin: 1800,
  alerte: 600,        // période du clignotement d'alerte
  ko: 1600,           // ralenti du KO
};

export const juice = { // table du skill game-feel (hitstop en ms, trauma 0 à 1) + action, parfaite, victoire
  action: { hitstop: 0, trauma: 0.1, anticipation: 120, squash: 0.8, etirement: 1.25 },    // tir, lancer, saut
  toucher: { hitstop: 70, trauma: 0.4, flash: 1, squash: 0.7, particules: 20, chiffre: 1.4 }, // flash : images en émissif palette.lumiere
  critique: { hitstop: 90, trauma: 0.7, fov: 8, ralenti: 0.3, ralentiMs: 300, particules: 50 },
  parade: { hitstop: 50, trauma: 0.2, onde: 3 },                                  // bonne parade (≤ 220 ms)
  parfaite: { hitstop: 120, trauma: 0.3, onde: 4.5, ralenti: 0.25, ralentiMs: 300 }, // ≤ 90 ms : renvoi au ralenti (lot LK)
  bascule: { ralenti: 0.25, ms: 700 }, // ralenti UNIQUEMENT pendant la bascule vers le défenseur ; jamais juste avant l'impact (lot LK)
  victoire: { hitstop: 250, trauma: 0.5, ralenti: 0.25, ralentiMs: 1600, orbite: 0.5, lumiere: 900 }, // fond -> clair du gagnant
  secousse: { decroissance: 1.4, decalageMax: 0.35, roulisMax: 3 }, // trauma², jamais permanente (m, deg)
  son: { variation: 0.05 },                                         // hauteur ±5 % à chaque lecture
};

// Lot LMUSIQUE : musique de fond (fichiers dans public/assets/music/, crédits dans CREDITS.md).
// Toujours SOUS les voix : on doit entendre l'animateur et les combattants par-dessus.
export const musique = {
  volume: 0.2,   // gain du bus musique (le maître est à 0,8) : une ambiance, pas un concert
  ducking: 0.3,  // part du volume gardée pendant chaque réplique (animateur ou combattant)
  fondu: 0.8,    // s, fondu enchaîné entre deux pistes
  baisse: 0.06,  // s, constante de temps de la baisse quand une voix démarre (rapide)
  remontee: 0.35, // s, constante de temps de la remontée après la voix (douce)
  // niveau : correction par piste pour égaliser le volume perçu (mesuré : menu -18,5 dB, combat -12,9, tendu -9,2)
  pistes: {
    menu: { url: '/assets/music/menu.ogg', niveau: 1 },       // « Fluffing a Duck », 122 BPM, festif
    combat: { url: '/assets/music/fight.ogg', niveau: 0.55 }, // « Pixel Peeker Polka - faster », 144 BPM, 8-bit
    tendu: { url: '/assets/music/tense.ogg', niveau: 0.4 },   // « Volatile Reaction », 155 BPM, mort subite
  },
};

export const joueurs = {
  // principal : tenue (≥ 30 % de la silhouette), ruban, bandeau, PV · fonce : texte sur papier ou vinyle
  // clair : fond des cartes, fond de victoire
  p1: { principal: P1, fonce: '#A32A17', clair: '#F5B4A4' }, // coin rouge, chaud
  p2: { principal: P2, fonce: '#1C4F99', clair: '#B2CCF4' }, // coin bleu, froid
};

export const ui = {
  encre: ENCRE, vinyle: VINYLE, papier: PAPIER, carton: CARTON, alerte: ALERTE,
  voile: 'rgba(43, 29, 20, 0.55)', // derrière les écrans modaux
  // anatomie d'un sticker (px) : bordure d'encre, marge vinyle, liseré, ombre dure sans flou, coins
  trait: 3, marge: 7, lisere: 2, epaisseur: 6, rayon: 14,
  inclinaison: 3, // rotation max d'un sticker posé (deg), signe alterné
  recharge: 0.55, // opacité du secteur d'encre de recharge
  taille: { min: 28, sousTitre: 34, pv: 44, degats: 64, bandeau: 76, titre: 120 }, // px, projecteur
  contourTexte: { petit: 5, grand: 8 }, // -webkit-text-stroke en encre (px), avec paint-order: stroke fill
  courbes: {
    claque: 'cubic-bezier(0.34, 1.56, 0.64, 1)', // dépasse puis se pose
    sortie: 'cubic-bezier(0.2, 0.7, 0.2, 1)',    // décélère
    decolle: 'cubic-bezier(0.5, 0, 0.75, 0)',    // accélère en partant
  },
};

// Décor proche de la piscine de nuit (passe d'éclairage, fiche #13 ; src/scene/render/nuitDecor.ts) : bitume derrière la clôture (grillage à |x| 17,5 et |z| 11), voitures à 9 m (1re rangée)
// et 17,2 m (2e) derrière elle, nez vers le bassin. cap = direction du nez dans le plan (x, z), en degrés ; couleur = case de kit.png (0 menthe, 1 moutarde, 2 crème, 3 brique, 4 gris-bleu) ;
// cible = point du bassin visé par les phares. Hors maps.pool.nuit : ne sert qu'à lui.
const ANNEAU_NUIT = {
  asphalte: { tuile: 8.19, interieur: [18.2, 11.7], depart: 5, pente: 0.16, portee: 45, y: 0.012 },
  echelle: 1.15, contour: 0.045,
  voitures: [
    { x: -8.22, z: 22.4, cap: -90, couleur: 0, cible: [2, -1, -3] }, { x: -2.74, z: 22.4, cap: -90, couleur: 2 }, { x: 2.74, z: 22.4, cap: -90, couleur: 3, cible: [-6, -1, -1] }, { x: 8.22, z: 22.4, cap: -90, couleur: 1 },
    { x: -5.48, z: 30.6, cap: -90, couleur: 4 }, { x: 5.48, z: 30.6, cap: -90, couleur: 0 },
    { x: -5.48, z: -22.4, cap: 90, couleur: 1 }, { x: 0, z: -22.4, cap: 90, couleur: 4, cible: [5, -1, 2] }, { x: 5.48, z: -22.4, cap: 90, couleur: 2 }, { x: 10.96, z: -22.4, cap: 90, couleur: 3, cible: [-4, -1, 3] },
    { x: -8.22, z: -30.6, cap: 90, couleur: 3 }, { x: 2.74, z: -30.6, cap: 90, couleur: 0 },
    { x: 28.9, z: -5.48, cap: 180, couleur: 3, cible: [-2, -1, -2] }, { x: 28.9, z: 0, cap: 180, couleur: 1 }, { x: 28.9, z: 5.48, cap: 180, couleur: 4, cible: [3, -1, 4] },
    { x: -28.9, z: -5.48, cap: 0, couleur: 2 }, { x: -28.9, z: 0, cap: 0, couleur: 0, cible: [4, -1, 0] }, { x: -28.9, z: 5.48, cap: 0, couleur: 3, cible: [6, -1, -3] },
    { x: 37.1, z: 2.74, cap: 180, couleur: 2 }, { x: -37.1, z: -2.74, cap: 0, couleur: 4 },
  ],
  poteaux: [{ x: -22, z: -14 }, { x: 22, z: -14 }, { x: -22, z: 14 }, { x: 22, z: 14 }, { x: 0, z: -15 }, { x: 0, z: 15 }],
  buissons: [
    { x: -19, z: -16, r: 1.0 }, { x: 19, z: -16, r: 1.2 }, { x: -19, z: 16, r: 1.1 }, { x: 19, z: 16, r: 0.9 }, { x: -14, z: -24, r: 1.2 },
    { x: 14, z: -24, r: 1.0 }, { x: -14, z: 24, r: 1.1 }, { x: 14, z: 24, r: 1.3 }, { x: 24, z: -12, r: 1.0 }, { x: -24, z: 12, r: 1.1 },
  ],
  plots: [
    { x: -12, z: 13.2 }, { x: -6, z: 13.2 }, { x: 0, z: 13.2 }, { x: 6, z: 13.2 }, { x: 12, z: 13.2 },
    { x: -12, z: -13.2 }, { x: -6, z: -13.2 }, { x: 0, z: -13.2 }, { x: 6, z: -13.2 }, { x: 12, z: -13.2 },
    { x: 19.8, z: -6 }, { x: 19.8, z: 0 }, { x: 19.8, z: 6 }, { x: -19.8, z: -6 }, { x: -19.8, z: 0 }, { x: -19.8, z: 6 },
  ],
};
const ANNEAU_NUIT_ETEINT = { ...ANNEAU_NUIT, voitures: ANNEAU_NUIT.voitures.map(({ cible, ...v }) => v) }; // mêmes voitures, phares éteints (variantes A et C)

// Variante D : 16 voitures en deux teintes sourdes (gris-bleu 4, brique 3), cinq phares courts qui visent la plage (y = 0), pas le fond du bassin.
const ANNEAU_NUIT_D = {
  ...ANNEAU_NUIT,
  asphalte: { ...ANNEAU_NUIT.asphalte, depart: 4, pente: 0.2 },
  projecteurs: true,   // chaque poteau porte un cone de projecteur
  hauteurPoteau: 1.75,   // lampe à 2,2 m : à 25-30 m de la caméra, au-dessus de 2,5 m elle sort du cadre (simulation tools/arenes/nuit_lampes_sim.py)
  // 14 lampadaires bas derrière la clôture, choisis par simulation pour que 4 lampes au moins soient dans le cadre aux 4 caps et aux 2 tailles d'écran
  poteaux: [{ x: -18.3, z: -11.8 }, { x: -18.3, z: -7.8 }, { x: -18.3, z: -2.8 }, { x: -18.3, z: 1.2 }, { x: -8.3, z: 11.8 }, { x: -3.3, z: 11.8 }, { x: 1.7, z: -11.8 }, { x: 4.7, z: 11.8 }, { x: 6.7, z: -11.8 }, { x: 10.7, z: -11.8 }, { x: 11.7, z: 11.8 }, { x: 18.3, z: -2.8 }, { x: 18.3, z: 1.2 }, { x: 18.3, z: 8.2 }],
  voitures: [
    { x: -8.22, z: 22.4, cap: -90, couleur: 4 }, { x: -2.74, z: 22.4, cap: -90, couleur: 3 }, { x: 2.74, z: 22.4, cap: -90, couleur: 4, cible: [-1, 0, 9.5] }, { x: 8.22, z: 22.4, cap: -90, couleur: 3 },
    { x: -5.48, z: 30.6, cap: -90, couleur: 3 },
    { x: -5.48, z: -22.4, cap: 90, couleur: 3, cible: [-7, 0, -9.5] }, { x: 0, z: -22.4, cap: 90, couleur: 4 }, { x: 5.48, z: -22.4, cap: 90, couleur: 3 }, { x: 10.96, z: -22.4, cap: 90, couleur: 4, cible: [8, 0, -9.5] },
    { x: 2.74, z: -30.6, cap: 90, couleur: 3 },
    { x: 28.9, z: -5.48, cap: 180, couleur: 4, cible: [14, 0, -3] }, { x: 28.9, z: 0, cap: 180, couleur: 3 }, { x: 28.9, z: 5.48, cap: 180, couleur: 4 },
    { x: -28.9, z: -5.48, cap: 0, couleur: 3 }, { x: -28.9, z: 0, cap: 0, couleur: 4 }, { x: -28.9, z: 5.48, cap: 0, couleur: 3, cible: [-14, 0, 3] },
  ],
};

// Joueurs face à face sur l'axe Z, lumière principale de côté (X) : les deux vues épaule se valent.
// Distances en m (arène ≈ 24 m). palette = 5 rôles du décor ; joueurs, alerte, encre, vinyle sont communs.
export const maps = {
  archipel: { // clé claire : fond L*75, sol L*52
    palette: {
      fond: '#E2AE88',    // brume d'abricot : horizon, vide, brouillard
      sol: '#7F8A5E',     // dessus des dalles (sauge)
      matiere: '#6A5A50', // roche : flancs et dessous des îles
      accent: '#B39561',  // paille et bois : catapulte, tonneaux, toits
      lumiere: '#FF9A4A', // braseros : seule source chaude, a droit au bloom
    },
    ciel: { haut: '#C98B6E', horizon: '#E2AE88', bas: '#B8806A' }, // le vide fonce vers le bas
    // LSKY : panorama peint (public/assets/sky, tools/sky) sur un cylindre ; repetitions = copies sur un tour,
    // horizon = fraction de l'image posée à hauteur d'arène (sous l'horizon peint : la vue plonge sur l'arène), haut/bas = bouchons, rotation en rad (axe vertical),
    // chroma = saturation à l'écran malgré decor.saturation (étalonnage global de postfx), brume = part du brouillard.
    panorama: { image: '/assets/sky/archipel.webp', rotation: 0, intensite: 1.1, chroma: 0.9, brume: 0.12, repetitions: 3, horizon: 0.47, haut: '#6CA1A8', bas: '#F6B275' },
    brouillard: { couleur: '#D8AC8C', debut: 25, fin: 160 }, // léger, couleur de la mer de nuages à l'horizon
    hemi: { ciel: '#E3E2DC', sol: '#6A5A50', intensite: 0.85 },
    principale: { type: 'directionnelle', couleur: '#FFF3E2', intensite: 2.3, position: [-14, 7.5, 3] }, // soleil rasant, 28°
    pratique: { couleur: '#FF9A4A', intensite: 6, portee: 9, decroissance: 1.6, vacillement: 0.08 },
    decor: { saturation: 0.8, teinte: '#F4E8DA' }, // packs texturés : chroma × 0,8 puis teinte multipliée (LMAP4 : 0,5 -> 0,8)
    corbeaux: { nombre: 5, couleur: ENCRE, envol: 1400 }, // quittent l'anneau condamné au map:warn
  },
  galion: { // clé sombre : fond L*30, pont L*56
    palette: {
      fond: '#3C4A45',    // ciel d'orage vert-de-gris : fond et brouillard
      sol: '#A58C6C',     // pont délavé
      matiere: '#5A4535', // coque, bastingage, mâts
      accent: '#3A5752',  // mer de théâtre : couronnes de vagues découpées
      lumiere: '#FFB45A', // lanternes : seule source chaude, a droit au bloom
    },
    ciel: { haut: '#2B3532', horizon: '#3C4A45', bas: '#2E4642' },
    panorama: { image: '/assets/sky/galion.webp', rotation: 0, intensite: 1.1, chroma: 0.9, brume: 0.12, repetitions: 2, horizon: 0.54, haut: '#405A60', bas: '#192A39' },
    brouillard: { couleur: '#4F7D8C', debut: 30, fin: 150 }, // la mer 3D se fond dans la mer peinte à l'horizon
    hemi: { ciel: '#9DB0AA', sol: '#5A4535', intensite: 0.9 },
    principale: { type: 'directionnelle', couleur: '#E6EDF2', intensite: 2.8, position: [-5, 12, 4] }, // lumière d'orage haute, 62°
    pratique: { couleur: '#FFB45A', intensite: 5, portee: 10, decroissance: 1.6, vacillement: 0.08 }, // lanterne du grand mât
    decor: { saturation: 0.45, teinte: '#D5DDD9' },
    mer: { ecume: '#A7B9B1', couronnes: [16, 24, 36], vitesses: [0.05, -0.035, 0.02], houle: 0.35 }, // m, rad/s, m
    vague: { hauteur: 8 }, // vague d'annonce, profil d'Hokusai, un tour avant la gîte
    eclair: { fond: '#8FA39B', facteur: 2.5, duree: 80, flashs: 2, intervalle: [9000, 16000] }, // jamais en visée ni en vol
  },
  cuisine: { // demi-teinte : fond L*36, billot au soleil L*61, à l'ombre L*29
    palette: {
      fond: '#5A524D',    // la cuisine dans l'ombre (taupe) : fond et brouillard
      sol: '#B39570',     // billot de hêtre
      matiere: '#8A918F', // inox et faïence : grille-pain, évier, bocaux
      accent: '#A39B66',  // éponge et étiquettes (olive)
      lumiere: '#FF8A3D', // résistances du grille-pain armé : seule source chaude, a droit au bloom
    },
    ciel: { haut: '#4A4440', horizon: '#5A524D', bas: '#3F3A37' }, // plafond, murs, carrelage loin en bas
    panorama: { image: '/assets/sky/cuisine.webp', rotation: 0, intensite: 0.95, chroma: 0.9, brume: 0.12, repetitions: 2, horizon: 0.35, haut: '#AA7553', bas: '#AC5134' },
    brouillard: { couleur: '#B3764E', debut: 45, fin: 190 }, // léger, carrelage et plan de travail peints
    hemi: { ciel: '#D5DDE3', sol: '#7E6A55', intensite: 0.8 },
    // soleil de fenêtre en spot : la flaque de lumière est le ring (decroissance 0 = pas d'atténuation)
    principale: { type: 'spot', couleur: '#FFF0DA', intensite: 1.6, position: [-12, 14, -3], angle: 0.6, penombre: 0.25, decroissance: 0 },
    pratique: { couleur: '#FF8A3D', intensite: 4, portee: 6, decroissance: 1.6, vacillement: 0.08 }, // à 0 tant que le grille-pain n'est pas armé
    decor: { saturation: 0.55, teinte: '#F2ECE4' },
    cafe: { couleur: ENCRE, opacite: 0.35, rayon: 5.5, epaisseur: 0.6 }, // auréole de tasse = cercle central du ring
  },
  // Chapitre 2 : la piscine municipale vidée, louée à Nigel le mardi (fiche #13, R-H). Plein air, nuit, projecteurs de chantier chauds ;
  // le décor et son ciel sont dans le .glb (textures cartoon B2) : ni panorama LSKY, ni désaturation (decor.saturation 1), brume lointaine seulement.
  pool: {
    palette: {
      fond: '#23346B',    // nuit bleue du dôme peint : fond et brouillard
      sol: '#BFE6E4',     // carrelage aqua du bassin (héros vermillon dessus)
      matiere: '#2B2F7F', // bleu marine : lignes de nage, panneaux
      accent: '#FFC93C',  // jaune de chantier : étoiles, grillage, projecteurs
      lumiere: '#FFC46B', // ampoules et projecteurs : sources chaudes, a droit au bloom
    },
    // Fond 360 (fiche #13) : plus de décor lointain 3D (pool.glb sans maisons ni dôme), le fond est une bande peinte sur un cylindre ouvert (sky.ts, mode `pied`).
    // Brouillard 30-120 m (R-M) : le sol 3D s'arrête à 30 m, la brume ne touche que ses bords. couleur = bas sombre de la bande.
    brouillard: { couleur: '#0B1536', debut: 30, fin: 120 },
    // intensite 0,5 et chroma 0,45 : le fond reste plus sombre et moins saturé que le sol aqua (mesuré sur captures, reports/arenes-v1/fond360/jeu/). `?fond=c1..c8` (développement seulement : sky.ts ignore le paramètre en production). commun : rayon 250 m, pied -6° par défaut, réglé par candidat (le haut de la clôture est vu à ≈ -4°, le sol 3D finit à -6,8° : la ligne des pieds passe derrière l'un ou l'autre),
    // oeil 3,6 m, vignette de postfx (decor.vignette) compensée dans le fond. Par candidat : image, repetitions (copies sur un tour), horizon (ligne des pieds, fraction de la hauteur de l'image).
    fond: {
      commun: { rotation: 0, intensite: 0.5, chroma: 0.45, brume: 0, haut: '#0B1536', bas: '#0B1536', rayon: 250, pied: -6, hauteurOeil: 3.6, jupe: 120, vignette: 0.7 },
      candidats: {
        c4: { image: '/assets/sky/piscine/fond-c4.webp', repetitions: 4, horizon: 0.9649, pied: -7 }, // 3072 px = l'image + son reflet (raccord) : 4 copies sur un tour = 45° par image d'origine
      },
    },
    hemi: { ciel: '#CFE0FF', sol: '#B89A78', intensite: 0.5 },
    // clé : projecteur de chantier haut et chaud, côté plage nord-ouest ; ombreRayon = demi-largeur du cadre d'ombre (m)
    principale: { type: 'directionnelle', couleur: '#FFE9C8', intensite: 1.3, position: [-9, 15, 8], ombreRayon: 24 },
    pratique: { couleur: '#3FD8E0', intensite: 0, portee: 8, decroissance: 1.6, vacillement: 0.05 }, // reflet cyan du bassin : à 0 pour l'instant
    // saturation = etalonnage lineaire (avant ACES), saturationSortie = etalonnage final en sRGB (postfx.ts) : ACES delave l'aqua
    // (carrelage mesure S 0,49 contre 0,99 dans Blender) et le lineaire seul pousse les jaunes et les rouges hors gamut.
    decor: { saturation: 1.45, saturationSortie: 1.6, teinte: '#FFFFFF', vignette: 0.7 },
    // Passe d'éclairage de NUIT (fiche #13), `?nuit=A|B|C` en développement (src/scene/render/nuit.ts). Rien de visuel n'est retenu.
    // exposition = renderer.toneMappingExposure ; environnement = scene.environmentIntensity (l'image d'éclairage RoomEnvironment, blanche : à baisser la nuit) ; fond = intensité et chroma du panorama (+ bouchons) ; heros = rond de lumière sous le héros (spot qui le suit) ;
    // projecteurs = vrais spots (avec la clé et le rond du héros : 4 lumières dynamiques au plus) ; phares = cônes émissifs + flaques calculées dans le shader (pas de lumière en plus) ;
    // bassin = parois lumineuses ; sol = gazon -> bitume, joints blancs -> teinte du carrelage un ton plus foncé, grillage tempéré (aucune texture refaite).
    nuit: {
      A: { // « nuit douce » : bleu nuit, lune froide, trois projecteurs de chantier chauds (flaques douces, pas de lumière dynamique)
        nom: 'A · nuit douce',
        exposition: 1.0, environnement: 0.06,
        brouillard: { couleur: '#0B1536', debut: 30, fin: 120 },
        fond: { intensite: 0.6, chroma: 0.55, haut: '#0B1536', bas: '#0B1536' },
        hemi: { ciel: '#5C78C8', sol: '#2E3558', intensite: 0.5 },
        principale: { couleur: '#9FB8FF', intensite: 1.0, position: [-6, 16, -10], ombreRayon: 24 },
        decor: { saturation: 1.35, teinte: '#E8EEFF', vignette: 0.75 },
        projecteurs: [],
        heros: { couleur: '#FFE3B0', intensite: 1.6, angle: 0.36, penombre: 0.12, decroissance: 0, hauteur: 6.5 },
        adversaire: { couleur: '#FFD9A0', intensite: 1.1, angle: 0.34, penombre: 0.15, decroissance: 0, hauteur: 6.5 },
        anneau: ANNEAU_NUIT_ETEINT,
        phares: {
          couleur: '#FF9A48', gain: 0.2, opacite: 0, doux: 0.3, lampes: null, calage: 0,
          liste: [
            { pos: [-16, 9, -10], cible: [-3, -1, 1], demiAngle: 0.3 },
            { pos: [16, 9, 10], cible: [3, -1, -1], demiAngle: 0.3 },
            { pos: [0, 9, -13], cible: [2, -1, 3], demiAngle: 0.26 },
          ],
        },
        bassin: null,
        sol: { bitume: '#26304F', joints: '#4FA9C4', jointsForce: 0.85, grillageGris: 0.55, grillageGain: 0.75 },
      },
      B: { // « les phares » : nuit sombre, un anneau de voitures dont les phares portent dix faisceaux jaunes à bord net
        nom: 'B · les phares',
        exposition: 1.0, environnement: 0.05,
        brouillard: { couleur: '#0B1536', debut: 30, fin: 120 },
        fond: { intensite: 0.5, chroma: 0.45, haut: '#0B1536', bas: '#0B1536' },
        hemi: { ciel: '#2C4590', sol: '#1E2448', intensite: 0.3 },
        principale: { couleur: '#7E9CFF', intensite: 0.4, position: [-6, 16, -10], ombreRayon: 24 },
        decor: { saturation: 1.35, teinte: '#EEF2FF', vignette: 0.75 },
        projecteurs: [],
        heros: { couleur: '#FFE9A8', intensite: 3.0, angle: 0.3, penombre: 0.22, decroissance: 0, hauteur: 6.5 },
        adversaire: { couleur: '#FFE9A8', intensite: 2.4, angle: 0.28, penombre: 0.22, decroissance: 0, hauteur: 6.5 },
        phares: { couleur: '#FFD23F', gain: 0.55, opacite: 0.03, demiAngle: 0.035, depuisVoitures: true, lampes: '#FFE98A', calage: 2 },
        // anneau de décor (nuitDecor.ts) : bitume derrière la clôture (grillage à |x| 17,5 et |z| 11) ; voitures à 9 m (1re rangée) et 17,2 m (2e) derrière elle, nez vers le bassin.
        // cap = direction du nez dans le plan (x, z) en degrés ; couleur = case de kit.png (0 menthe, 1 moutarde, 2 crème, 3 brique, 4 gris-bleu) ; cible = point du bassin visé par les phares.
        anneau: ANNEAU_NUIT,
        bassin: null,
        sol: { bitume: '#1B2342', joints: '#3F94B0', jointsForce: 0.85, grillageGris: 0.55, grillageGain: 0.7 },
      },
      C: { // « heure bleue » : crépuscule, ciel plus clair au bord, clé chaude et rasante, lampes du bassin allumées
        nom: 'C · heure bleue',
        exposition: 1.0, environnement: 0.06,
        brouillard: { couleur: '#3E5C9C', debut: 30, fin: 120 },
        fond: { intensite: 2.2, chroma: 1.0, haut: '#2A4A8C', bas: '#1B2F66' },
        hemi: { ciel: '#7A98E8', sol: '#3E4A78', intensite: 0.65 },
        principale: { couleur: '#FFB07A', intensite: 2.0, position: [-28, 12, 6], ombreRayon: 26 },
        decor: { saturation: 1.35, teinte: '#F2F4FF', vignette: 0.75 },
        projecteurs: [],
        heros: { couleur: '#FFE3B0', intensite: 1.2, angle: 0.36, penombre: 0.12, decroissance: 0, hauteur: 6.5 },
        adversaire: { couleur: '#FFE3B0', intensite: 0.9, angle: 0.34, penombre: 0.15, decroissance: 0, hauteur: 6.5 },
        anneau: ANNEAU_NUIT_ETEINT,
        phares: null,
        bassin: { couleur: '#3FE0E8', gain: 0.5, sol: 0.12 },
        sol: { bitume: '#2D3A62', joints: '#4FA9C4', jointsForce: 0.85, grillageGris: 0.5, grillageGain: 0.85 },
      },
      D: { // « phares et bassin éclairé » (à partir de B) : bassin aqua lumineux comme par des lampes immergées, alentours sombres, 5 phares courts sur la plage, liseré clair sur les combattants
        nom: 'D · phares et bassin éclairé',
        exposition: 1.0, environnement: 0.05,
        brouillard: { couleur: '#0B1536', debut: 30, fin: 120 },
        fond: { intensite: 0.5, chroma: 0.45, haut: '#0B1536', bas: '#0B1536' },
        hemi: { ciel: '#2C4590', sol: '#3A4A8C', intensite: 0.3 },
        principale: { couleur: '#7E9CFF', intensite: 0.45, position: [-6, 16, -10], ombreRayon: 24 },
        decor: { saturation: 1.2, teinte: '#FFFFFF', vignette: 0.75 },
        projecteurs: [],
        heros: { couleur: '#F2F6FF', intensite: 0.8, angle: 0.17, penombre: 0.6, decroissance: 0, hauteur: 6.5 },
        adversaire: { couleur: '#F2F6FF', intensite: 0.8, angle: 0.16, penombre: 0.6, decroissance: 0, hauteur: 6.5 },
        phares: { couleur: '#FFD23F', gain: 0.9, opacite: 0.09, demiAngle: 0.09, opacitePoteau: 0.13, demiAnglePoteau: 0.05, gainPoteau: 0.9, depuisVoitures: true, lampes: '#FFE98A', calage: 2 },
        flaques: { yMin: -0.3, portee: 20 },
        fondu: { debut: 14, fin: 36, force: 0.9 },
        fill: { intensite: 0.22 },   // remplissage du héros seul (part de son albédo)
        ombres: { portee: 9, partieMin: 0.3 },
        lots: true,                // accessoires physiques regroupés par matériau (BatchedMesh)     // seuls les accessoires à moins de 9 m d'un combattant projettent une ombre
        rim: { couleur: '#EAF8FF', largeur: 1.5, intensite: 0.9 },   // largeur en pixels d'ecran
        anneau: ANNEAU_NUIT_D,
        bassin: { couleur: '#B8F2FF', gain: 0.8, sol: 1.0, props: 0.5, propsCouleur: '#FFFFFF', ombrage: 0.45, contact: 0.3 },
        sol: { bitume: '#1B2342', joints: '#74CCDF', jointsForce: 1.0, grillageGris: 0.45, grillageGain: 0.8 },
      },
    },
  },
};
