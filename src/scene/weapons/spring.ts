// Squash-and-stretch procédural (fiche #33) : ressort amorti appliqué à l'échelle de l'objet, volume conservé
// (x·z compensent y : squash sur la verticale/axe d'impact, élargi en travers — lecture cartoon classique).
export class SquashSpring {
  /** Déplacement (0 = repos, >0 = écrasé, <0 = étiré). */
  x = 0;
  v = 0;
  /** Impulsion : amplitude du départ (signe selon l'écrasement ou l'étirement). */
  kick(amplitude: number): void {
    this.v += amplitude;
  }
  /** Pas amorti, sous-pas à 240 Hz comme le ressort du buste. Retourne le déplacement courant. */
  step(dt: number, raideur: number, amorti: number): number {
    const n = Math.min(8, Math.max(1, Math.ceil(dt * 240)));
    const h = dt / n;
    for (let i = 0; i < n; i++) {
      this.v += (-raideur * this.x - amorti * this.v) * h;
      this.x += this.v * h;
    }
    return this.x;
  }
}

/** Échelle à volume conservé pour un écrasement `s` sur Y : bornée pour ne pas aplatir à l'infini. */
export function squashScale(s: number): [number, number, number] {
  const y = Math.min(1.45, Math.max(0.4, 1 - s));
  const xz = 1 / Math.sqrt(y);
  return [xz, y, xz];
}
