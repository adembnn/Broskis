// Choix de l'arène : vignettes peintes aux couleurs de chaque map (mapThumbs.ts), nom et accroche.
// Un clic = on y va (un seul appel à l'action). Le clavier choisit les neuf premières arènes.
import type { MapId } from '../core/types';
import { preloadMap, PRIO } from '../core/preload';
import { clear, el, menuScreen } from './dom';
import { kbd } from './keys';
import { mapThumbSvg } from './mapThumbs';
import { ARENES } from '../gameplay/catalogue';

function mapTile(preset: (typeof ARENES)[number], index: number, onPick: () => void): HTMLDivElement {
  const tile = el('div', 'map-tile');
  tile.tabIndex = 0;
  tile.setAttribute('role', 'button');
  const art = el('div', 'map-thumb');
  art.innerHTML = mapThumbSvg(preset.id);
  const name = el('div', 'map-tile-head');
  name.append(kbd(String(index + 1)), el('h3', 'b-title map-tile-name', preset.name));
  tile.append(art, name, el('p', 'map-tile-blurb', preset.blurb));
  // LLOAD : survol ou focus = intention (instant.page) → la map se charge avant le clic.
  const warm = () => preloadMap(preset.id);
  tile.addEventListener('pointerenter', warm);
  tile.addEventListener('focus', warm);
  tile.addEventListener('click', onPick);
  tile.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      preloadMap(preset.id, PRIO.chosen);
      onPick();
    }
  });
  return tile;
}

export function runMapSelect(screenLayer: HTMLElement): Promise<MapId> {
  clear(screenLayer);
  const { root, card } = menuScreen('map-card');
  card.append(el('h2', 'b-title', 'Pick the arena'));
  const grid = el('div', 'map-grid');
  card.append(grid);
  screenLayer.append(root);

  return new Promise((resolve) => {
    const onKey = (e: KeyboardEvent) => {
      const i = ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'Digit6', 'Digit7', 'Digit8', 'Digit9'].indexOf(e.code);
      if (i >= 0 && ARENES[i]) {
        preloadMap(ARENES[i].id, PRIO.chosen);
        pick(ARENES[i].id);
      }
    };
    function pick(id: MapId) {
      window.removeEventListener('keydown', onKey);
      resolve(id);
    }
    window.addEventListener('keydown', onKey);
    ARENES.forEach((preset, i) => grid.append(mapTile(preset, i, () => pick(preset.id))));
  });
}
