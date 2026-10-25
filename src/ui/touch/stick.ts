// Calcul du joystick flottant, sans DOM : décalage du doigt depuis le point de contact -> vecteur de déplacement.

export interface StickReading {
  /** Vecteur de jeu : x = droite, y = avant (haut de l'écran), longueur ≤ 1, nul dans la zone morte. */
  x: number;
  y: number;
  /** Décalage du pommeau à l'écran (px), borné à la course maximale. */
  knobX: number;
  knobY: number;
}

/** `dx`, `dy` en px écran (y vers le bas). La zone morte est retirée puis la course restante remise à l'échelle 0..1. */
export function readStick(dx: number, dy: number, maxRadius: number, deadzone: number): StickReading {
  const dist = Math.hypot(dx, dy);
  if (dist < 1e-6) return { x: 0, y: 0, knobX: 0, knobY: 0 };
  const clamped = Math.min(dist, maxRadius);
  const ux = dx / dist, uy = dy / dist;
  const k = clamped / maxRadius;
  const mag = k <= deadzone ? 0 : (k - deadzone) / (1 - deadzone);
  return { x: ux * mag, y: -uy * mag, knobX: ux * clamped, knobY: uy * clamped };
}
