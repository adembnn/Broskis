// Disposition PROVISOIRE des commandes tactiles (le HUD mobile sera redessiné d'après des maquettes) : toutes les
// positions et tailles sont ici, en px CSS, comptées depuis le coin de l'écran, hors marges de sécurité
// (--safe-*). Déplacer un bouton = changer une ligne. Couleurs, polices et durées : variables --b-* (tokens.js).

export interface ButtonSpot {
  /** Diamètre (px CSS, au moins MIN_TARGET). */
  size: number;
  /** Distance du bord droit et du bas de l'écran au bord du bouton (px CSS). */
  right: number;
  bottom: number;
}

/** Cible tactile minimale (Material : 48 dp). */
export const MIN_TARGET = 48;

export const TOUCH_LAYOUT = {
  /** Part gauche de l'écran où un pouce fait apparaître le joystick. */
  stickZone: 0.5,
  stick: {
    /** Diamètre du socle et du pommeau (px CSS). */
    base: 132,
    knob: 60,
    /** Course maximale du pommeau depuis le centre (px CSS) : au-delà, le vecteur vaut 1. */
    maxRadius: 56,
    /** Zone morte (part de la course) : en dessous, aucun déplacement. */
    deadzone: 0.18,
    /** Joystick au repos, affiché en fantôme : centre à cette distance du bord gauche et du bas (px CSS). */
    restLeft: 120,
    restBottom: 175,
  },
  fire: { size: 100, right: 26, bottom: 22 } as ButtonSpot,
  jump: { size: 64, right: 146, bottom: 18 } as ButtonSpot,
  parry: { size: 72, right: 52, bottom: 158 } as ButtonSpot,
  /** Grossissement du bouton de parade pendant la fenêtre d'un tir entrant. */
  parryAlertScale: 1.3,
  /** Taille de départ de l'anneau qui se referme sur le bouton de parade (multiple du bouton). */
  parryRingFrom: 1.6,
  /** Marge après l'impact prévu avant d'éteindre l'alerte de parade (ms). */
  parryAlertTailMs: 220,
  /** Vibrations (ms) : appui d'un bouton, parade parfaite (deux coups). */
  vibrate: { press: 8, perfect: [18, 40, 18] as number[] },
};
