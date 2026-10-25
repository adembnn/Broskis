// Thème de l'interface (lot LU), direction « Vinyle » (figée par le lot DA le 26/09, voir src/art/tokens.js).
// Toute valeur vient de `ui` / `joueurs` / `polices` / `durees`. LOCAL_TOKENS ne garde que ce que tokens.js ne
// couvre pas encore (mesures précises données par le DA mais pas encore rangées dans un bucket `ui.*`, et les
// 4 couleurs de catégorie d'arme, absentes du token). À reporter au DA — voir le rendu de fin de lot.
import { durees, joueurs, polices, ui } from '../art/tokens.js';
import { CSS_TEXT } from './styles';
import { LUX_CSS } from './stylesLux';

export const LOCAL_TOKENS = {
  // Pas de token de catégorie d'arme : 4 teintes plates dérivées de la palette vinyle, aucun néon.
  category: {
    blaster: '#D98A3D',
    grenade: '#7A8F4A',
    throwable: '#B04A32',
    shield: '#3E6E77',
  } as Record<string, string>,
  // Couleur du % façon Smash (paliers en %) : vinyle → alerte → orange → coin rouge → rouge foncé. Seul l'orange
  // n'est pas dans tokens.js (reprend la teinte blaster ci-dessus). À reporter au DA.
  pct: [
    [0, '#F0E9DC'],
    [50, '#F7C325'],
    [100, '#EE8A2A'],
    [150, '#E0452B'],
    [220, '#A32A17'],
  ] as [number, string][],
  // Texte secondaire / erreur : tokens.js n'a que encre/vinyle/papier/carton/alerte, pas de gris atténué ni de rouge.
  color: {
    muted: '#6B5A45',
    danger: '#8A2C1C',
  },
  // Mesures données par le DA dans ses règles d'interface, pas encore rangées dans tokens.js `ui.*`.
  sticker: {
    cardBorder: 12, // bordure vinyle de la carte d'arme (le reste des stickers utilise ui.marge = 7)
    cardW: 320,
    cardH: 448, // 5:7, taille de présentation
    dot: 8, // pas de la trame de points de l'illustration
    portrait: 120, // portrait sticker de l'animateur
    photoTilt: 6, // inclinaison de la photo agrafée (deg)
    stampTilt: -12, // inclinaison du trait en tampon encreur (deg)
    tearAngle: 25, // un segment de PV arraché (deg)
    tearOffsetPx: 40, // …et son décalage (px)
    stripePx: 7, // largeur des rayures d'alerte en CSS (rendu.rayures est en mètres, pour la 3D)
  },
  // Nombre de dégâts flottant (juice, hors des 5 règles du DA) : taille/contour viennent de ui.taille.degats /
  // ui.contourTexte, seule la durée de vie de l'animation manque à tokens.js.
  floaterMs: 1300,
};

// Polices embarquées dans public/fonts/ (licence OFL, voir public/fonts/LICENCES.txt) : aucun appel réseau, le jeu
// s'affiche pareil hors ligne (appli Android). Sous-ensembles latin et latin-ext de Google Fonts, non modifiés.
const LATIN = 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD';
const LATIN_EXT = 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C4, U+2113, U+2C60-2C7F, U+A720-A7FF';

function fontFace(famille: string, graisse: string, fichier: string, plage: string): string {
  const url = `${import.meta.env.BASE_URL}fonts/${fichier}`;
  return `@font-face{font-family:'${famille}';font-style:normal;font-weight:${graisse};font-display:swap;src:url(${url}) format('woff2');unicode-range:${plage};}`;
}

let fontsInjected = false;
/** Déclare les polices locales (@font-face sur public/fonts/). Nom historique gardé (appelé par ui/index.ts). Idempotent. */
export function injectGoogleFonts(): void {
  if (fontsInjected || document.getElementById('broskis-fonts')) return;
  fontsInjected = true;
  const style = document.createElement('style');
  style.id = 'broskis-fonts';
  style.textContent = [
    fontFace('Lilita One', '400', 'lilita-one-latin-ext.woff2', LATIN_EXT),
    fontFace('Lilita One', '400', 'lilita-one-latin.woff2', LATIN),
    fontFace('Nunito', '700 800', 'nunito-latin-ext.woff2', LATIN_EXT), // fichier variable : 700 et 800
    fontFace('Nunito', '700 800', 'nunito-latin.woff2', LATIN),
  ].join('\n');
  document.head.append(style);
}

let cssInjected = false;
/** Injecte la feuille de style (styles.ts) + les variables CSS dans `ctx.three.uiRoot` (jamais dans document.head). */
export function injectStyles(uiRoot: HTMLElement): void {
  if (cssInjected || uiRoot.querySelector('#broskis-ui-style')) return;
  cssInjected = true;
  const c = LOCAL_TOKENS.category;
  const s = LOCAL_TOKENS.sticker;
  const vars = `:root{
--b-encre:${ui.encre};--b-vinyle:${ui.vinyle};--b-papier:${ui.papier};--b-carton:${ui.carton};--b-alerte:${ui.alerte};
--b-voile:${ui.voile};--b-p1:${joueurs.p1.principal};--b-p1-fonce:${joueurs.p1.fonce};--b-p1-clair:${joueurs.p1.clair};
--b-p2:${joueurs.p2.principal};--b-p2-fonce:${joueurs.p2.fonce};--b-p2-clair:${joueurs.p2.clair};
--b-cat-blaster:${c.blaster};--b-cat-grenade:${c.grenade};--b-cat-throwable:${c.throwable};--b-cat-shield:${c.shield};
--b-muted:${LOCAL_TOKENS.color.muted};--b-danger:${LOCAL_TOKENS.color.danger};
--b-display:${polices.titre};--b-body:${polices.texte};
--b-trait:${ui.trait}px;--b-marge:${ui.marge}px;--b-lisere:${ui.lisere}px;--b-marge-lisere:${ui.marge + ui.lisere}px;
--b-epaisseur:${ui.epaisseur}px;--b-rayon:${ui.rayon}px;--b-inclinaison:${ui.inclinaison}deg;--b-recharge:${ui.recharge};
--b-taille-min:${ui.taille.min}px;--b-taille-sous-titre:${ui.taille.sousTitre}px;--b-taille-pv:${ui.taille.pv}px;
--b-taille-degats:${ui.taille.degats}px;--b-taille-bandeau:${ui.taille.bandeau}px;--b-taille-titre:${ui.taille.titre}px;
--b-contour-petit:${ui.contourTexte.petit}px;--b-contour-grand:${ui.contourTexte.grand}px;
--b-claque:${ui.courbes.claque};--b-sortie:${ui.courbes.sortie};--b-decolle:${ui.courbes.decolle};
--b-t-snap:${durees.snap}ms;--b-t-glisse:${durees.glisse}ms;--b-t-dramatique:${durees.dramatique}ms;
--b-t-decolle:${durees.decolle}ms;--b-t-bandeau:${durees.bandeau}ms;--b-t-fantome:${durees.fantome}ms;
--b-t-vidange:${durees.vidange}ms;--b-t-segment:${durees.segment}ms;--b-t-pastille:${durees.pastille}ms;
--b-t-alerte:${durees.alerte}ms;--b-t-ko:${durees.ko}ms;
--b-sticker-card-border:${s.cardBorder}px;--b-card-w:${s.cardW}px;--b-card-h:${s.cardH}px;--b-dot:${s.dot}px;
--b-portrait:${s.portrait}px;--b-photo-tilt:${s.photoTilt}deg;--b-stamp-tilt:${s.stampTilt}deg;
--b-tear-angle:${s.tearAngle}deg;--b-tear-offset:${s.tearOffsetPx}px;--b-stripe:${s.stripePx}px;
--b-t-floater:${LOCAL_TOKENS.floaterMs}ms;
--b-sticker-shadow:0 0 0 var(--b-marge) var(--b-vinyle), 0 0 0 var(--b-marge-lisere) var(--b-encre), 0 var(--b-epaisseur) 0 var(--b-marge-lisere) var(--b-encre);
}`;
  const style = document.createElement('style');
  style.id = 'broskis-ui-style';
  style.textContent = vars + CSS_TEXT + LUX_CSS;
  uiRoot.prepend(style);
}
