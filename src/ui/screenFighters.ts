// Choix des 2 combattants façon Smash (lot LUX) : grille de portraits (4 persos du catalogue), jetons P1/P2 posés
// sur la case choisie, un grand encart par joueur en bas (portrait, nom, réplique). Contre le bot, la machine prend
// un perso au hasard. Un seul appel à l'action : READY TO FIGHT! Le premier perso est présélectionné contre le bot
// pour que « Ready to fight! » soit actif tout de suite.
import type { FighterDef, PlayerId } from '../core/types';
import { PERSOS } from '../gameplay/catalogue';
import { button, clear, el, menuScreen } from './dom';
import { fighterPortrait } from './portraits';

function tile(f: FighterDef, onPick: () => void): HTMLDivElement {
  const t = el('div', 'fighter-tile');
  t.tabIndex = 0;
  t.setAttribute('role', 'button');
  t.append(fighterPortrait(f), el('span', 'fighter-tile-name', f.name), el('span', 'fighter-tokens'));
  t.addEventListener('click', onPick);
  t.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      onPick();
    }
  });
  return t;
}

export function runFighterSelect(screenLayer: HTMLElement, vsAI = false): Promise<[FighterDef, FighterDef]> {
  clear(screenLayer);
  const { root, card } = menuScreen('fighters-card');
  const head = el('div', 'screen-head');
  const title = el('h2', 'b-title', '');
  head.append(title);
  const grid = el('div', 'fighter-grid');
  const panels = el('div', 'fighter-panels');
  const ready = button('Ready to fight!', 'b-btn cta ready-bar');
  const foot = el('div', 'screen-foot');
  foot.append(ready);
  card.append(head, grid, panels, foot);
  screenLayer.append(root);

  const picks: [FighterDef | null, FighterDef | null] = [null, null];
  let picking: PlayerId = 0;
  const human = (p: PlayerId) => !(vsAI && p === 1);
  const tiles = new Map<string, HTMLDivElement>();

  function panel(p: PlayerId): HTMLDivElement {
    const f = picks[p];
    const box = el('div', `fighter-panel p${p + 1}${picking === p && !f ? ' picking' : ''}`);
    box.append(el('span', `ptoken p${p + 1}`, human(p) ? `P${p + 1}` : 'BOT'));
    if (f) {
      box.append(fighterPortrait(f, p));
      const text = el('div', 'fighter-panel-text');
      text.append(el('strong', 'fighter-panel-name', f.name));
      if (f.catchphrase) text.append(el('span', 'fighter-quote', `"${f.catchphrase}"`));
      box.append(text);
      if (human(p)) {
        box.addEventListener('click', () => {
          picking = p;
          render();
        });
      }
    } else {
      box.append(el('div', 'fighter-panel-empty', human(p) ? 'Pick a fighter' : 'Bot picks…'));
    }
    return box;
  }

  function render() {
    const who = picks[0] && picks[1] ? null : picking;
    title.replaceChildren();
    if (who == null) title.append('Fighters ready!');
    else title.append(el('span', `ptoken p${who + 1}`, `P${who + 1}`), ' choose your fighter');
    for (const [id, t] of tiles) {
      const joueurs = ([0, 1] as PlayerId[]).filter((p) => picks[p]?.id === id);
      t.querySelector('.fighter-tokens')!.replaceChildren(
        ...joueurs.map((p) => el('span', `ptoken small p${p + 1}`, human(p) ? `P${p + 1}` : 'BOT')),
      );
      // État visible de la tuile choisie (P1, ou le seul joueur humain) : cadre et fond de sa couleur.
      t.classList.toggle('picked', joueurs.some((p) => human(p)));
      t.setAttribute('aria-pressed', String(joueurs.some((p) => human(p))));
    }
    panels.replaceChildren(panel(0), panel(1));
    ready.disabled = !(picks[0] && picks[1]);
    ready.classList.toggle('go', !ready.disabled);
  }

  function choose(f: FighterDef) {
    picks[picking] = f;
    if (vsAI && picking === 0 && (!picks[1] || picks[1].id === f.id)) {
      const others = PERSOS.filter((x) => x.id !== f.id);
      picks[1] = others[Math.floor(Math.random() * others.length)];
    }
    const next = ([0, 1] as PlayerId[]).find((p) => !picks[p] && human(p));
    if (next != null) picking = next;
    render();
  }

  for (const f of PERSOS) {
    const t = tile(f, () => choose(f));
    tiles.set(f.id, t);
    grid.append(t);
  }
  // Choix par défaut : le premier perso, pour que la validation soit possible d'un seul toucher.
  if (vsAI && PERSOS.length) choose(PERSOS[0]);
  render();

  return new Promise((resolve) => {
    ready.addEventListener('click', () => {
      if (!picks[0] || !picks[1]) return;
      resolve([picks[0], picks[1]]);
    });
  });
}
