// Appareil tactile ? Téléphone ou tablette (estMobile) ou pointeur principal grossier (un doigt).
// `?touch=1` / `?touch=0` dans l'URL force le choix (essais sur PC).
import { estMobile } from '../../core/quality';

let cached: boolean | null = null;

export function isTouchDevice(): boolean {
  if (cached !== null) return cached;
  try {
    const force = new URLSearchParams(location.search).get('touch');
    if (force === '1' || force === '0') return (cached = force === '1');
    cached = estMobile() || matchMedia('(pointer: coarse)').matches;
  } catch {
    cached = false;
  }
  return cached;
}
